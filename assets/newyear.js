/* Янги йил безаги: қор, бурчакда арча «2027 га қадам» ва Қорбобо кийимидаги Банкчивой.
 * 2027 йил 5 январь кун охиригача (Тошкент вақти) ўзи ишлайди, кейин ўзи ўчади — кодни олиб ташлаш шарт эмас.
 * Ҳаракат камайтирилган қурилмаларда қор ёғмайди. Безакни × тугмаси билан ёпиш мумкин.
 */
(function(){
  var END = Date.UTC(2027, 0, 5, 19, 0, 0); // 6 январь 00:00, Тошкент (UTC+5)
  if (Date.now() >= END || window.__bmNY) return; window.__bmNY = 1;
  var lang = 'cyr'; try { lang = localStorage.getItem('bm_lang') || 'cyr'; } catch(e){}
  var T = { cyr:['Янги йил муборак!', '2027 га қадам', 'Безакни ёпиш', '2027 йилда ҳам пулингизни тўғри бошқаришга ёрдам бераман.', 'Банкчивой'],
            lat:['Yangi yil muborak!', '2027 ga qadam', 'Bezakni yopish', '2027-yilda ham pulingizni to‘g‘ri boshqarishga yordam beraman.', 'Bankchivoy'],
            ru:['С Новым годом!', 'Шаг в 2027', 'Скрыть украшение', 'И в 2027 году помогу правильно распоряжаться деньгами.', 'Банкчивой'],
            en:['Happy New Year!', 'Step into 2027', 'Hide decoration', 'In 2027 I will keep helping you manage your money wisely.', 'Bankchivoy'] }[lang] || [];
  if (!T.length) T = ['Янги йил муборак!', '2027 га қадам', 'Безакни ёпиш', '2027 йилда ҳам пулингизни тўғри бошқаришга ёрдам бераман.', 'Банкчивой'];
  var hidden = false; try { hidden = sessionStorage.getItem('bm_ny_off') === '1'; } catch(e){}
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var css = document.createElement('style');
  css.textContent =
    '.bm-snow{position:fixed;inset:0;pointer-events:none;z-index:40}' +
    '.bm-ny{position:fixed;left:14px;bottom:14px;z-index:41;display:flex;align-items:flex-end;gap:8px;font-family:Inter,system-ui,sans-serif;pointer-events:none}' +
    '.bm-ny>*{pointer-events:auto}' +
    '.bm-tree{position:fixed;right:14px;bottom:10px;z-index:41;display:flex;flex-direction:column;align-items:center;gap:2px;pointer-events:none;font-family:Inter,system-ui,sans-serif}' +
    '.bm-tree svg{width:104px;height:auto;filter:drop-shadow(0 6px 10px rgba(10,31,69,.25))}' +
    '.bm-tree span{background:#0E2A5C;color:#E6C47A;font-weight:800;font-size:13px;border-radius:999px;padding:4px 10px;white-space:nowrap;box-shadow:0 4px 12px rgba(10,31,69,.2)}' +
    '.bm-ny .bm-card{position:relative;background:#fff;border:1px solid #ECE6D8;border-radius:18px;padding:8px 10px 10px;box-shadow:0 10px 26px rgba(10,31,69,.18);display:flex;gap:10px;align-items:center;max-width:250px}' +
    '.bm-ny .bm-card img{width:68px;height:auto;border-radius:12px;display:block}' +
    '.bm-ny .bm-card b{display:block;color:#0E2A5C;font-size:14px;line-height:1.25}' +
    '.bm-ny .bm-card span{display:inline-block;margin-top:4px;background:#0E2A5C;color:#E6C47A;font-weight:800;font-size:13px;border-radius:999px;padding:3px 10px}' +
    '.bm-ny .x{position:absolute;top:-10px;right:-10px;width:28px;height:28px;border-radius:50%;border:1px solid #ECE6D8;background:#fff;color:#0E2A5C;font-size:16px;line-height:1;cursor:pointer;box-shadow:0 2px 6px rgba(0,0,0,.12)}' +
    '.bm-ny .x::after{content:"";position:absolute;inset:-8px}' +
    'body:has(.bnav) .bm-ny,body:has(.bnav) .bm-tree{bottom:84px}' +
    '@media (max-width:640px){.bm-tree{right:6px}.bm-tree svg{width:58px}.bm-tree span{font-size:11px;padding:3px 8px}.bm-ny .bm-card{max-width:200px;padding:6px 8px 8px}.bm-ny .bm-card img{width:48px}.bm-ny .bm-card b{font-size:12.5px}.bm-ny .bm-card span{font-size:12px}}' +
    '.mascot.ny .bubble{background:#FBF6EA;border:2.5px solid #D9B25C;color:#0E2A5C;border-radius:30px;box-shadow:0 16px 36px rgba(6,24,70,.32)}' +
    '.mascot.ny .bubble b{color:#0E2A5C}' +
    '.mascot.ny .bubble span{color:#1F2F48}' +
    '.mascot.ny .bubble i.bm-nm{display:inline-block;margin-top:8px;font-style:normal;font-weight:800;font-size:14px;background:#0E2A5C;color:#E6C47A;border-radius:999px;padding:4px 12px;white-space:nowrap}' +
    '.mascot.ny .bubble::before{content:"\\2744";position:absolute;top:14px;right:16px;font-size:22px;line-height:1;color:#4A90E2}' +
    '@media (min-width:861px){' +
      '.mascot.ny{justify-content:flex-start}' +
      '.mascot.ny img{height:min(400px,40vw);margin-left:-2%}' +
      '.mascot.ny .bubble{left:auto;right:-34px;top:3%;max-width:222px;padding:16px 20px 16px 18px}' +
      '.mascot.ny .bubble b{font-size:22px;line-height:1.12;margin:0 30px 8px 0}' +
      '.mascot.ny .bubble span{font-size:16px;line-height:1.45}' +
      '.mascot.ny .bubble::after{left:-13px;right:auto;bottom:34px;width:22px;height:22px;border:0;background:#FBF6EA;border-left:2.5px solid #D9B25C;border-bottom:2.5px solid #D9B25C;transform:rotate(45deg);border-radius:0 0 0 4px}' +
    '}' +
    '@media (max-width:1100px) and (min-width:861px){.mascot.ny img{height:min(340px,34vw)}.mascot.ny .bubble{max-width:168px;right:-26px}.mascot.ny .bubble b{font-size:19px}.mascot.ny .bubble span{display:block;font-size:14px}}' +
    '@media (max-width:860px){.mascot.ny .bubble{right:auto;top:auto}.mascot.ny .bubble::before{font-size:16px;top:10px;right:10px}.mascot.ny .bubble b{padding-right:22px}}' +
    '@media print{.bm-snow,.bm-ny,.bm-tree{display:none}}';
  document.head.appendChild(css);

  function tree(){
    return '<div class="bm-tree"><svg viewBox="0 0 100 130" aria-hidden="true">' +
      '<polygon points="50,6 54,16 65,16 56,22 60,33 50,26 40,33 44,22 35,16 46,16" fill="#E6C47A"/>' +
      '<polygon points="50,24 78,62 22,62" fill="#1F6B3A"/><polygon points="50,44 86,90 14,90" fill="#18592F"/><polygon points="50,66 94,118 6,118" fill="#124A26"/>' +
      '<rect x="43" y="118" width="14" height="10" rx="2" fill="#8A6420"/>' +
      '<circle cx="40" cy="56" r="3.2" fill="#E6C47A"/><circle cx="60" cy="74" r="3.2" fill="#C2410C"/><circle cx="34" cy="84" r="3.2" fill="#F6EFDF"/>' +
      '<circle cx="66" cy="100" r="3.2" fill="#E6C47A"/><circle cx="42" cy="106" r="3.2" fill="#C2410C"/><circle cx="56" cy="50" r="2.6" fill="#F6EFDF"/>' +
      '<text x="50" y="102" text-anchor="middle" font-family="Inter,sans-serif" font-weight="800" font-size="15" fill="#fff">2027</text></svg><span>' + T[1] + '</span></div>';
  }
  function hero(){
    var m = document.querySelector('.hero .mascot'), img = m && m.querySelector('img'); if (!img) return false;
    img.src = '/bv-qorbobo.webp'; img.width = 760; img.height = 748; img.alt = 'Банкчивой — Қорбобо кийимида'; img.removeAttribute('data-i-alt'); m.classList.add('ny');
    var b = m.querySelector('.bubble'); if (b){ var h = b.querySelector('b'), sp = b.querySelector('span'); if (h){ h.removeAttribute('data-i'); h.textContent = T[0]; } if (sp){ sp.removeAttribute('data-i'); sp.textContent = T[3]; } if (!b.querySelector('.bm-nm')){ var nm = document.createElement('i'); nm.className = 'bm-nm'; nm.textContent = '— ' + T[4]; b.appendChild(nm); } }
    return true;
  }
  function widget(onHero){
    if (hidden || document.querySelector('.bm-ny')) return;
    var w = document.createElement('div'); w.className = 'bm-ny';
    var tr = document.createElement('div'); tr.innerHTML = tree(); tr = tr.firstChild; document.body.appendChild(tr);
    if (onHero) return;
    w.innerHTML = '<div class="bm-card"><img src="/bv-qorbobo-yuz.webp" width="280" height="280" alt="Банкчивой — Қорбобо"><div><b>' + T[0] + '</b><span>bmaslahatchi.uz</span></div>' +
      '<button type="button" class="x" aria-label="' + T[2] + '">×</button></div>';
    w.querySelector('.x').onclick = function(){ w.remove(); tr.remove(); var c = document.querySelector('.bm-snow'); if (c) c.remove(); stop = true; try { sessionStorage.setItem('bm_ny_off', '1'); } catch(e){} };
    document.body.appendChild(w);
  }

  var stop = false;
  function snow(){
    if (reduce || hidden) return;
    var c = document.createElement('canvas'); c.className = 'bm-snow'; c.setAttribute('aria-hidden', 'true'); document.body.appendChild(c);
    var x = c.getContext('2d'), W, H, dpr = Math.min(window.devicePixelRatio || 1, 2), F = [];
    function size(){ W = innerWidth; H = innerHeight; c.width = W * dpr; c.height = H * dpr; c.style.width = W + 'px'; c.style.height = H + 'px'; x.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); addEventListener('resize', size);
    var n = W < 640 ? 32 : 70;
    for (var i = 0; i < n; i++) F.push({ x: Math.random() * W, y: Math.random() * H, r: 1 + Math.random() * 2.6, s: .4 + Math.random() * 1.1, d: Math.random() * 6.28 });
    var last = 0;
    function tick(t){
      if (stop) return;
      if (document.hidden){ requestAnimationFrame(tick); return; }
      var dt = Math.min(48, t - (last || t)) / 16; last = t;
      x.clearRect(0, 0, W, H); x.fillStyle = 'rgba(255,255,255,.92)'; x.strokeStyle = 'rgba(14,42,92,.10)'; x.lineWidth = .6;
      for (var i = 0; i < F.length; i++){ var f = F[i];
        f.y += f.s * dt; f.d += .01 * dt; f.x += Math.sin(f.d) * .35 * dt;
        if (f.y > H + 5){ f.y = -5; f.x = Math.random() * W; }
        x.beginPath(); x.arc(f.x, f.y, f.r, 0, 6.283); x.fill(); x.stroke(); }
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
  function start(){ var h = hero(); widget(h); snow(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
