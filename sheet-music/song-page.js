// 每首歌自己的網頁用的播放器：把瀏覽器內建的播放條換成跟網站同一個樣子的。
// 這支程式沒跑成功時，內建的播放條會留著，一樣可以聽。
(function () {
  var boxes = Array.prototype.slice.call(document.querySelectorAll('.player'));
  function fmt(s) {
    s = Math.max(0, Math.floor(s || 0));
    return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2);
  }
  boxes.forEach(function (box, i) {
    var audio = box.querySelector('audio');
    if (!audio) return;
    var total = Number(box.dataset.seconds) || 0;
    var name = (audio.getAttribute('aria-label') || '音檔').replace(/（[^（]*$/, ''); // 「海の声 簡單版 完整音檔」
    var dragging = false;

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'player-btn';
    btn.innerHTML =
      '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.2v13.6a1 1 0 0 0 1.5.9l11-6.8a1 1 0 0 0 0-1.8l-11-6.8A1 1 0 0 0 8 5.2z"/></svg>' +
      '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg>';

    var seek = document.createElement('input');
    seek.type = 'range';
    seek.className = 'player-seek';
    seek.id = 'player-seek-' + i;
    seek.min = 0;
    seek.max = total || 100;
    seek.step = 1;
    seek.value = 0;
    seek.setAttribute('aria-label', name + ' 播放進度');

    var time = document.createElement('span');
    time.className = 'player-time';
    function show(now) {
      time.textContent = fmt(now) + ' / ' + fmt(total);
      seek.setAttribute('aria-valuetext', fmt(now) + '，全長 ' + fmt(total));
    }
    function stopped() {
      box.classList.remove('is-playing');
      btn.setAttribute('aria-label', '播放 ' + name);
    }
    show(0);
    stopped();

    btn.addEventListener('click', function () {
      if (audio.paused) {
        boxes.forEach(function (other) {
          var a = other.querySelector('audio');
          if (a && a !== audio) a.pause();
        });
        var p = audio.play();
        if (p && p.catch) p.catch(stopped);
      } else {
        audio.pause();
      }
    });
    audio.addEventListener('play', function () { box.classList.add('is-playing'); btn.setAttribute('aria-label', '暫停 ' + name); });
    audio.addEventListener('pause', stopped);
    audio.addEventListener('error', stopped);
    audio.addEventListener('ended', function () { stopped(); seek.value = 0; show(0); });
    audio.addEventListener('loadedmetadata', function () {
      if (isFinite(audio.duration) && audio.duration > 0) { total = audio.duration; seek.max = Math.floor(total); show(audio.currentTime); }
    });
    audio.addEventListener('timeupdate', function () {
      if (dragging) return; // 手指正在拖的時候不要把滑桿拉回去
      seek.value = Math.floor(audio.currentTime);
      show(audio.currentTime);
    });
    seek.addEventListener('pointerdown', function () { dragging = true; });
    seek.addEventListener('input', function () { show(Number(seek.value)); });
    function jump() {
      dragging = false;
      try { audio.currentTime = Number(seek.value); } catch (e) {}
    }
    seek.addEventListener('change', jump);
    seek.addEventListener('pointerup', jump);
    seek.addEventListener('pointercancel', function () { dragging = false; });

    box.appendChild(btn);
    box.appendChild(seek);
    box.appendChild(time);
    audio.controls = false;
    box.classList.add('player-on');
  });
})();
