/**
 * store.js —— 数据访问层（轻量 JSON 文件存储）
 * ----------------------------------------------------------------------------
 * 说明：
 *  - 为做到“零原生依赖、便于直接部署”，账号数据使用本地 JSON 文件持久化
 *    （server/data/users.json）。生产环境可平滑替换为 MySQL / PostgreSQL 等。
 *  - 密码使用 Node 内置 crypto.scrypt 做“加盐哈希”，属于基础加密，不存明文。
 *  - 每个账号的数据（profile 个人资料、history 浏览记录）相互独立，天然实现
 *    “不同账号数据隔离”与“云端同步”（同一账号在任意设备登录都从服务端读取）。
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const crypto = require('crypto');

// -----------------------------------------------------------------------------
// 数据文件存放位置
//   · 首选「用户主目录下的持久目录」（不在代码目录里，重新部署/更新代码时不会被覆盖）
//     —— 这样多个客户端看到的是同一份长期存在的账号数据，更新版本不会丢号。
//   · 兜底仍用 server/data/users.json（本地开发或主目录不可写时使用）。
//   · 首次启动若持久目录为空，会把已存在的 server/data/users.json 迁移过去。
// -----------------------------------------------------------------------------
const LOCAL_DIR = path.join(__dirname, 'data');
const LOCAL_FILE = path.join(LOCAL_DIR, 'users.json');

function pickDataFile() {
  try {
    const home = os.homedir();
    if (!home) return LOCAL_FILE;
    const dir = path.join(home, '.zhongheci-data');
    fs.mkdirSync(dir, { recursive: true });
    const file = path.join(dir, 'users.json');
    if (!fs.existsSync(file) && fs.existsSync(LOCAL_FILE)) {
      fs.copyFileSync(LOCAL_FILE, file); // 迁移历史数据
    }
    return file;
  } catch (e) {
    console.warn('[store] 无法使用主目录持久存储，回退到 server/data：', e.message);
    return LOCAL_FILE;
  }
}

const DATA_FILE = pickDataFile();
const DATA_DIR = path.dirname(DATA_FILE);

/**
 * 读取全部用户（文件不存在则初始化为空数组并写回）
 */
function loadUsers() {
  if (!fs.existsSync(DATA_DIR)) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
  }
  if (!fs.existsSync(DATA_FILE)) {
    fs.writeFileSync(DATA_FILE, '[]', 'utf8');
    return [];
  }
  try {
    const raw = fs.readFileSync(DATA_FILE, 'utf8');
    const users = raw ? JSON.parse(raw) : [];
    // 迁移：早期账号没有 status 字段，统一视为已通过（老账号可继续登录）
    let dirty = false;
    for (const u of users) {
      if (!u.status) { u.status = 'approved'; dirty = true; }
    }
    if (dirty) saveUsers(users);
    return users;
  } catch (e) {
    console.error('[store] 读取用户数据失败，已重置为空：', e.message);
    return [];
  }
}

/**
 * 持久化全部用户到磁盘（写入临时文件再改名，避免半截写入损坏）
 */
function saveUsers(users) {
  if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true });
  const tmp = DATA_FILE + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(users, null, 2), 'utf8');
  fs.renameSync(tmp, DATA_FILE);
}

/* ----------------------------- 密码基础加密 ----------------------------- */

/**
 * 生成“盐 + 哈希”密码对
 * @param {string} password 明文密码
 * @returns {{salt:string, hash:string}}
 */
function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex'); // 16 字节随机盐
  const hash = crypto.scryptSync(password, salt, 64).toString('hex'); // 64 字节派生密钥
  return { salt, hash };
}

/**
 * 校验密码（恒定时间比较，防止时序侧信道攻击）
 * @returns {boolean}
 */
function verifyPassword(password, salt, hash) {
  if (!salt || !hash) return false;
  const h = crypto.scryptSync(password, salt, 64);
  const expected = Buffer.from(hash, 'hex');
  if (h.length !== expected.length) return false;
  return crypto.timingSafeEqual(h, expected);
}

/* ------------------------------- 用户查询 ------------------------------- */

function findByAccount(account) {
  return loadUsers().find((u) => u.account === account);
}

function findById(id) {
  return loadUsers().find((u) => u.id === id);
}

/**
 * 创建新用户
 * @returns {object} 新建的用户对象（不含密码哈希字段）
 */
function createUser({ account, password, nickname, role = 'user', status }) {
  const users = loadUsers();
  if (users.some((u) => u.account === account)) {
    throw new Error('ACCOUNT_EXISTS'); // 账号已存在
  }
  const { salt, hash } = hashPassword(password);
  const user = {
    id: crypto.randomUUID(),
    account,
    nickname: nickname || account,
    role,
    status: status || (role === 'admin' ? 'approved' : 'pending'), // 普通注册默认待审批
    salt,
    hash,
    createdAt: new Date().toISOString(),
    profile: { bio: '', avatar: '' }, // 同步的个人资料
    history: [] // 同步的浏览记录
  };
  users.push(user);
  saveUsers(users);
  return user;
}

/**
 * 局部更新用户字段（profile / history 等），返回更新后的用户
 */
function updateUser(id, patch) {
  const users = loadUsers();
  const idx = users.findIndex((u) => u.id === id);
  if (idx === -1) return null;
  users[idx] = { ...users[idx], ...patch, id: users[idx].id };
  saveUsers(users);
  return users[idx];
}

/**
 * 删除用户（管理员用）
 */
function deleteUser(id) {
  const users = loadUsers();
  const next = users.filter((u) => u.id !== id);
  if (next.length === users.length) return false;
  saveUsers(next);
  return true;
}

/**
 * 去掉敏感字段，返回可对外暴露的用户信息
 */
function publicUser(user) {
  if (!user) return null;
  return {
    id: user.id,
    account: user.account,
    nickname: user.nickname,
    role: user.role,
    status: user.status || 'approved',
    createdAt: user.createdAt,
    profile: user.profile,
    history: user.history
  };
}

module.exports = {
  DATA_FILE,
  loadUsers,
  saveUsers,
  hashPassword,
  verifyPassword,
  findByAccount,
  findById,
  createUser,
  updateUser,
  deleteUser,
  publicUser
};
