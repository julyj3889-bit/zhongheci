/**
 * server.js —— Express 服务入口
 * ----------------------------------------------------------------------------
 * 职责：
 *  1) 托管前端静态文件（public/ 目录，含首页与各子页面）
 *  2) 提供账号管理 + 登录门禁 + 云端同步 API
 *
 * 路由总览：
 *  公开接口
 *    POST /api/auth/register   注册新账号（支持多账号）
 *    POST /api/auth/login      账号密码登录，返回令牌
 *  需登录（Authorization: Bearer <token>）
 *    GET  /api/me              获取当前用户资料 + 浏览记录
 *    PUT  /api/me/profile      更新个人资料（云端同步）
 *    GET  /api/me/history      获取浏览记录
 *    POST /api/me/history      上报一条浏览记录（云端同步）
 *    DELETE /api/me/history    清空浏览记录
 *  管理员接口（role=admin 的账号令牌）
 *    GET    /api/admin/users   列出全部账号
 *    DELETE /api/admin/users/:id  删除指定账号
 *
 * 首次启动会自动写入两个示例账号（见底部 ensureSeed）。
 */

const express = require('express');
const path = require('path');
const store = require('./store');
const token = require('./token');

const app = express();
const PORT = process.env.PORT || 3000;
const PUBLIC_DIR = path.join(__dirname, '..', 'public');

// 解析 JSON 请求体
app.use(express.json());

// 最小 CORS：允许跨域（演示用，生产可收紧为具体域名）
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', req.headers.origin || '*');
  res.header('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  res.header('Access-Control-Allow-Methods', 'GET,POST,PUT,DELETE,OPTIONS');
  if (req.method === 'OPTIONS') return res.sendStatus(204);
  next();
});

// 静态资源/页面：禁用缓存，确保每次部署后浏览器都拉取最新版本
// （避免“前端已改、用户却一直看到旧缓存”的错觉）
app.use((req, res, next) => {
  res.setHeader('Cache-Control', 'no-cache, no-store, must-revalidate');
  res.setHeader('Pragma', 'no-cache');
  res.setHeader('Expires', '0');
  next();
});

// 托管前端静态资源
app.use(express.static(PUBLIC_DIR));

/**
 * 鉴权中间件：校验 Bearer 令牌，并把用户挂到 req.user
 */
function auth(req, res, next) {
  const header = req.headers.authorization || '';
  const t = header.startsWith('Bearer ') ? header.slice(7) : '';
  let payload = token.verify(t);
  // 兜底：部分反向代理会改写/注入 Authorization 头导致校验失败，
  // 此时改用 ?token= 查询参数里携带的令牌再验一次
  if (!payload && req.query && req.query.token) payload = token.verify(String(req.query.token));
  if (!payload) return res.status(401).json({ ok: false, msg: '未登录或登录已过期' });
  const user = store.findById(payload.uid);
  if (!user) return res.status(401).json({ ok: false, msg: '账号不存在' });
  req.user = user;
  next();
}

/**
 * 管理员中间件：在 auth 基础上再校验 role
 */
function adminOnly(req, res, next) {
  if (req.user.role !== 'admin') return res.status(403).json({ ok: false, msg: '需要管理员权限' });
  next();
}

// 统一成功/失败返回封装
const ok = (res, data) => res.json({ ok: true, ...data });
const fail = (res, code, msg) => res.status(code).json({ ok: false, msg });

/* ------------------------------- 公开：注册/登录 ----------------------------- */

// 版本标记：用于确认线上运行的后端代码版本
app.get('/api/version', (req, res) => {
  ok(res, {
    version: '20260918-v31-permanent-session',
    authQueryToken: true,
    adminAccount: 'zhongheci',
    multiClient: true, // 无状态令牌：同一账号可多端同时登录，互不挤下线
    tokenPermanent: true, // 登录态长期有效，不设过期时间
    dataFile: store.DATA_FILE // 账号数据存放位置（多端共用同一份，更新代码不丢）
  });
});

// 注册：账号 + 密码（可选昵称）。注册即提交申请，状态为 pending，
// 需管理员在「用户审批」中通过后才能登录（见 /api/admin/approve）
app.post('/api/auth/register', (req, res) => {
  const { account, password, nickname } = req.body || {};
  if (!account || !password) return fail(res, 400, '账号和密码不能为空');
  if (!/^[a-zA-Z0-9_]{3,20}$/.test(account)) return fail(res, 400, '账号需为 3-20 位字母/数字/下划线');
  if (String(password).length < 6) return fail(res, 400, '密码至少 6 位');
  if (store.findByAccount(account)) return fail(res, 409, '该账号已被注册');
  store.createUser({ account, password, nickname }); // status 默认 pending
  ok(res, { pending: true, msg: '注册申请已提交，请等待管理员审核通过后再登录' });
});

// 登录：校验账号密码 + 审批状态（管理员账号不受限）
app.post('/api/auth/login', (req, res) => {
  const { account, password } = req.body || {};
  if (!account || !password) return fail(res, 400, '请输入账号和密码');
  const user = store.findByAccount(account);
  if (!user || !store.verifyPassword(password, user.salt, user.hash)) {
    return fail(res, 401, '账号或密码错误');
  }
  if (user.role !== 'admin' && user.status && user.status !== 'approved') {
    if (user.status === 'pending') return fail(res, 403, '注册申请审核中，请等待管理员通过后再登录');
    return fail(res, 403, '该账号申请未通过，请联系管理员');
  }
  const tk = token.sign(user.id);
  ok(res, { token: tk, user: store.publicUser(user) });
});

/* ------------------------------- 需登录：个人/同步 ------------------------------- */

// 获取当前用户（资料 + 浏览记录），用于登录后拉取云端数据
app.get('/api/me', auth, (req, res) => {
  ok(res, { user: store.publicUser(req.user) });
});

// 更新个人资料（昵称/简介等），写入后即云端同步
app.put('/api/me/profile', auth, (req, res) => {
  const patch = req.body || {};
  const profile = { ...req.user.profile, ...patch };
  const updated = store.updateUser(req.user.id, { profile });
  ok(res, { user: store.publicUser(updated) });
});

// 获取浏览记录
app.get('/api/me/history', auth, (req, res) => {
  ok(res, { history: req.user.history || [] });
});

// 上报一条浏览记录（访问某页面时调用），最多保留 50 条，最新在前
app.post('/api/me/history', auth, (req, res) => {
  const { path, title } = req.body || {};
  if (!path) return fail(res, 400, '缺少 path');
  const entry = { path, title: title || path, ts: new Date().toISOString() };
  const history = [entry, ...(req.user.history || [])].slice(0, 50);
  const updated = store.updateUser(req.user.id, { history });
  ok(res, { history: updated.history });
});

// 清空浏览记录
app.delete('/api/me/history', auth, (req, res) => {
  const updated = store.updateUser(req.user.id, { history: [] });
  ok(res, { history: updated.history });
});

/* ------------------------------- 管理员：账号管理 ------------------------------- */

app.get('/api/admin/users', auth, adminOnly, (req, res) => {
  const list = store.loadUsers().map((u) => ({
    id: u.id, account: u.account, nickname: u.nickname, role: u.role, status: u.status || 'approved', createdAt: u.createdAt
  }));
  ok(res, { users: list });
});

app.delete('/api/admin/users/:id', auth, adminOnly, (req, res) => {
  const done = store.deleteUser(req.params.id);
  if (!done) return fail(res, 404, '账号不存在');
  ok(res, { msg: '已删除' });
});

/* ------------------------------- 管理员：注册审批 ------------------------------- */

// 待审批列表（status = pending 的注册申请）
app.get('/api/admin/pending', auth, adminOnly, (req, res) => {
  const list = store.loadUsers()
    .filter((u) => u.status === 'pending')
    .map((u) => ({ id: u.id, account: u.account, nickname: u.nickname, createdAt: u.createdAt }));
  ok(res, { pending: list });
});

// 通过申请：账号置为 approved，之后即可正常登录
app.post('/api/admin/approve', auth, adminOnly, (req, res) => {
  const { id } = req.body || {};
  const u = id && store.updateUser(id, { status: 'approved' });
  if (!u) return fail(res, 404, '账号不存在');
  ok(res, { msg: '已通过该用户的注册申请', user: store.publicUser(u) });
});

// 拒绝申请：直接移除该申请记录（对方可重新注册提交）
app.post('/api/admin/reject', auth, adminOnly, (req, res) => {
  const { id } = req.body || {};
  const user = id && store.findById(id);
  if (!user) return fail(res, 404, '账号不存在');
  store.deleteUser(id);
  ok(res, { msg: '已拒绝并移除该注册申请' });
});

/* ------------------------------- 启动 + 种子账号 ------------------------------- */

/**
 * 首次运行写入管理员账号：
 *   zhongheci / ZHC@123  （唯一管理员，可审批注册申请）
 * 同时清理早期自动创建的示例账号（admin / demo，默认密码已公开，存在安全隐患）。
 */
function ensureSeed() {
  // 清理早期示例账号（老演示账号含公开默认密码，按需求移除）
  const legacy = store.loadUsers().filter((u) => u.account === 'admin' || u.account === 'demo');
  for (const u of legacy) {
    store.deleteUser(u.id);
    console.log(`[seed] 已清理早期示例账号：${u.account}`);
  }
  if (!store.findByAccount('zhongheci')) {
    store.createUser({ account: 'zhongheci', password: 'ZHC@123', nickname: '管理员', role: 'admin', status: 'approved' });
    console.log('[seed] 已创建管理员账号：zhongheci / ZHC@123');
  }
}

// 注意：发布到云端时反向代理通过 PORT 环境变量注入端口，且必须绑定 0.0.0.0 才能被公网访问
app.listen(PORT, '0.0.0.0', () => {
  ensureSeed();
  console.log(`\n✅ 中和瓷平台已启动： http://localhost:${PORT}`);
  console.log('   管理员账号 -> zhongheci / ZHC@123（注册用户需管理员审批后方可登录）\n');
});
