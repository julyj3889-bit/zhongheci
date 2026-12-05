/**
 * scripts/adduser.js —— 后端账号管理命令行工具
 * ----------------------------------------------------------------------------
 * 用法（在项目根目录执行）：
 *   添加普通账号： node server/scripts/adduser.js add <账号> <密码> [昵称]
 *   添加管理员：   node server/scripts/adduser.js add <账号> <密码> [昵称] --admin
 *   列出全部账号： node server/scripts/adduser.js list
 *   删除账号：     node server/scripts/adduser.js del <账号>
 *
 * 示例：
 *   node server/scripts/adduser.js add zhangsan Zhang@123 张三
 *   node server/scripts/adduser.js list
 */

const store = require('../store');

const [cmd, account, password, nickname, flag] = process.argv.slice(2);

function help() {
  console.log(`
壮锦平台 · 账号管理工具
  添加账号:  node server/scripts/adduser.js add <账号> <密码> [昵称] [--admin]
  账号列表:  node server/scripts/adduser.js list
  删除账号:  node server/scripts/adduser.js del <账号>
`);
}

(async () => {
  try {
    if (cmd === 'add') {
      if (!account || !password) return help();
      if (!/^[a-zA-Z0-9_]{3,20}$/.test(account)) return console.log('❌ 账号需为 3-20 位字母/数字/下划线');
      if (String(password).length < 6) return console.log('❌ 密码至少 6 位');
      if (store.findByAccount(account)) return console.log('❌ 该账号已存在');
      const role = flag === '--admin' ? 'admin' : 'user';
      store.createUser({ account, password, nickname, role });
      console.log(`✅ 已创建${role === 'admin' ? '管理员' : ''}账号：${account}`);
    } else if (cmd === 'list') {
      const list = store.loadUsers().map((u) => `${u.role.padEnd(5)} ${u.account.padEnd(16)} ${u.nickname}`);
      console.log('角色   账号              昵称\n' + list.join('\n'));
    } else if (cmd === 'del') {
      const u = store.findByAccount(account);
      if (!u) return console.log('❌ 账号不存在');
      store.deleteUser(u.id);
      console.log(`✅ 已删除账号：${account}`);
    } else {
      help();
    }
  } catch (e) {
    console.error('❌ 执行失败：', e.message);
    process.exit(1);
  }
})();
