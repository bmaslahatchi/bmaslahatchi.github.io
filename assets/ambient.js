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
  // 5 январгача — Янги йил куйлари (халқ мулки: Jingle Bells, We Wish You a Merry Christmas, Deck the Halls); кейин — майин лобби мусиқаси
  var NY = Date.now() < Date.UTC(2027, 0, 5, 19, 0, 0);
  var CH = [[48,55,59,62,64],[45,52,55,59,64],[41,48,52,57,60],[43,50,52,57,59]];
  var C_ = [48,52,55,60], F_ = [41,48,53,57], G_ = [43,50,55,59], D_ = [50,54,57,62], Am = [45,52,57,60], Em = [40,47,52,55];
  // Куйлар: [нота (MIDI) ёки 0 — пауза, давомийлиги (зарб)], ва ҳар тактдаги аккорд
  var TUNES = [
    { bpm: 92, bar: 4, ch: [C_,C_,C_,C_,F_,C_,G_,G_,C_,C_,C_,C_,F_,C_,G_,C_], m: [
      [76,1],[76,1],[76,2],[76,1],[76,1],[76,2],[76,1],[79,1],[72,1.5],[74,.5],[76,4],
      [77,1],[77,1],[77,1.5],[77,.5],[77,1],[76,1],[76,1],[76,.5],[76,.5],[76,1],[74,1],[74,1],[76,1],[74,2],[79,2],
      [76,1],[76,1],[76,2],[76,1],[76,1],[76,2],[76,1],[79,1],[72,1.5],[74,.5],[76,4],
      [77,1],[77,1],[77,1.5],[77,.5],[77,1],[76,1],[76,1],[76,.5],[76,.5],[79,1],[79,1],[77,1],[74,1],[72,4]] },
    { bpm: 100, bar: 3, pick: 1, ch: [G_,C_,D_,G_,Em,C_,D_,G_], m: [
      [74,1],[79,1],[79,.5],[81,.5],[79,.5],[78,.5],[76,1],[76,1],[76,1],[81,1],[81,.5],[83,.5],[81,.5],[79,.5],[78,1],[74,1],[74,1],
      [83,1],[83,.5],[84,.5],[83,.5],[81,.5],[79,1],[76,1],[74,.5],[74,.5],[76,1],[81,1],[78,1],[79,3]] },
    { bpm: 96, bar: 4, ch: [C_,C_,G_,C_,C_,C_,G_,C_], m: [
      [79,1.5],[77,.5],[76,1],[74,1],[72,1],[74,1],[76,1],[72,1],[74,.5],[76,.5],[77,.5],[74,.5],[76,1.5],[74,.5],[72,1],[71,1],[72,2],
      [79,1.5],[77,.5],[76,1],[74,1],[72,1],[74,1],[76,1],[72,1],[74,.5],[76,.5],[77,.5],[74,.5],[76,1.5],[74,.5],[72,1],[71,1],[72,2]] }
  ], ti = 0;
  function hz(m){ return 440 * Math.pow(2, (m - 69) / 12); }

  function build(){
    ctx = new AC();
    master = ctx.createGain(); master.gain.value = 0;
    // Юқори частоталарни кесамиз — қулоқни чарчатмаслик учун
    var soft = ctx.createBiquadFilter(); soft.type = 'lowpass'; soft.frequency.value = 2600; soft.Q.value = .2;
    master.connect(soft); soft.connect(ctx.destination);
    var len = ctx.sampleRate * 2.6, ir = ctx.createBuffer(2, len, ctx.sampleRate);
    for (var c = 0; c < 2; c++){ var d = ir.getChannelData(c); for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.5); }
    var rev = ctx.createConvolver(); rev.buffer = ir;
    wet = ctx.createGain(); wet.gain.value = .28; rev.connect(wet); wet.connect(master);
    master._rev = rev;
  }
  function out(node, dry){ var g = ctx.createGain(); g.gain.value = dry; node.connect(g); g.connect(master); node.connect(master._rev); }

  function pad(notes, t, dur, lvl){
    lvl = lvl || .018;
    var lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 700; lp.Q.value = .2;
    var g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(lvl, t + Math.min(2, dur / 3)); g.gain.setValueAtTime(lvl, t + dur * .8); g.gain.linearRampToValueAtTime(0, t + dur + 1.5);
    lp.connect(g); out(g, .6);
    notes.forEach(function(m){ [-4, 4].forEach(function(det){ var o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.value = hz(m); o.detune.value = det; o.connect(lp); o.start(t); o.stop(t + dur + 2); }); });
    var b = ctx.createOscillator(), bg = ctx.createGain(); b.type = 'sine'; b.frequency.value = hz(notes[0] - 12);
    bg.gain.setValueAtTime(0, t); bg.gain.linearRampToValueAtTime(.035, t + .4); bg.gain.linearRampToValueAtTime(0, t + dur + .8);
    b.connect(bg); out(bg, .8); b.start(t); b.stop(t + dur + 1);
  }
  // Мусиқа қутиси / юмшоқ фортепиано товуши
  function key(m, t, v, dec){
    dec = dec || 2.4;
    var g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .02); g.gain.exponentialRampToValueAtTime(.0005, t + dec);
    out(g, .6);
    [[1, 1], [2, .12]].forEach(function(h){ var o = ctx.createOscillator(), og = ctx.createGain(); o.type = 'sine'; o.frequency.value = hz(m) * h[0]; og.gain.value = h[1]; o.connect(og); og.connect(g); o.start(t); o.stop(t + dec + .1); });
  }
  function tune(t0){
    var T = TUNES[ti], b = 60 / T.bpm, t = t0, beat = 0;
    T.m.forEach(function(n){ if (n[0]) key(n[0], t, .05, Math.max(1.2, n[1] * b * 1.6)); t += n[1] * b; });
    var off = T.pick ? T.pick * b : 0;
    T.ch.forEach(function(c, i){ pad(c, t0 + off + i * T.bar * b, T.bar * b, .014); });
    ti = (ti + 1) % TUNES.length;
    return t + 4 * b; // куйлар орасида қисқа танаффус
  }
  function tick(){
    var now = ctx.currentTime;
    if (NY){ while (nextChord < now + 1) nextChord = tune(nextChord); return; }
    while (nextChord < now + .5){ pad(CH[ci], nextChord, 8); var cur = CH[ci]; ci = (ci + 1) % CH.length;
      nextNote = Math.max(nextNote, nextChord + .4);
      while (nextNote < nextChord + 8){ if (Math.random() < .55){ var m = cur[1 + Math.floor(Math.random() * (cur.length - 1))] + 12; key(m, nextNote, .035 + Math.random() * .02, 3); }
        nextNote += [1, 1.25, 1.5, 2][Math.floor(Math.random() * 4)]; }
      nextChord += 8; }
  }
  function start(){
    if (playing) return;
    if (!ctx) build();
    if (ctx.state === 'suspended') ctx.resume();
    nextChord = Math.max(nextChord, ctx.currentTime + .1); nextNote = nextChord;
    master.gain.cancelScheduledValues(ctx.currentTime); master.gain.setValueAtTime(master.gain.value, ctx.currentTime); master.gain.linearRampToValueAtTime(1.7, ctx.currentTime + 3);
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
