/* Майин фон мусиқаси (меҳмонхона лоббисидаги каби).
 * Мусиқа файл эмас — браузернинг ўзида (Web Audio) секин аккордлар ва фортепиано товушларидан ясалади, шунинг учун ҳеч қандай муаллифлик ҳуқуқи йўқ ва сайтни оғирлаштирмайди.
 * Браузерлар товушни ўзи бошлашга рухсат бермайди: мусиқа ташриф буюрувчи саҳифада биринчи марта бирор жойни босганда секин бошланади.
 * ♪ тугмаси билан ўчирилади; ўчирилса, кейинги ташрифларда ҳам ўчиқ қолади (bm_music=off).
 */
(function(){
  if (window.__bmMusic) return; window.__bmMusic = 1;
  var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  var off = false; try { off = localStorage.getItem('bm_music') === 'off'; } catch(e){}
  var lang = 'cyr'; try { lang = localStorage.getItem('bm_lang') || 'cyr'; } catch(e){}
  var T = { cyr:['Мусиқани ёқиш','Мусиқани ўчириш'], lat:['Musiqani yoqiş','Musiqani öçiriş'], ru:['Включить музыку','Выключить музыку'], en:['Turn music on','Turn music off'] }[lang] || ['Мусиқани ёқиш','Мусиқани ўчириш'];

  var css = document.createElement('style');
  css.textContent =
    '.bm-mus{position:fixed;left:16px;bottom:16px;z-index:43;width:44px;height:44px;border-radius:50%;border:1.5px solid #E6C47A;background:#0E2A5C;color:#E6C47A;font:700 20px/1 Georgia,serif;cursor:pointer;box-shadow:0 6px 16px rgba(10,31,69,.28);display:flex;align-items:center;justify-content:center;padding:0}' +
    '.bm-mus.off{background:#fff;color:#8A96A8;border-color:#D8DEE8}' +
    '.bm-mus.off::after{content:"";position:absolute;width:26px;height:2px;background:#8A96A8;transform:rotate(-45deg);border-radius:2px}' +
    '.bm-mus.on i{animation:bmMus 2.4s ease-in-out infinite}' +
    '@keyframes bmMus{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}' +
    'body:has(.bnav) .bm-mus{bottom:84px}' +
    '@media (max-width:640px){html.bm-tgb-on .bm-mus{bottom:62px}}' +
    '@media print{.bm-mus{display:none}}';
  document.head.appendChild(css);

  var btn, ctx, master, wet, timer, playing = false, nextChord = 0, nextNote = 0, ci = 0;
  // Аккордлар (MIDI): Cmaj9 – Am9 – Fmaj7 – G6/9, ҳар бири 8 сония
  var CH = [[48,55,59,62,64],[45,52,55,59,64],[41,48,52,57,60],[43,50,52,57,59]];
  function hz(m){ return 440 * Math.pow(2, (m - 69) / 12); }

  function build(){
    ctx = new AC();
    master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination);
    // Сунъий акс-садо (ревербератор)
    var len = ctx.sampleRate * 3, ir = ctx.createBuffer(2, len, ctx.sampleRate);
    for (var c = 0; c < 2; c++){ var d = ir.getChannelData(c); for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3); }
    var rev = ctx.createConvolver(); rev.buffer = ir;
    wet = ctx.createGain(); wet.gain.value = .45; rev.connect(wet); wet.connect(master);
    master._rev = rev;
  }
  function out(node, dry){ var g = ctx.createGain(); g.gain.value = dry; node.connect(g); g.connect(master); node.connect(master._rev); }

  function pad(notes, t, dur){
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 850; lp.Q.value = .3;
    var g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.032, t + 2.2); g.gain.setValueAtTime(.032, t + dur - 1); g.gain.linearRampToValueAtTime(0, t + dur + 2.5);
    lp.connect(g); out(g, .6);
    notes.forEach(function(m){ [-5, 5].forEach(function(det){ var o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.value = hz(m); o.detune.value = det; o.connect(lp); o.start(t); o.stop(t + dur + 3); }); });
    var b = ctx.createOscillator(), bg = ctx.createGain(); b.type = 'sine'; b.frequency.value = hz(notes[0] - 12);
    bg.gain.setValueAtTime(0, t); bg.gain.linearRampToValueAtTime(.05, t + 1.5); bg.gain.linearRampToValueAtTime(0, t + dur + 1.5);
    b.connect(bg); out(bg, .8); b.start(t); b.stop(t + dur + 2);
  }
  function key(m, t, v){
    var g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0008, t + 3.2);
    out(g, .55);
    [[1, 1], [2, .28], [3, .08]].forEach(function(h){ var o = ctx.createOscillator(), og = ctx.createGain(); o.type = 'sine'; o.frequency.value = hz(m) * h[0]; og.gain.value = h[1]; o.connect(og); og.connect(g); o.start(t); o.stop(t + 3.3); });
  }
  function tick(){
    var now = ctx.currentTime;
    while (nextChord < now + .5){ pad(CH[ci], nextChord, 8); var cur = CH[ci]; ci = (ci + 1) % CH.length;
      nextNote = Math.max(nextNote, nextChord + .4);
      while (nextNote < nextChord + 8){ if (Math.random() < .62){ var m = cur[1 + Math.floor(Math.random() * (cur.length - 1))] + (Math.random() < .55 ? 12 : 24); key(m, nextNote, .045 + Math.random() * .03); }
        nextNote += [.75, 1, 1.25, 1.5, 2][Math.floor(Math.random() * 5)]; }
      nextChord += 8; }
  }
  function start(){
    if (playing) return;
    if (!ctx) build();
    if (ctx.state === 'suspended') ctx.resume();
    nextChord = Math.max(nextChord, ctx.currentTime + .1); nextNote = nextChord;
    master.gain.cancelScheduledValues(ctx.currentTime); master.gain.setValueAtTime(master.gain.value, ctx.currentTime); master.gain.linearRampToValueAtTime(.9, ctx.currentTime + 4);
    tick(); timer = setInterval(tick, 250); playing = true; ui();
  }
  function stop(){
    if (!playing) return; playing = false; clearInterval(timer);
    var t = ctx.currentTime; master.gain.cancelScheduledValues(t); master.gain.setValueAtTime(master.gain.value, t); master.gain.linearRampToValueAtTime(0, t + .8);
    setTimeout(function(){ if (!playing) ctx.suspend(); }, 900); ui();
  }
  function ui(){ if (!btn) return; btn.className = 'bm-mus ' + (playing ? 'on' : 'off'); btn.setAttribute('aria-label', playing ? T[1] : T[0]); btn.title = playing ? T[1] : T[0]; btn.setAttribute('aria-pressed', playing ? 'true' : 'false'); }

  function first(e){
    if (btn && btn.contains(e.target)) return;
    remove(); if (!off) start();
  }
  function remove(){ ['pointerdown', 'keydown'].forEach(function(n){ document.removeEventListener(n, first, true); }); }

  function init(){
    btn = document.createElement('button'); btn.type = 'button'; btn.innerHTML = '<i style="font-style:normal">♪</i>';
    btn.onclick = function(){ remove(); if (playing){ stop(); off = true; } else { off = false; start(); } try { localStorage.setItem('bm_music', off ? 'off' : 'on'); } catch(e){} };
    document.body.appendChild(btn); ui();
    if (!off){ ['pointerdown', 'keydown'].forEach(function(n){ document.addEventListener(n, first, true); }); }
    document.addEventListener('visibilitychange', function(){ if (!ctx) return; if (document.hidden){ if (playing) ctx.suspend(); } else if (playing) ctx.resume(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
