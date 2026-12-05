/* =============================================================
   home.js —— 首页交互（全屏背景轮播 + 视频背景切换 + 教学视频弹窗）
   依赖：common.js（提供 App.openModal / App.closeModal）
   ============================================================= */
(function () {
  'use strict';

  /* --------------------------- 全屏背景轮播（三款瓷纹样） --------------------------- */
  var layers = document.querySelectorAll('.hero__slide-bg');
  var total = layers.length;
  var idx = 0;
  var timer = null;

  var heroDots = document.getElementById('heroDots');
  if (heroDots && total > 0) {
    for (var i = 0; i < total; i++) {
      (function (n) {
        var b = document.createElement('button');
        b.setAttribute('aria-label', '第' + (n + 1) + '张背景');
        if (n === 0) b.classList.add('active');
        b.addEventListener('click', function () { go(n); restart(); });
        heroDots.appendChild(b);
      })(i);
    }
  }

  function go(n) {
    idx = (n + total) % total;
    for (var k = 0; k < total; k++) layers[k].classList.toggle('active', k === idx);
    if (heroDots) {
      [].forEach.call(heroDots.children, function (d, i) { d.classList.toggle('active', i === idx); });
    }
  }
  function next() { go(idx + 1); }
  function prev() { go(idx - 1); }
  function restart() { if (timer) clearInterval(timer); timer = setInterval(next, 5000); }

  var heroNext = document.getElementById('heroNext');
  var heroPrev = document.getElementById('heroPrev');
  if (heroNext) heroNext.addEventListener('click', function () { next(); restart(); });
  if (heroPrev) heroPrev.addEventListener('click', function () { prev(); restart(); });

  var hero = document.querySelector('.hero');
  if (hero) {
    hero.addEventListener('mouseenter', function () { if (timer) clearInterval(timer); });
    hero.addEventListener('mouseleave', restart);
  }
  if (total > 0) restart();

  /* --------------------------- 背景切换：纹样图 / 主题视频 --------------------------- */
  var video = document.getElementById('bgVideo');
  var btnImage = document.getElementById('bgImage');
  var btnVideoBg = document.getElementById('bgVideoBtn');

  // 视频可播放时标记就绪（仅当文件存在）
  if (video) {
    video.addEventListener('canplay', function () { video.classList.add('is-ready'); });
    video.addEventListener('error', function () {
      // 视频文件缺失：回退到纹样图并提示
      document.body.classList.remove('bg-video');
      if (btnImage) btnImage.classList.add('active');
      if (btnVideoBg) btnVideoBg.classList.remove('active');
    });
  }

  function switchToVideo() {
    // 先尝试加载并播放；若浏览器无法获取资源会触发 error 事件回退
    if (video) {
      try { video.load(); var p = video.play(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
    }
    document.body.classList.add('bg-video');
    if (btnVideoBg) btnVideoBg.classList.add('active');
    if (btnImage) btnImage.classList.remove('active');
    // 若 1.2s 后仍无视频就绪（文件缺失），给出提示并切回纹样图
    setTimeout(function () {
      if (video && !video.classList.contains('is-ready')) {
        if (window.App && window.App.toast) window.App.toast('未找到主题视频，请将中和瓷视频放到 assets/video/zhonghe.mp4', 'err');
        switchToImage();
      }
    }, 1200);
  }
  function switchToImage() {
    document.body.classList.remove('bg-video');
    if (btnImage) btnImage.classList.add('active');
    if (btnVideoBg) btnVideoBg.classList.remove('active');
  }
  if (btnVideoBg) btnVideoBg.addEventListener('click', switchToVideo);
  if (btnImage) btnImage.addEventListener('click', switchToImage);

  /* --------------------------- 教学视频弹窗 --------------------------- */
  var btnVideo = document.getElementById('btnVideo');
  if (btnVideo) {
    btnVideo.addEventListener('click', function () {
      // 优先尝试内嵌真实视频，否则给出建设提示
      var realVideo = '<video src="assets/video/teaching.mp4" controls playsinline preload="metadata" style="width:100%;height:auto;max-height:70vh;display:block;background:#000;border-radius:12px" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'block\'"></video>' +
        '<div style="display:none;text-align:center"><div class="play">▶</div><p style="margin-top:12px;color:var(--text-dim)">教学视频模块建设中，敬请期待</p></div>';
      if (window.App && window.App.openModal) {
        window.App.openModal('教学视频', '<div class="video-frame is-video">' + realVideo + '</div>', 900);
      }
    });
  }
})();
