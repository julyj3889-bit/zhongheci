# 广西中和瓷纹样素材库与数字化平台

响应式网站（电脑端 / 手机端均可正常访问），对标参考站「壮锦基因库与数字化平台」重新设计。
深墨底 + 中和瓷（青花/影青）纹样背景 + 半透明深色遮罩；含：登录门禁、多账号、账号信息/浏览记录
云端同步、首页全屏背景轮播 + 底部切换控件、子页面框架、响应式（移动端汉堡菜单）、可切换视频背景。

## 目录结构
```
.
├─ server/                 # 简易后端（Node.js + Express，零原生依赖）
│  ├─ server.js            # 服务入口 + API 路由
│  ├─ store.js             # 数据层（JSON 文件存储 + scrypt 密码加密）
│  ├─ token.js             # 登录令牌签发/校验（HMAC）
│  ├─ scripts/adduser.js   # 命令行账号管理（新增/删除/列出）
│  └─ data/users.json      # 运行时生成的账号数据（已 gitignore）
└─ public/                 # 前端（原生 HTML/CSS/JS，无构建步骤）
   ├─ index.html           # 首页（英雄区 + 背景轮播 + 瓷纹样分类卡片）
   ├─ pages/               # 子页面框架：瓷纹样素材库 / 纹样智能体 / 瓷体验馆
   └─ assets/
      ├─ css/style.css
      ├─ js/{common.js, home.js}
      ├─ images/           # 中和瓷纹样 SVG（程序化生成，可替换为实拍图）
      └─ video/            # 放置中和瓷主题视频（zhonghe.mp4 / teaching.mp4）
```

## 本地运行
```bash
cd server
npm install          # 安装 express（已装可跳过）
npm start            # 默认 http://localhost:3000
```
浏览器打开 http://localhost:3000 即可。首次启动自动创建示例账号：
- 管理员：admin / Admin@123
- 体验用户：demo / Demo@123

## 登录权限说明
- **首页可公开浏览**；点击「瓷纹样素材库 / 纹样智能体 / 瓷体验馆」或首页「探索素材库」按钮时，
  若未登录会自动弹出账号密码登录弹窗，登录成功后跳转对应页面。
- **子页面受保护**：未登录直接进入子页面会被整体模糊并强制弹登录。
- **多账号隔离**：每个账号的 profile（昵称/简介）与浏览记录独立存储。
- **云端同步 + 多端互通**：登录态令牌存于 localStorage；同一账号在电脑/手机登录，
  均从服务端拉取相同资料与浏览记录；在「个人中心 / 浏览记录」修改后写回服务端。
- **密码安全**：前端仅传输一次用于校验；后端用 Node crypto.scrypt 加盐哈希存储，不存明文。

## 账号管理（简易后台，命令行）
```bash
node server/scripts/adduser.js add <账号> <密码> [昵称] [--admin]   # 新增账号（--admin 设为管理员）
node server/scripts/adduser.js list                                 # 列出全部账号
node server/scripts/adduser.js del <账号>                           # 删除账号
```
管理员账号（role=admin）还可登录后在「个人中心」之外通过 API `/api/admin/users` 管理账号。

## 背景视频（可选）
- 把中和瓷主题视频放到 `public/assets/video/`：
  - `zhonghe.mp4`  —— 首页全屏背景视频（右上角「主题视频」按钮启用；缺失则自动回退纹样图并提示）
  - `teaching.mp4` —— 教学视频（首页「观看教学视频」弹窗内播放）
- 纹样图背景由 `assets/images/porcelain-bg*.svg` 程序化生成（青花/影青/金彩三款），可直接替换为实拍瓷纹样图。

## 部署
- 方式一（单进程）：在服务器 `npm install && npm start`，用 Nginx/Caddy 反代 3000 端口并配置 HTTPS。
- 方式二（前后端分离）：`server/` 部署为 API 服务；`public/` 交由任意静态托管（OSS/Nginx/CDN）。
  此时需在前端 `public/assets/js/common.js` 顶部将 `API` 改为后端域名，并放开服务端 CORS。
- 生产建议：通过环境变量设置 `JWT_SECRET`（令牌签名密钥）与 `PORT`。

## 技术栈
前端：原生 HTML/CSS/JS（移动端汉堡菜单、视口自适应、CSS 变量主题、SVG 瓷纹样）。
后端：Node.js + Express；存储用 JSON 文件（可平滑替换为数据库）。
