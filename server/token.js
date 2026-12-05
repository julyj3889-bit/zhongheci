/**
 * token.js —— 登录态令牌工具（HMAC 签名，零依赖）
 * ----------------------------------------------------------------------------
 * 设计：
 *  - 令牌格式： base64url(payload) + "." + base64url(HMAC-SHA256(payload, SECRET))
 *  - payload 包含 uid（用户 id）、iat（签发时间）、exp（0 = 长期有效）
 *  - 前端把令牌存到 localStorage，之后每次请求在 Authorization 头携带
 *  - 服务端只校验签名（+ 账号是否仍存在），不校验过期时间
 *
 * 为什么不做过期：
 *  - 需求是“链接与登录态永久有效”——同一条分享链接在任何设备、任何时间打开
 *    都应保持已登录状态，不应出现 30 天后被强制登出的情况。
 *  - 令牌是“无状态”的：服务端不保存会话表，所以同一账号可以在任意多台设备
 *    同时登录、互不影响，彼此也不会把对方挤下线。
 *  - 失效途径：管理员删除该账号后令牌立即失效（校验时找不到用户）；
 *    或账号被拒绝/重置。日常使用不会过期。
 *
 * 安全提示：生产环境请通过环境变量 JWT_SECRET 设置一个足够随机的长密钥，
 * 例如： JWT_SECRET=$(openssl rand -hex 32) node server.js
 */

const crypto = require('crypto');

const SECRET = process.env.JWT_SECRET || 'zhuangjin-platform-default-secret-please-change-in-prod';
const TOKEN_TTL_MS = 0; // 0 = 长期有效（签发时 exp 记为 0，校验时不再判断过期）

function base64url(buf) {
  return Buffer.from(buf).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function fromBase64url(str) {
  str = str.replace(/-/g, '+').replace(/_/g, '/');
  while (str.length % 4) str += '=';
  return Buffer.from(str, 'base64');
}

/**
 * 签发令牌
 * @param {string} uid 用户 id
 */
function sign(uid) {
  const header = { alg: 'HS256', typ: 'JWT' };
  // exp: 0 表示长期有效；多端同时签发多个令牌互不冲突
  const payload = { uid, iat: Date.now(), exp: TOKEN_TTL_MS > 0 ? Date.now() + TOKEN_TTL_MS : 0 };
  const data = base64url(JSON.stringify(header)) + '.' + base64url(JSON.stringify(payload));
  const sig = base64url(crypto.createHmac('sha256', SECRET).update(data).digest());
  return data + '.' + sig;
}

/**
 * 校验令牌，成功返回 payload，失败返回 null
 */
function verify(token) {
  if (!token || typeof token !== 'string') return null;
  const parts = token.split('.');
  if (parts.length !== 3) return null;
  const [h, p, s] = parts;
  const expectedSig = base64url(crypto.createHmac('sha256', SECRET).update(h + '.' + p).digest());
  // 恒定时间比较签名，防伪造
  const a = Buffer.from(s);
  const b = Buffer.from(expectedSig);
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
  let payload;
  try {
    payload = JSON.parse(fromBase64url(p).toString('utf8'));
  } catch (e) {
    return null;
  }
  // 长期有效：只要签名正确就放行（历史令牌即使带 exp 也不再强制过期，
  // 保证老用户已保存的登录态不会因为上线这次改动而被踢下线）
  return payload;
}

module.exports = { sign, verify, TOKEN_TTL_MS };
