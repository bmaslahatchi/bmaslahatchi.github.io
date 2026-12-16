/* Telegram каналга обуна блоклари ва «кейинги қадам» ҳаволалари.
 * nav.js бу файлни ҳамма саҳифаларга ўзи улайди. Енгил: расм битта (12 КБ, кечиктириб юкланади), бошқа кутубхона йўқ.
 *
 * ТАКЛИФ ҲАВОЛАЛАРИ — фақат шу ерни ўзгартиринг.
 * Telegram'да канал учун алоҳида таклиф ҳаволаси (invite link) очиб, керакли қаторга қўйинг.
 * Сайтдаги шу жойдаги барча канал ҳаволалари ўзи алмашади. Telegram ҳар бир ҳавола орқали неча киши қўшилганини кўрсатади.
 */
(function(){
  if (window.__bmTg) return; window.__bmTg = 1;
  var CH = 'https://t.me/bankchimaslahati';
  var MENU = 'https://t.me/+GcWhvqQWctlhNDMy';   // «Меню» таклиф ҳаволаси
  var LINK = {
    menu:     MENU,                              // сайт менюси, сарлавҳадаги тугма, бош саҳифа
    article:  'https://t.me/+bRe_yhNccitkN2Iy',  // «Мақола»: мақола ичидаги блок, мақола охиридаги тугма
    currency: 'https://t.me/+DP9TNxXiDD0wMTg6',  // «Валюта»: /valyuta/
    quest:    'https://t.me/+A2PjtYG5JZRkYjZi',  // «Квест»: /kvest/
    rates:    MENU,                              // ставкалар ва рейтинг (алоҳида ҳавола очилса, шу ерга қўйинг)
    page:     MENU                               // бошқа саҳифалар
  };
  // Телефондаги пастки тугма саҳифага мос ҳаволани олади (валютада — валюта, мақолада — мақола ва ҳ.к.).
  var DAY = 864e5, OFF_DAYS = 7;

  var P = location.pathname;
  var isHome = P === '/' || P === '/index.html' || /^\/3d\//.test(P);
  var isArt = /^\/(maqola|m)\//.test(P);
  var kind = isArt ? 'article' : /^\/valyuta\//.test(P) ? 'currency' : /^\/(stavkalar|reyting)\//.test(P) ? 'rates' : /^\/kvest\//.test(P) ? 'quest' : isHome ? 'menu' : 'page';
  var noBlocks = isHome || /^\/(kvest|kunlik|hisoblagich)\//.test(P) || /^\/(privacy|404|google)/.test(P);

  var T = {
    cyr:{ curT:'Валюта курсини Telegram\'да кузатинг', curD:'Курслар, ставкалар ва Банкчивой маслаҳатлари — «Банкчи маслаҳати» каналида.',
          ratT:'Энг яхши ставкаларни Telegram\'да кузатинг', ratD:'Ставкалар ўзгариши ва банклар рейтинги — «Банкчи маслаҳати» каналида.',
          pgT:'Банкчивой маслаҳатлари Telegram\'да', pgD:'Пул, банк ва бизнес ҳақида содда ва амалий маслаҳатлар — «Банкчи маслаҳати» каналида.',
          btn:'Каналга ўтиш →', artT:'Банкчивойдан', artD:'Шу каби қисқа ва фойдали маслаҳатларни Telegram каналимда бериб бораман.', artB:'📲 Каналга обуна бўлиш',
          nextT:'Кейинги қадам', nextCr:'🧮 Кредит: ойлик тўловингизни ҳисобланг →', nextDp:'💰 Омонат: даромадингизни ҳисобланг →',
          relT:'Шу мавзуда яна ўқинг', nextF:'Кейинги факт ↓',
          barC:'Курслар ва маслаҳатлар — Telegram\'да', barR:'Ставкалар ва рейтинг — Telegram\'да', barP:'Банкчивой маслаҳатлари — Telegram\'да', close:'Ёпиш' },
    ru:{ curT:'Следите за курсом валют в Telegram', curD:'Курсы, ставки и советы Банкчивоя — в канале «Банкчи маслаҳати».',
          ratT:'Следите за лучшими ставками в Telegram', ratD:'Изменения ставок и рейтинг банков — в канале «Банкчи маслаҳати».',
          pgT:'Советы Банкчивоя в Telegram', pgD:'Простые и практичные советы о деньгах, банках и бизнесе — в канале «Банкчи маслаҳати».',
          btn:'Перейти в канал →', artT:'От Банкчивоя', artD:'Такие же короткие и полезные советы я публикую в своём Telegram-канале.', artB:'📲 Подписаться на канал',
          nextT:'Следующий шаг', nextCr:'🧮 Кредит: рассчитайте ежемесячный платёж →', nextDp:'💰 Вклад: рассчитайте свой доход →',
          relT:'Читайте также', nextF:'Следующий факт ↓',
          barC:'Курсы и советы — в Telegram', barR:'Ставки и рейтинг — в Telegram', barP:'Советы Банкчивоя — в Telegram', close:'Закрыть' },
    en:{ curT:'Follow exchange rates on Telegram', curD:'Rates, top deposits and Bankchivoy\'s tips — in the Bankchi Maslahati channel.',
          ratT:'Follow the best rates on Telegram', ratD:'Rate changes and the bank ranking — in the Bankchi Maslahati channel.',
          pgT:'Bankchivoy\'s tips on Telegram', pgD:'Simple, practical tips on money, banking and business — in the Bankchi Maslahati channel.',
          btn:'Open the channel →', artT:'From Bankchivoy', artD:'I share short, practical tips like this in my Telegram channel.', artB:'📲 Subscribe to the channel',
          nextT:'Next step', nextCr:'🧮 Loan: work out your monthly payment →', nextDp:'💰 Deposit: work out your income →',
          relT:'Read more on this topic', nextF:'Next fact ↓',
          barC:'Rates and tips on Telegram', barR:'Rates and ranking on Telegram', barP:'Bankchivoy\'s tips on Telegram', close:'Close' }
  };
  // Кирилл → янги лотин (сайтдаги news.js билан бир хил қоида)
  var MAP = {'а':'a','б':'b','в':'v','г':'g','ғ':'ğ','д':'d','е':'e','ё':'yo','ж':'j','з':'z','и':'i','й':'y','к':'k','қ':'q','л':'l','м':'m','н':'n','о':'o','ў':'ö','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ҳ':'h','ц':'ts','ч':'ç','ш':'ş','щ':'ş','ъ':'ʼ','ы':'i','ь':'','э':'e','ю':'yu','я':'ya'}, VOW = 'аеёиоуўэюя';
  function toLat(s){ var o = ''; for (var i = 0; i < s.length; i++){ var ch = s[i], lo = ch.toLowerCase(), m = MAP[lo];
      if (m === undefined){ o += ch; continue; }
      if (lo === 'е'){ var pv = (s[i-1] || ' ').toLowerCase(); if (!/[а-яёўқғҳ]/.test(pv) || VOW.indexOf(pv) >= 0 || pv === 'ъ' || pv === 'ь') m = 'ye'; }
      if (ch !== lo){ var nx = s[i+1] || ''; m = (nx && nx !== nx.toLowerCase()) ? m.toUpperCase() : m.charAt(0).toUpperCase() + m.slice(1); }
      o += m; } return o; }
  function lang(){ var l = null; try { l = localStorage.getItem('bm_lang'); } catch(e){}
    if (!l){ var n = (navigator.language || '').toLowerCase(); l = n.indexOf('ru') === 0 ? 'ru' : n.indexOf('en') === 0 ? 'en' : 'cyr'; } return l; }
  function t(k){ var l = lang(), v = (T[l === 'lat' ? 'cyr' : l] || T.cyr)[k]; return l === 'lat' ? toLat(v) : v; }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function off(key){ try { var v = +localStorage.getItem(key); return v && Date.now() - v < OFF_DAYS * DAY; } catch(e){ return false; } }
  function a(place, cls, text){ return '<a class="' + cls + '" href="' + esc(LINK[place] || CH) + '" target="_blank" rel="noopener" data-tg="' + place + '">' + esc(text) + '</a>'; }

  var css = document.createElement('style');
  css.textContent =
    '.bm-tgc{display:flex;align-items:center;gap:14px 20px;flex-wrap:wrap;justify-content:space-between;background:#FBF6EA;border:1.5px solid #E6C47A;color:#0E2A5C;border-radius:20px;padding:18px 22px;margin:26px 0;font-family:Inter,system-ui,sans-serif}' +
    '.bm-tgc .t{flex:1 1 300px;min-width:0}.bm-tgc b{display:block;font-size:19px;line-height:1.3;color:#0E2A5C}.bm-tgc b::before{content:"📲 "}' +
    '.bm-tgc span{display:block;margin-top:4px;font-size:15px;line-height:1.45;color:#3A4A63}' +
    '.bm-tgc a.b{flex:0 0 auto;display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:13px;background:#0E2A5C;color:#E6C47A;font-weight:800;text-decoration:none;white-space:nowrap}' +
    '.bm-tgc a.b:hover{background:#1C3F7A}' +
    '.bm-next{background:#FBF6EA;border:1px solid #ECE6D8;border-radius:18px;padding:16px 20px;margin:26px 0;display:flex;flex-direction:column;gap:6px;font-family:Inter,system-ui,sans-serif}' +
    '.bm-next>b{font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:#8A6420}' +
    '.bm-next a{font-weight:700;font-size:17px;color:#0E2A5C;text-decoration:none;padding:6px 0}.bm-next a:hover{text-decoration:underline}' +
    '.bm-tga{display:flex;gap:14px;align-items:center;background:#FBF6EA;border:1.5px solid #E6C47A;border-radius:18px;padding:12px 16px;margin:20px 0;line-height:1.45}' +
    '.bm-tga img{width:72px;height:auto;flex:0 0 72px}' +
    '.bm-tga .q{font-size:16px;color:#1F2F48}.bm-tga .q b{display:block;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:#8A6420;margin-bottom:2px}' +
    '.art .txt .bm-tga a.b,.bm-tga a.b{display:inline-flex;align-items:center;margin-top:8px;min-height:40px;padding:0 16px;border-radius:12px;background:#0E2A5C;color:#E6C47A;font-weight:800;font-size:15px;text-decoration:none}' +
    '.bm-rel{max-width:760px;margin:26px auto 0;font-family:Inter,system-ui,sans-serif}.bm-rel h2{font-size:20px;margin:0 0 10px;color:#0E2A5C}' +
    '.bm-rel a{display:block;background:#fff;border:1px solid #ECE6D8;border-radius:14px;padding:13px 16px;margin:0 0 8px;color:#0E2A5C;font-weight:700;text-decoration:none;line-height:1.35}.bm-rel a:hover{border-color:#E6C47A}' +
    '.bm-nextf{display:inline-block;margin:10px 0 0 10px;font-weight:700;color:#8A6420;text-decoration:none;font-size:15px}' +
    '.bm-tgb{display:none}' +
    '@media (max-width:640px){' +
      '.bm-tgc{padding:16px}.bm-tgc b{font-size:17px}.bm-tgc a.b{width:100%;justify-content:center}' +
      '.bm-tga{align-items:flex-start}.bm-tga img{width:56px;flex-basis:56px}' +
      '.bm-tgb{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:43;align-items:center;background:#0E2A5C;border-top:2px solid #E6C47A;padding:0 4px 0 0;padding-bottom:env(safe-area-inset-bottom);box-shadow:0 -6px 18px rgba(10,31,69,.18)}' +
      '.bm-tgb a{flex:1;min-width:0;display:flex;align-items:center;gap:6px;min-height:44px;padding:0 12px;color:#fff;text-decoration:none;font:700 14px/1.2 Inter,system-ui,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
      '.bm-tgb a i{font-style:normal;color:#E6C47A}' +
      '.bm-tgb button{flex:0 0 40px;height:40px;border:0;background:transparent;color:#AFC0DA;font-size:22px;line-height:1;cursor:pointer}' +
      'html.bm-tgb-on body{padding-bottom:calc(50px + env(safe-area-inset-bottom))}' +
      'html.bm-tgb-on .bm-ny{bottom:60px!important}html.bm-tgb-on .bm-tree{bottom:56px!important}' +
    '}' +
    '@media print{.bm-tgc,.bm-tga,.bm-tgb,.bm-next,.bm-nextf{display:none}}';
  document.head.appendChild(css);

  // 1. Сайтдаги канал ҳаволаларини жойига мос таклиф ҳаволасига алмаштириш
  var CH_RE = /^https?:\/\/t\.me\/bankchimaslahati\/?$/i;
  function rewire(){
    var as = document.querySelectorAll('a[href*="t.me/bankchimaslahati"]');
    for (var i = 0; i < as.length; i++){ var el = as[i]; if (el.hasAttribute('data-tg') || !CH_RE.test(el.getAttribute('href') || '')) continue;
      var place = kind === 'quest' ? 'quest' : el.closest('header,nav,.top,.bnav') ? 'menu' : kind;
      el.setAttribute('data-tg', place); el.href = LINK[place] || CH; }
  }

  // 2. Саҳифа охиридаги мос ваъдали блок ва «кейинги қадам»
  function cta(){
    var k = kind === 'currency' ? 'cur' : kind === 'rates' ? 'rat' : 'pg';
    var el = document.createElement('aside'); el.className = 'bm-tgc bm-tgx';
    el.innerHTML = '<div class="t"><b>' + esc(t(k + 'T')) + '</b><span>' + esc(t(k + 'D')) + '</span></div>' + a(kind, 'b', t('btn'));
    return el;
  }
  function next(){
    var el = document.createElement('nav'); el.className = 'bm-next bm-tgx'; el.setAttribute('aria-label', t('nextT'));
    el.innerHTML = '<b>' + esc(t('nextT')) + '</b><a href="/hisoblagich/">' + esc(t('nextCr')) + '</a><a href="/omonat-hisoblagich/">' + esc(t('nextDp')) + '</a>';
    return el;
  }
  function blocks(){
    var old = document.querySelectorAll('.bm-tgx'); for (var i = 0; i < old.length; i++) old[i].remove();
    if (noBlocks || isArt) return;
    var main = document.querySelector('main'); if (!main) return;
    if (kind === 'currency'){ var cal = main.querySelector('.cal'); if (cal) cal.parentNode.insertBefore(cta(), cal.nextSibling); else main.appendChild(cta()); return; }
    if (kind === 'rates'){ var list = main.querySelector('#list'); var n = next();
      if (list) list.parentNode.insertBefore(n, list.nextSibling); else main.appendChild(n);
      main.appendChild(cta()); return; }
    main.appendChild(cta());
  }

  // 3. Мақола ичида Банкчивой блоки (матн ўртасида ёки охирида)
  function artBlock(){
    if (!isArt) return;
    var txt = document.querySelector('.art .txt'); if (!txt || txt.querySelector('.bm-tga')) return;
    var kids = [], c = txt.children; for (var i = 0; i < c.length; i++) if (!c[i].classList.contains('src')) kids.push(c[i]);
    var el = document.createElement('aside'); el.className = 'bm-tga';
    el.innerHTML = '<img src="/bv-telefon-s.webp" width="160" height="190" alt="" loading="lazy" decoding="async"><div class="q"><b>' + esc(t('artT')) + '</b>' + esc(t('artD')) + '<br>' + a('article', 'b', t('artB')) + '</div>';
    // Матн ўртасидан кейинги биринчи сарлавҳа олдига (бўлим тугаган жойга) қўйилади; топилмаса — матн охирига.
    var at = null;
    if (kids.length >= 6) for (var j = Math.floor(kids.length / 2); j < kids.length; j++) if (head(kids[j]) && !head(kids[j - 1])){ at = kids[j]; break; }
    txt.insertBefore(el, at || txt.querySelector('.src') || null);
  }

  function head(e){ if (!e) return false; if (/^H[1-6]$/.test(e.tagName)) return true;
    var b = e.tagName === 'P' && e.querySelector('b,strong'), tx = (e.textContent || '').trim();
    return !!b && tx.length < 140 && (b.textContent || '').trim().length >= tx.length - 3; }

  // 4. /m/<id>/ саҳифаларида мақола охирида шу мавзудаги 3 та мақола
  var relDone = false;
  function related(){
    var m = /^\/m\/(\d+)\//.exec(P); if (!m || relDone) return;
    var art = document.querySelector('article.art'); if (!art) return; relDone = true;
    function go(){
      fetch('https://bankchi.pythonanywhere.com/api/news/' + m[1]).then(function(r){ if (!r.ok) throw r.status; return r.json(); }).then(function(j){
        var rel = (j.related || []).filter(function(x){ return x && x.id != null && String(x.id) !== m[1]; }).slice(0, 3); if (!rel.length) return;
        var s = document.createElement('section'); s.className = 'bm-rel';
        s.innerHTML = '<h2>' + esc(t('relT')) + '</h2>' + rel.map(function(x){ return '<a href="/m/' + encodeURIComponent(x.id) + '/">' + esc(x.title) + '</a>'; }).join('');
        art.parentNode.insertBefore(s, art.nextSibling);
      }).catch(function(){});
    }
    if ('IntersectionObserver' in window){ var io = new IntersectionObserver(function(e){ if (e[0].isIntersecting){ io.disconnect(); go(); } }, { rootMargin:'800px' });
      io.observe(art.querySelector('.share') || art); } else go();
  }

  // 5. Фактлар саҳифасида «Кейинги факт»
  function facts(){
    if (!/^\/faktlar\//.test(P)) return;
    var arts = document.querySelectorAll('#fk > article');
    for (var i = 0; i < arts.length - 1; i++){ if (arts[i].querySelector('.bm-nextf')) continue;
      var nx = arts[i + 1], b = document.createElement('a'); b.className = 'bm-nextf'; b.href = '#' + nx.id; b.textContent = t('nextF');
      b.onclick = (function(target){ return function(ev){ ev.preventDefault(); target.scrollIntoView({ behavior:'smooth', block:'start' }); }; })(nx);
      arts[i].appendChild(b); }
  }

  // 6. Телефонда пастдаги ингичка «📲 Telegram» тугмаси (ёпилса 7 кун чиқмайди)
  function bar(){
    var old = document.querySelector('.bm-tgb');
    if (noBlocks || document.querySelector('.bnav') || off('bm_tgbar_off')){ if (old) old.remove(); document.documentElement.classList.remove('bm-tgb-on'); return; }
    var k = kind === 'currency' ? 'barC' : kind === 'rates' ? 'barR' : 'barP';
    var el = old || document.createElement('div'); el.className = 'bm-tgb';
    el.innerHTML = '<a href="' + esc(LINK[kind] || CH) + '" target="_blank" rel="noopener" data-tg="' + kind + '"><i>📲</i> ' + esc(t(k)) + '</a><button type="button" aria-label="' + esc(t('close')) + '">×</button>';
    el.querySelector('button').onclick = function(){ el.remove(); document.documentElement.classList.remove('bm-tgb-on'); try { localStorage.setItem('bm_tgbar_off', String(Date.now())); } catch(e){} };
    if (!old) document.body.appendChild(el);
    document.documentElement.classList.add('bm-tgb-on');
  }

  function dyn(){ rewire(); artBlock(); related(); facts(); }
  function start(){
    blocks(); bar(); dyn();
    var q = 0; new MutationObserver(function(){ if (q) return; q = setTimeout(function(){ q = 0; dyn(); }, 120); }).observe(document.body, { childList:true, subtree:true });
    document.addEventListener('click', function(ev){ if (ev.target.closest && ev.target.closest('[data-lang]')) setTimeout(function(){
      blocks(); bar(); var ab = document.querySelectorAll('.bm-tga'); for (var i = 0; i < ab.length; i++) ab[i].remove();
      var nf = document.querySelectorAll('.bm-nextf'); for (var j = 0; j < nf.length; j++) nf[j].remove(); dyn(); }, 0); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
