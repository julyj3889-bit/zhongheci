/* =============================================================
   common.js —— 全站公共脚本（所有页面统一引入）
   职责：
     1) 注入顶部导航栏 + 登录门禁弹窗（保证“未登录不可浏览”）
     2) 账号密码登录 / 注册，令牌存 localStorage（登录状态保存）
     3) 登录后从服务端拉取个人资料与浏览记录（云端同步、多端互通）
     4) 浏览页面自动上报记录；提供“个人中心 / 浏览记录 / 退出”菜单
   说明：前端只持有令牌，密码仅在登录/注册时经 HTTPS 传给后端做校验，
        后端用 scrypt 加盐哈希存储（见 server/store.js）。
   ============================================================= */
(function () {
  'use strict';

  /* --------------------------- 基础配置 --------------------------- */
  // 公开版开关：全站免登录、免门禁，内容与带门禁版本完全一致。
  // 打开后：不再弹登录窗、右上角不显示登录/用户入口、所有页面直接可浏览。
  var PUBLIC_NO_GATE = true;
  var API = '';                         // 同源部署，API 相对路径即可
  var TOKEN_KEY = 'zj_token';           // 本地存储的登录令牌
  var USER_KEY = 'zj_user';             // 缓存的用户信息
  var state = { token: null, user: null };
  var pendingRedirect = null;   // 登录后要跳转的受保护页面

  // 受限页面（必须登录才能浏览）：知识图谱 / 标本展示 / 基因库 / 智能体 / 体验馆 / 创新坊
  // 公开版：清空受限清单 → 全站无门禁
  var RESTRICTED = PUBLIC_NO_GATE ? [] : [
    '/pages/knowledge.html', '/pages/specimen.html', '/pages/genes.html',
    '/pages/agent.html', '/pages/experience.html', '/pages/innovation.html'
  ];
  function isRestrictedHref(href) {
    if (!href || PUBLIC_NO_GATE) return false;
    var p = href.split('?')[0].split('#')[0];
    return RESTRICTED.indexOf(p) !== -1;
  }
  function isRestrictedPage() {
    if (PUBLIC_NO_GATE) return false;
    var p = location.pathname;
    if (p === '/' || p === '' || p.endsWith('index.html')) return false;
    return RESTRICTED.indexOf(p) !== -1;
  }

  /* --------------------------- 小工具 --------------------------- */
  // 统一封装 fetch：自动附带 Bearer 令牌
  function api(path, opts) {
    opts = opts || {};
    opts.headers = opts.headers || {};
    opts.headers['Content-Type'] = 'application/json';
    if (state.token) opts.headers['Authorization'] = 'Bearer ' + state.token;
    // 双通道携带令牌：除 Authorization 头外再附加 ?token= 查询参数，
    // 兼容部分反向代理剥离 Authorization 头导致登录态校验失败的情况
    var url = API + path;
    if (state.token) url += (url.indexOf('?') === -1 ? '?' : '&') + 'token=' + encodeURIComponent(state.token);
    return fetch(url, opts).then(function (res) {
      // 先取文本再解析，避免后端未启动/返回空响应时抛出难懂的 JSON 错误
      return res.text().then(function (text) {
        var data = null;
        try { data = text ? JSON.parse(text) : null; } catch (e) { data = null; }
        if (!res.ok || !data || data.ok === false) {
          var msg;
          if (data && data.msg) {
            msg = data.msg;                              // 后端返回的业务错误（如“密码至少 6 位”）
          } else if (res.status === 404 || !text) {
            msg = '无法连接后端服务，请先在 server 目录运行 npm start，再通过 http://localhost:3000 访问';
          } else {
            msg = '请求失败 ' + res.status;
          }
          var err = new Error(msg);
          err.status = res.status; throw err;
        }
        return data;
      });
    }, function () {
      // 网络层失败（连接被拒绝等）：后端根本没启动
      var err = new Error('无法连接后端服务，请先在 server 目录运行 npm start，再通过 http://localhost:3000 访问');
      err.status = 0; throw err;
    });
  }

  function $(sel, root) { return (root || document).querySelector(sel); }
  // 转义 HTML，防止昵称/简介/记录标题中的特殊字符破坏结构
  function escapeHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function saveToken(t) { state.token = t; localStorage.setItem(TOKEN_KEY, t); }
  function getCachedUser() { try { return JSON.parse(localStorage.getItem(USER_KEY) || 'null'); } catch (e) { return null; } }
  function saveUser(u) { state.user = u; localStorage.setItem(USER_KEY, JSON.stringify(u)); }

  // 轻量提示
  function toast(msg, type) {
    var t = el('div', 'toast ' + (type || ''), msg);
    document.body.appendChild(t);
    setTimeout(function () { t.classList.add('show'); }, 10);
    setTimeout(function () { t.classList.remove('show'); setTimeout(function () { t.remove(); }, 300); }, 2200);
  }

  /* --------------------------- 注入导航 + 登录弹窗 --------------------------- */
  function buildChrome() {
    // 导航分两行：第一行 = 左侧长标题 + 右侧（时钟/登录）；
    // 第二行 = 独立菜单栏（首页 / 中和瓷简介 / 知识图谱 / 标本展示 / 基因库），整体水平居中
    var nav = el('header', 'nav');
    nav.innerHTML =
      '<div class="nav__top">' +
        '<a class="nav__brand" href="/index.html"><span class="seal">瓷</span><span class="full">广西中和瓷纹样素材库与数字化平台</span></a>' +
        '<div class="nav__right">' +
          '<div class="nav__clock" id="navClock"><span class="d1"></span><span class="d2"></span></div>' +
          '<div class="nav__user" id="navUser"></div>' +
          '<button class="nav__toggle" id="navToggle" aria-label="菜单"><span></span><span></span><span></span></button>' +
        '</div>' +
      '</div>' +
      '<nav class="nav__bar">' +
        '<ul class="nav__menu" id="navMenu">' +
          '<li><a href="/index.html" data-page="index">首页</a></li>' +
          '<li><a href="/pages/intro.html" data-page="intro">中和瓷简介</a></li>' +
          '<li><a href="/pages/knowledge.html" data-page="knowledge">知识图谱</a></li>' +
          '<li><a href="/pages/specimen.html" data-page="specimen">标本展示</a></li>' +
          '<li><a href="/pages/genes.html" data-page="genes">基因库</a></li>' +
          '<li><a href="/pages/agent.html" data-page="agent">智能体</a></li>' +
          '<li><a href="/pages/experience.html" data-page="experience">体验馆</a></li>' +
          '<li><a href="/pages/innovation.html" data-page="innovation">创新坊</a></li>' +
        '</ul>' +
      '</nav>';
    document.body.insertBefore(nav, document.body.firstChild);

    // 登录门禁弹窗
    var overlay = el('div', 'login-overlay hidden');
    overlay.id = 'loginOverlay';
    overlay.innerHTML =
      '<div class="login-card">' +
        '<h2>广西中和瓷纹样素材库</h2>' +
        '<div class="login-tabs">' +
          '<button data-tab="login" class="active">登录</button>' +
          '<button data-tab="register">注册</button>' +
        '</div>' +
        '<form id="authForm" autocomplete="off">' +
          '<div class="form-group" id="grpNick" style="display:none">' +
            '<label>昵称</label><input id="fNick" type="text" placeholder="用于展示的名字" maxlength="20" />' +
          '</div>' +
          '<div class="form-group">' +
            '<label>账号</label><input id="fAccount" type="text" placeholder="3-20 位字母/数字/下划线" maxlength="20" />' +
          '</div>' +
          '<div class="form-group">' +
            '<label>密码</label><input id="fPassword" type="password" placeholder="至少 6 位" maxlength="40" />' +
          '</div>' +
          '<button type="submit" class="login-submit" id="authSubmit">登 录</button>' +
          '<div class="login-msg" id="authMsg"></div>' +
        '</form>' +
      '</div>';

    // 环境自检：本页必须通过后端端口(3000)或线上域名访问，登录/注册才能连通。
    // 直接双击 HTML 文件(file://)或静态预览面板中都没有后端，提前给出醒目提示，
    // 避免误以为是账号或系统故障。生产部署（80/443，端口为空）不受影响。
    if (location.protocol === 'file:' || (location.port && location.port !== '3000')) {
      var envWarn = el('div', 'login-envwarn');
      envWarn.innerHTML = '当前是静态预览/本地文件环境，登录/注册不可用。<br/>请在浏览器地址栏访问 <b>http://localhost:3000</b>';
      overlay.querySelector('.login-card').appendChild(envWarn);
    }
    document.body.appendChild(overlay);

    // 高亮当前页
    var key = location.pathname.endsWith('index.html') || location.pathname === '/' || location.pathname === ''
      ? 'index' : (location.pathname.split('/').pop().replace('.html', ''));
    var link = nav.querySelector('a[data-page="' + key + '"]');
    if (link) link.classList.add('active');

    // 受保护入口拦截：未登录点击受限菜单 → 先弹登录（登录后按 pendingRedirect 进入）
    nav.querySelectorAll('.nav__menu a').forEach(function (a) {
      a.addEventListener('click', guardNav);
    });
  }

  /* --------------------------- 登录 / 注册 表单 --------------------------- */
  var mode = 'login'; // 当前表单模式

  function wireAuth() {
    if (PUBLIC_NO_GATE) return; // 公开版：不挂载登录/注册交互
    var overlay = $('#loginOverlay');
    var form = $('#authForm');
    var msg = $('#authMsg');
    var grpNick = $('#grpNick');
    var submit = $('#authSubmit');

    // 切换 登录 / 注册
    overlay.querySelectorAll('.login-tabs button').forEach(function (b) {
      b.addEventListener('click', function () {
        mode = b.dataset.tab;
        overlay.querySelectorAll('.login-tabs button').forEach(function (x) { x.classList.remove('active'); });
        b.classList.add('active');
        grpNick.style.display = (mode === 'register') ? 'block' : 'none';
        submit.textContent = (mode === 'register') ? '注 册' : '登 录';
        msg.textContent = ''; msg.className = 'login-msg';
      });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var account = $('#fAccount').value.trim();
      var password = $('#fPassword').value;
      var nick = $('#fNick').value.trim();
      msg.textContent = ''; msg.className = 'login-msg';

      // 前端基础校验（后端会再次校验）
      if (!account || !password) { msg.textContent = '请输入账号和密码'; msg.className = 'login-msg err'; return; }
      if (mode === 'register') {
        if (!/^[a-zA-Z0-9_]{3,20}$/.test(account)) { msg.textContent = '账号需 3-20 位字母/数字/下划线'; msg.className = 'login-msg err'; return; }
        if (password.length < 6) { msg.textContent = '密码至少 6 位'; msg.className = 'login-msg err'; return; }
      }

      var url = mode === 'register' ? '/api/auth/register' : '/api/auth/login';
      var body = mode === 'register'
        ? { account: account, password: password, nickname: nick || account }
        : { account: account, password: password };

      api(url, { method: 'POST', body: JSON.stringify(body) })
        .then(function (data) {
          // 注册 = 提交申请：后端返回 pending，不发放令牌，等待管理员审核
          if (mode === 'register') {
            msg.textContent = data.msg || '注册申请已提交，请等待管理员审核通过后再登录';
            msg.className = 'login-msg ok';
            form.reset();
            return;
          }
          saveToken(data.token);
          saveUser(data.user);
          msg.textContent = '登录成功，正在进入…'; msg.className = 'login-msg ok';
          unlock(data.user);
          form.reset();
          // 若是点击受保护页面/按钮后弹出的登录，登录成功后跳转过去
          if (pendingRedirect) { var t = pendingRedirect; pendingRedirect = null; setTimeout(function () { location.href = t; }, 400); }
        })
        .catch(function (err) {
          msg.textContent = err.message || '操作失败'; msg.className = 'login-msg err';
        });
    });
  }

  /* --------------------------- 用户菜单（已登录） --------------------------- */
  function renderUser(user) {
    var box = $('#navUser');
    box.innerHTML = '';
    var chip = el('div', 'user-chip');
    var initial = (user.nickname || user.account || '?').charAt(0).toUpperCase();
    chip.innerHTML = '<span class="avatar">' + initial + '</span><span>' + escapeHtml(user.nickname || user.account) + '</span>';
    box.appendChild(chip);

    var dd = el('div', 'dropdown');
    dd.innerHTML =
      (user.role === 'admin' ? '<button data-act="approve">用户审批</button>' : '') +
      '<button data-act="profile">个人中心</button>' +
      '<button data-act="history">浏览记录</button>' +
      '<button data-act="logout">退出登录</button>';
    box.appendChild(dd);

    chip.addEventListener('click', function (e) {
      e.stopPropagation();
      dd.classList.toggle('open');
    });
    document.addEventListener('click', function () { dd.classList.remove('open'); });

    var apBtn = dd.querySelector('[data-act="approve"]');
    if (apBtn) apBtn.addEventListener('click', openApprovals);
    dd.querySelector('[data-act="profile"]').addEventListener('click', openProfile);
    dd.querySelector('[data-act="history"]').addEventListener('click', openHistory);
    dd.querySelector('[data-act="logout"]').addEventListener('click', function () {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
      state.token = null; state.user = null;
      location.reload(); // 重新走门禁
    });
  }

  /* --------------------------- 用户审批（管理员） --------------------------- */
  // 列出 status=pending 的注册申请，管理员可「通过 / 拒绝」
  function openApprovals() {
    modal('用户审批', '<div id="apprList" class="hist-list">加载中…</div>');
    loadPending();
    function loadPending() {
      api('/api/admin/pending').then(function (d) {
        var list = $('#apprList');
        if (!d.pending.length) { list.textContent = '暂无待审批的注册申请'; return; }
        list.innerHTML = '';
        d.pending.forEach(function (u) {
          var item = el('div', 'appr-item');
          item.innerHTML =
            '<div class="appr-info"><b>' + escapeHtml(u.nickname || u.account) + '</b>' +
            '<span>' + escapeHtml(u.account) + ' · ' + fmtTime(u.createdAt) + '</span></div>' +
            '<div class="appr-actions">' +
              '<button class="ok" data-id="' + u.id + '">通过</button>' +
              '<button class="no" data-id="' + u.id + '">拒绝</button>' +
            '</div>';
          list.appendChild(item);
        });
        list.querySelectorAll('button.ok').forEach(function (b) {
          b.addEventListener('click', function () { decide('/api/admin/approve', b.dataset.id); });
        });
        list.querySelectorAll('button.no').forEach(function (b) {
          b.addEventListener('click', function () { decide('/api/admin/reject', b.dataset.id); });
        });
      }).catch(function (e) { $('#apprList').textContent = e.message; });
    }
    function decide(url, id) {
      api(url, { method: 'POST', body: JSON.stringify({ id: id }) })
        .then(function (r) { toast(r.msg || '已处理'); loadPending(); })
        .catch(function (e) { toast(e.message || '操作失败', 'err'); });
    }
  }

  /* --------------------------- 个人中心（资料云端同步） --------------------------- */
  function openProfile() {
    var u = state.user || getCachedUser() || {};
    var m = modal('个人中心',
      '<div class="form-group"><label>昵称</label><input id="pNick" type="text" value="' + escapeHtml(u.nickname || '') + '" maxlength="20"/></div>' +
      '<div class="form-group"><label>简介</label><input id="pBio" type="text" value="' + escapeHtml((u.profile && u.profile.bio) || '') + '" maxlength="60" placeholder="一句话介绍自己"/></div>' +
      '<button class="login-submit" id="pSave">保存并同步</button>' +
      '<div class="login-msg" id="pMsg"></div>');
    $('#pSave').addEventListener('click', function () {
      var patch = { nickname: $('#pNick').value.trim() || u.account, bio: $('#pBio').value.trim() };
      api('/api/me/profile', { method: 'PUT', body: JSON.stringify(patch) })
        .then(function (d) {
          saveUser(d.user); renderUser(d.user);
          $('#pMsg').textContent = '已同步到云端 ✓'; $('#pMsg').className = 'login-msg ok';
          setTimeout(closeModal, 1200);
        })
        .catch(function (e) { $('#pMsg').textContent = e.message; $('#pMsg').className = 'login-msg err'; });
    });
  }

  /* --------------------------- 浏览记录（云端同步） --------------------------- */
  function openHistory() {
    var m = modal('我的浏览记录', '<div id="histList" class="hist-list">加载中…</div>');
    api('/api/me/history').then(function (d) {
      var list = $('#histList');
      if (!d.history.length) { list.textContent = '暂无浏览记录'; return; }
      list.innerHTML = '';
      d.history.forEach(function (h) {
        var item = el('div', 'hist-item');
        item.innerHTML = '<span class="t">' + escapeHtml(h.title || h.path) + '</span><span class="time">' + fmtTime(h.ts) + '</span>';
        list.appendChild(item);
      });
      var clear = el('button', 'login-submit', '清空记录');
      clear.style.marginTop = '14px';
      clear.addEventListener('click', function () {
        api('/api/me/history', { method: 'DELETE' }).then(function () { openHistory(); });
      });
      list.appendChild(clear);
    }).catch(function (e) { $('#histList').textContent = e.message; });
  }

  function fmtTime(ts) {
    var d = new Date(ts), p = function (n) { return (n < 10 ? '0' : '') + n; };
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + ' ' + p(d.getHours()) + ':' + p(d.getMinutes());
  }

  // 简易模态框
  var modalEl = null;
  // width 可选：自定义弹窗宽度（像素），默认 420px；视频类弹窗建议传 900
  function modal(title, bodyHtml, width) {
    closeModal();
    var w = width && Number(width) > 0 ? Number(width) : 420;
    modalEl = el('div', 'login-overlay');
    modalEl.innerHTML = '<div class="login-card" style="max-width:' + w + 'px"><h2>' + title + '</h2><div class="sub"></div>' + bodyHtml + '</div>';
    document.body.appendChild(modalEl);
    modalEl.addEventListener('click', function (e) { if (e.target === modalEl) closeModal(); });
    return modalEl;
  }
  function closeModal() { if (modalEl) { modalEl.remove(); modalEl = null; } }

  /* --------------------------- 浏览记录上报 --------------------------- */
  // 各页面在 <script> 中设置 window.PAGE_INFO = {path, title}
  function recordVisit() {
    var info = window.PAGE_INFO;
    if (!info || !state.token) return;
    api('/api/me/history', { method: 'POST', body: JSON.stringify(info) })
      .catch(function () { /* 失败不影响浏览 */ });
  }

  /* --------------------------- 解锁 / 锁定 --------------------------- */
  function unlock(user) {
    saveUser(user);
    var ov = $('#loginOverlay'); if (ov) ov.classList.add('hidden');
    document.body.classList.remove('locked');
    renderUser(user);
    recordVisit(); // 进入本页即记录一次
  }
  // 受限页面且未登录时调用：弹出登录窗（不模糊页面，保持版式不变）
  function lock() {
    document.body.classList.remove('locked');
    openLogin();
  }

  // 弹窗形式打开登录；redirect 记录登录后要跳去的受保护页面
  function openLogin(redirect) {
    if (PUBLIC_NO_GATE) return; // 公开版：永不弹出登录窗
    pendingRedirect = redirect || null;
    var ov = $('#loginOverlay');
    if (ov) ov.classList.remove('hidden');
  }

  // 未登录：右上角显示“登录”按钮（点击弹登录窗）
  function renderGuest() {
    var box = $('#navUser');
    if (!box) return;
    box.innerHTML = '';
    if (PUBLIC_NO_GATE) return; // 公开版：右上角不显示任何登录入口
    var btn = el('button', 'btn-login', '登录');
    btn.addEventListener('click', function () { openLogin(); });
    box.appendChild(btn);
  }

  // 受保护入口拦截：未登录且目标为受限页面 → 阻止跳转并弹登录；已登录或目标为公开页 → 直接放行
  function guardNav(e) {
    if (PUBLIC_NO_GATE) return; // 公开版：菜单点击一律直接放行
    if (state.token) return; // 已登录（localStorage 有令牌）直接放行，全站通用，无需重复登录
    var href = this.getAttribute('href');
    if (!isRestrictedHref(href)) return; // 公开页面（首页 / 简介）直接打开
    e.preventDefault();
    openLogin(href); // 登录成功后跳转至该受限页面
  }

  // 拉取当前登录用户（校验令牌有效性）
  function loadMe() {
    return api('/api/me').then(function (d) { return d.user; })
      .catch(function (err) {
        // 仅当后端明确返回 401（令牌已失效）才要求重新登录；
        // 网络抖动 / 后端暂未启动等其它错误：信任本地令牌，保持已登录，不弹登录框
        if (err && err.status === 401) return null;
        return state.user || getCachedUser();
      });
  }

  /* --------------------------- 汉堡菜单 --------------------------- */
  function wireMenu() {
    var toggle = $('#navToggle');
    var menu = $('#navMenu');
    if (!toggle) return;
    toggle.addEventListener('click', function (e) { e.stopPropagation(); menu.classList.toggle('open'); });
    menu.addEventListener('click', function (e) { if (e.target.tagName === 'A') menu.classList.remove('open'); });
    document.addEventListener('click', function () { menu.classList.remove('open'); });
  }

  /* --------------------------- 初始化门禁 --------------------------- */
  /* --------------------------- 实时时间 + 农历 --------------------------- */
  // 农历数据表（1900-2100）：每年 1 个十六进制数，
  // 低 4 位 = 闰月月份（0 表示无闰月），第 5 位起为 1-12 月大小（1=30天，0=29天），
  // 第 17 位（0x10000）= 闰月大小。基准：1900-01-31 为农历 1900 年正月初一。
  var LUNAR_INFO = [
    0x04bd8,0x04ae0,0x0a570,0x054d5,0x0d260,0x0d950,0x16554,0x056a0,0x09ad0,0x055d2,//1900-1909
    0x04ae0,0x0a5b6,0x0a4d0,0x0d250,0x1d255,0x0b540,0x0d6a0,0x0ada2,0x095b0,0x14977,//1910-1919
    0x04970,0x0a4b0,0x0b4b5,0x06a50,0x06d40,0x1ab54,0x02b60,0x09570,0x052f2,0x04970,//1920-1929
    0x06566,0x0d4a0,0x0ea50,0x06e95,0x05ad0,0x02b60,0x186e3,0x092e0,0x1c8d7,0x0c950,//1930-1939
    0x0d4a0,0x1d8a6,0x0b550,0x056a0,0x1a5b4,0x025d0,0x092d0,0x0d2b2,0x0a950,0x0b557,//1940-1949
    0x06ca0,0x0b550,0x15355,0x04da0,0x0a5b0,0x14573,0x052b0,0x0a9a8,0x0e950,0x06aa0,//1950-1959
    0x0aea6,0x0ab50,0x04b60,0x0aae4,0x0a570,0x05260,0x0f263,0x0d950,0x05b57,0x056a0,//1960-1969
    0x096d0,0x04dd5,0x04ad0,0x0a4d0,0x0d4d4,0x0d250,0x0d558,0x0b540,0x0b5a0,0x195a6,//1970-1979
    0x095b0,0x049b0,0x0a974,0x0a4b0,0x0b27a,0x06a50,0x06d40,0x0af46,0x0ab60,0x09570,//1980-1989
    0x04af5,0x04970,0x064b0,0x074a3,0x0ea50,0x06b58,0x055c0,0x0ab60,0x096d5,0x092e0,//1990-1999
    0x0c960,0x0d954,0x0d4a0,0x0da50,0x07552,0x056a0,0x0abb7,0x025d0,0x092d0,0x0cab5,//2000-2009
    0x0a950,0x0b4a0,0x0baa4,0x0ad50,0x055d9,0x04ba0,0x0a5b0,0x15176,0x052b0,0x0a930,//2010-2019
    0x07954,0x06aa0,0x0ad50,0x05b52,0x04b60,0x0a6e6,0x0a4e0,0x0d260,0x0ea65,0x0d530,//2020-2029
    0x05aa0,0x076a3,0x096d0,0x04afb,0x04ad0,0x0a4d0,0x1d0b6,0x0d250,0x0d520,0x0dd45,//2030-2039
    0x0b5a0,0x056d0,0x055b2,0x049b0,0x0a577,0x0a4b0,0x0aa50,0x1b255,0x06d20,0x0ada0,//2040-2049
    0x14b63,0x09370,0x049f8,0x04970,0x064b0,0x168a6,0x0ea50,0x06b20,0x1a6c4,0x0aae0,//2050-2059
    0x0a2e0,0x0d2e3,0x0c960,0x0d557,0x0d4a0,0x0da50,0x05d55,0x056a0,0x0a6d0,0x055d4,//2060-2069
    0x052d0,0x0a9b8,0x0a950,0x0b4a0,0x0b6a6,0x0ad50,0x055a0,0x0aba4,0x0a5b0,0x052b0,//2070-2079
    0x0b273,0x06930,0x07337,0x06aa0,0x0ad50,0x14b55,0x04b60,0x0a570,0x054e4,0x0d160,//2080-2089
    0x0e968,0x0d520,0x0daa0,0x16aa6,0x056d0,0x04ae0,0x0a9d4,0x0a4d0,0x0d150,0x0f252,//2090-2099
    0x0d520//2100
  ];
  var LUNAR_MONTHS = ['正','二','三','四','五','六','七','八','九','十','冬','腊'];
  var LUNAR_DAYS = ['初一','初二','初三','初四','初五','初六','初七','初八','初九','初十',
                    '十一','十二','十三','十四','十五','十六','十七','十八','十九','二十',
                    '廿一','廿二','廿三','廿四','廿五','廿六','廿七','廿八','廿九','三十'];
  var GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸'];
  var ZHI = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥'];
  var ZODIAC = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'];

  // 某年闰哪个月（0=无闰月）
  function leapMonth(y) { return LUNAR_INFO[y - 1900] & 0xf; }
  // 某年闰月的天数
  function leapDays(y) { return leapMonth(y) ? ((LUNAR_INFO[y - 1900] & 0x10000) ? 30 : 29) : 0; }
  // 农历 y 年 m 月（1-12，闰月记为负数或用 leap 标记）的天数
  function monthDays(y, m) { return (LUNAR_INFO[y - 1900] & (0x10000 >> m)) ? 30 : 29; }
  // 农历 y 年总天数
  function lYearDays(y) {
    var sum = 348, i, info = LUNAR_INFO[y - 1900];
    for (i = 0x8000; i > 0x8; i >>= 1) sum += (info & i) ? 1 : 0;
    return sum + leapDays(y);
  }

  // 公历日期 -> 农历 {year, month, day, isLeap}（标准算法，基准 1900-01-31 = 农历正月初一）
  function solarToLunar(date) {
    var offset = Math.floor((date - new Date(1900, 0, 31)) / 86400000);
    var y = 1900, temp = 0;
    // 1) 先按整年扣减，定位农历年
    for (; y < 2101 && offset > 0; y++) { temp = lYearDays(y); offset -= temp; }
    if (offset < 0) { offset += temp; y--; }
    // 2) 再逐月扣减，定位农历月/日
    var leap = leapMonth(y), isLeap = false, m = 1;
    for (; m < 13 && offset > 0; m++) {
      if (leap > 0 && m === leap + 1 && !isLeap) { --m; isLeap = true; temp = leapDays(y); }
      else { temp = monthDays(y, m); }
      if (isLeap && m === leap + 1) isLeap = false;
      offset -= temp;
    }
    if (offset === 0 && leap > 0 && m === leap + 1) {
      if (isLeap) isLeap = false; else { isLeap = true; --m; }
    }
    if (offset < 0) { offset += temp; --m; }
    return { year: y, month: m, day: offset + 1, isLeap: isLeap };
  }

  // 干支纪年（以农历年为准）
  function ganzhi(lunarYear) {
    var idx = (lunarYear - 4) % 60;
    return GAN[idx % 10] + ZHI[idx % 12] + '年 · ' + ZODIAC[idx % 12];
  }

  // 启动导航栏右上角实时时钟
  function startClock() {
    var box = $('#navClock');
    if (!box) return;
    var d1 = box.querySelector('.d1'), d2 = box.querySelector('.d2');
    var WEEK = ['星期日','星期一','星期二','星期三','星期四','星期五','星期六'];
    function tick() {
      var now = new Date();
      var dateStr = now.getFullYear() + '-' + (now.getMonth() + 1) + '-' + now.getDate();
      d1.textContent = dateStr + ' ' + WEEK[now.getDay()];
      var lu = solarToLunar(now);
      d2.textContent = ganzhi(lu.year) + LUNAR_MONTHS[lu.month - 1] + '月' + LUNAR_DAYS[lu.day - 1]
        + (lu.isLeap ? '（闰）' : '');
    }
    tick();
    setInterval(tick, 1000); // 每秒刷新（跨天/跨月自动更新）
  }

  function init() {
    buildChrome();
    wireAuth();
    wireMenu();
    startClock(); // 导航菜单栏右端实时时间（公历 + 农历）

    // 公开版：不做登录态校验、不弹登录窗、右上角不留登录入口
    if (PUBLIC_NO_GATE) {
      var nb = $('#navUser'); if (nb) nb.innerHTML = '';
      return;
    }

    var tok = localStorage.getItem(TOKEN_KEY);
    if (tok) {
      state.token = tok;
      loadMe().then(function (user) {
        if (user) {
          unlock(user); // 令牌有效：直接解锁（公开页/受限页均可浏览）
        } else {
          // 令牌失效：清空并回到未登录，若当前为受限页则弹登录
          localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(USER_KEY);
          state.token = null; state.user = null;
          renderGuest();
          if (isRestrictedPage()) openLogin();
        }
      });
    } else {
      // 未登录：右上角显示登录按钮；若当前页为受限页面则直接弹出登录窗
      renderGuest();
      if (isRestrictedPage()) openLogin();
    }
  }

  document.addEventListener('DOMContentLoaded', init);

  // 暴露给页面调用的接口
  window.App = {
    recordVisit: recordVisit,
    getUser: function () { return state.user || getCachedUser(); },
    openModal: modal,
    closeModal: closeModal,
    toast: toast
  };
})();
