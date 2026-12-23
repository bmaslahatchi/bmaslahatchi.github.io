/* Барча саҳифаларда бир хил бўлимлар менюси (сарлавҳа остида). Жорий бўлим белгиланади.
 * Бош саҳифада менюнинг ўзи HTML'да бор (Google учун) — бу скрипт у ерда ҳеч нарса қилмайди.
 */
/* Майин фон мусиқаси (assets/ambient.js) — ҳамма саҳифаларга шу ердан уланади. */
(function(){ if (window.__bmMusL) return; window.__bmMusL = 1; var s = document.createElement('script'); s.src = '/assets/ambient.js?v=1'; s.async = true; (document.head || document.documentElement).appendChild(s); })();
/* Telegram обуна блоклари (assets/tg.js) — ҳамма саҳифаларга шу ердан уланади. */
(function(){ if (window.__bmTgL) return; window.__bmTgL = 1; var s = document.createElement('script'); s.src = '/assets/tg.js?v=2'; s.async = true; (document.head || document.documentElement).appendChild(s); })();
(function(){
  if (document.querySelector('nav.sub') || window.__bmNav) return; window.__bmNav = 1;
  function curLang(){ var l = null; try { l = localStorage.getItem('bm_lang'); } catch(e){}
    if (!l){ var n = (navigator.language || '').toLowerCase(); l = n.indexOf('ru') === 0 ? 'ru' : n.indexOf('en') === 0 ? 'en' : 'cyr'; } return l; }
  var lang = curLang();
  var ALL = {
    cyr: ['Янгиликлар','Мақолалар','Ставкалар','Рейтинг','Банклар','Валюта','Омонат','Кредит','Ипотека','Факторинг','Бизнес','Луғат','Иш ўринлари','Фактлар','Бўлимлар'],
    lat: ['Yangiliklar','Maqolalar','Stavkalar','Reyting','Banklar','Valyuta','Omonat','Kredit','Ipoteka','Faktoring','Biznes','Luğat','İş örinlari','Faktlar','Bölimlar'],
    ru:  ['Новости','Статьи','Ставки','Рейтинг','Банки','Валюта','Вклады','Кредит','Ипотека','Факторинг','Бизнес','Словарь','Вакансии','Факты','Разделы'],
    en:  ['News','Articles','Rates','Top rates','Banks','Currency','Deposits','Loans','Mortgage','Factoring','Business','Glossary','Jobs','Fun facts','Sections']
  };
  var L = ALL[lang] || ALL.cyr;
  var U = ['/yangiliklar/','/maqolalar/','/stavkalar/','/reyting/','/banklar/','/valyuta/','/omonat-hisoblagich/','/hisoblagich/','/ipoteka/','/faktoring/','/biznes/','/lugat/','/vakansiyalar/','/faktlar/'];
  var path = location.pathname, active = -1;
  for (var i = 0; i < U.length; i++) if (path.indexOf(U[i]) === 0) active = i;
  if (active < 0 && /^\/(maqola|m)\//.test(path)) active = 1;
  var css = document.createElement('style');
  css.textContent =
    '.bm-sub{background:#fff;border-bottom:1px solid #ECE6D8}' +
    '.bm-sub .in{max-width:1160px;margin:0 auto;padding:6px 16px;display:flex;gap:0;overflow-x:auto;scrollbar-width:none;justify-content:space-between}' +
    '.bm-sub .in::-webkit-scrollbar{display:none}' +
    '.bm-sub a{flex:0 0 auto;text-decoration:none;font:700 13px/1 Inter,system-ui,sans-serif;color:#2E4462;padding:10px 6px;border-radius:9px;white-space:nowrap}' +
    '.bm-sub a:hover{background:#F3ECDC;color:#0E2A5C}' +
    '.bm-sub a[aria-current="page"]{background:#0E2A5C;color:#fff}' +
    '@media (max-width:1100px){.bm-sub .in{justify-content:flex-start}}';
  document.head.appendChild(css);
  var nav = document.createElement('nav'); nav.className = 'bm-sub'; nav.setAttribute('aria-label', L[14]);
  nav.innerHTML = '<div class="in">' + U.map(function(u, i){ return '<a href="' + u + '"' + (i === active ? ' aria-current="page"' : '') + '>' + L[i] + '</a>'; }).join('') + '</div>';
  function put(){
    var h = document.querySelector('header.top'); if (h && h.parentNode !== document.body) h = null;
    if (h) h.parentNode.insertBefore(nav, h.nextSibling); else document.body.insertBefore(nav, document.body.firstChild);
    var a = nav.querySelector('[aria-current]'); if (a && a.scrollIntoView) try { nav.firstChild.scrollLeft = a.offsetLeft - 40; } catch(e){}
  }
  document.addEventListener('click', function(ev){ var bt = ev.target.closest && ev.target.closest('[data-lang]'); if (!bt) return;
    setTimeout(function(){ var l2 = ALL[curLang()] || ALL.cyr; nav.querySelectorAll('a').forEach(function(a, i){ a.textContent = l2[i]; }); nav.setAttribute('aria-label', l2[14]); }, 0); });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', put); else put();
})();
