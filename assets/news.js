/* bmaslahatchi.uz — мақолалар: API, тил ва карточкалар */
var BM = (function(){
  'use strict';
  var API = 'https://bankchi.pythonanywhere.com';
  var MAP = {'а':'a','б':'b','в':'v','г':'g','ғ':'gʻ','д':'d','е':'e','ё':'yo','ж':'j','з':'z','и':'i','й':'y','к':'k','қ':'q','л':'l','м':'m','н':'n','о':'o','ў':'oʻ','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ҳ':'h','ц':'ts','ч':'ch','ш':'sh','щ':'sh','ъ':'ʼ','ы':'i','ь':'','э':'e','ю':'yu','я':'ya'};
  var VOW = 'аеёиоуўэюя';
  function toLat(s){
    var out = '';
    for (var i = 0; i < s.length; i++){
      var ch = s[i], lo = ch.toLowerCase(), m = MAP[lo];
      if (m === undefined){ out += ch; continue; }
      if (lo === 'е'){ var prev = (s[i-1] || ' ').toLowerCase(); if (!/[а-яёўқғҳ]/.test(prev) || VOW.indexOf(prev) >= 0 || prev === 'ъ' || prev === 'ь') m = 'ye'; }
      if (ch !== lo){ var nx = s[i+1] || ''; m = (nx && nx !== nx.toLowerCase()) ? m.toUpperCase() : m.charAt(0).toUpperCase() + m.slice(1); }
      out += m;
    }
    return out;
  }
  var UI = {
    cyr:{ latest:'Сўнгги мақолалар', latestLead:'Банк, кредит ва бизнес бўйича батафсил мақолалар.', all:'Барча мақолалар →', more:'Яна юклаш', home:'← Бош саҳифа', allR:'Ҳаммаси',
      share:'Telegram\'да улашиш', related:'Бошқа мақолалар', notfound:'Мақола топилмади ёки ўчирилган.', err:'Мақолаларни юклаб бўлмади. Интернетни текшириб, саҳифани янгиланг.',
      empty:'Ҳали мақолалар йўқ.', articles:'Мақолалар', articlesLead:'Банкчивойдан батафсил маслаҳатлар ва таҳлиллар.', loading:'Юкланмоқда…', views:'кўришлар', channel:'Каналга обуна бўлинг', brandTag:'Шахсий молия ва банк маслаҳатлари', privacy:'Махфийлик сиёсати',
      r:{ yangilik:'Янгиликлар', jahon:'Жаҳон янгиликлари', kredit:'Кредитлар', omonat:'Омонатлар', tadbirkor:'Тадбиркорлик', ipoteka:'Уй-жой ва ипотека', xavfsizlik:'Молиявий хавфсизлик', mba:'Бепул MBA', tahlil:'Таҳлил' } },
    ru:{ latest:'Свежие статьи', latestLead:'Подробные статьи о банках, кредитах и бизнесе.', all:'Все статьи →', more:'Загрузить ещё', home:'← Главная', allR:'Все',
      share:'Поделиться в Telegram', related:'Другие статьи', notfound:'Статья не найдена или удалена.', err:'Не удалось загрузить статьи. Проверьте интернет и обновите страницу.',
      empty:'Статей пока нет.', articles:'Статьи', articlesLead:'Подробные советы и разборы от Банкчивоя.', loading:'Загрузка…', views:'просмотров', channel:'Подписаться на канал', brandTag:'Личные финансы и банковские советы', privacy:'Политика конфиденциальности',
      r:{ yangilik:'Новости', jahon:'Мировые новости', kredit:'Кредиты', omonat:'Вклады', tadbirkor:'Предпринимательство', ipoteka:'Жильё и ипотека', xavfsizlik:'Финансовая безопасность', mba:'Бесплатный MBA', tahlil:'Аналитика' } },
    en:{ latest:'Latest articles', latestLead:'In-depth articles on banking, loans and business.', all:'All articles →', more:'Load more', home:'← Home', allR:'All',
      share:'Share on Telegram', related:'More articles', notfound:'Article not found or removed.', err:'Could not load articles. Check your connection and refresh.',
      empty:'No articles yet.', articles:'Articles', articlesLead:'In-depth tips and analysis from Bankchivoy.', loading:'Loading…', views:'views', channel:'Subscribe', brandTag:'Personal finance and banking advice', privacy:'Privacy policy',
      r:{ yangilik:'News', jahon:'World news', kredit:'Loans', omonat:'Deposits', tadbirkor:'Business', ipoteka:'Housing and mortgage', xavfsizlik:'Financial safety', mba:'Free MBA', tahlil:'Analysis' } }
  };
  function lang(){ var l = null; try { l = localStorage.getItem('bm_lang'); } catch(e){} if (!l){ var n = (navigator.language || '').toLowerCase(); l = n.indexOf('ru') === 0 ? 'ru' : n.indexOf('en') === 0 ? 'en' : 'cyr'; } return l; }
  function setLang(l){ try { localStorage.setItem('bm_lang', l); } catch(e){} }
  function t(k){ var l = lang(), d = UI[l === 'lat' ? 'cyr' : l] || UI.cyr, v = d[k]; return l === 'lat' && typeof v === 'string' ? toLat(v) : v; }
  function rub(k){ var l = lang(), d = (UI[l === 'lat' ? 'cyr' : l] || UI.cyr).r, v = d[k] || ''; return l === 'lat' ? toLat(v) : v; }
  function tx(s){ return lang() === 'lat' ? toLat(s || '') : (s || ''); }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function date(ms){ var d = new Date(ms); return ('0' + d.getDate()).slice(-2) + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + d.getFullYear(); }
  function latHtml(h){ if (lang() !== 'lat') return h; var d = document.createElement('div'); d.innerHTML = h; var w = document.createTreeWalker(d, NodeFilter.SHOW_TEXT), n; while ((n = w.nextNode())) n.nodeValue = toLat(n.nodeValue); return d.innerHTML; }
  var EYE = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>';
  function card(a){
    return '<a class="ncard" href="/maqola/?id=' + a.id + '">' +
      '<span class="nimg">' + (a.image ? '<img src="' + esc(a.image) + '" alt="" loading="lazy">' : '<img class="ph" src="/bv-savol.webp" alt="" loading="lazy">') + '</span>' +
      '<span class="nbody"><span class="npill">' + esc(rub(a.rubric)) + '</span><b>' + esc(tx(a.title)) + '</b><span class="nsum">' + esc(tx(a.summary)) + '</span>' +
      '<span class="nmeta"><span>' + date(a.created) + '</span><span>' + EYE + ' ' + a.views + '</span></span></span></a>';
  }
  function get(path){ return fetch(API + path).then(function(r){ if (!r.ok) throw r.status; return r.json(); }); }
  return { API:API, toLat:toLat, lang:lang, setLang:setLang, t:t, rub:rub, tx:tx, esc:esc, date:date, latHtml:latHtml, card:card, get:get };
})();
