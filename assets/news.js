/* bmaslahatchi.uz — мақолалар: API, тил ва карточкалар */
var BM = (function(){
  'use strict';
  var API = 'https://bankchi.pythonanywhere.com';
  var MAP = {'а':'a','б':'b','в':'v','г':'g','ғ':'ğ','д':'d','е':'e','ё':'yo','ж':'j','з':'z','и':'i','й':'y','к':'k','қ':'q','л':'l','м':'m','н':'n','о':'o','ў':'ö','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ҳ':'h','ц':'ts','ч':'ç','ш':'ş','щ':'ş','ъ':'ʼ','ы':'i','ь':'','э':'e','ю':'yu','я':'ya'};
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
    cyr:{ onlyUz:'Бу материал фақат ўзбек тилида.', relNews:'Бошқа янгиликлар', newsT:'Янгиликлар', newsTLead:'Банк, молия ва иқтисодиёт бўйича тезкор хабарлар.', allNewsL:'Барча янгиликлар →', backNews:'← Янгиликлар', backArt:'← Мақолалар', author:'Муаллиф', source:'Манба', translated:'Таржима', bv:'Банкчивой', today:'Бугун', popular:'Энг кўп ўқилган', emptyNews:'Ҳали янгиликлар йўқ.', latest:'Сўнгги мақолалар', latestLead:'Банк, кредит ва бизнес бўйича батафсил мақолалар.', all:'Барча мақолалар →', more:'Яна юклаш', home:'← Бош саҳифа', allR:'Ҳаммаси',
      share:'Telegram\'да улашиш', related:'Бошқа мақолалар', notfound:'Мақола топилмади ёки ўчирилган.', err:'Мақолаларни юклаб бўлмади. Интернетни текшириб, саҳифани янгиланг.',
      empty:'Ҳали мақолалар йўқ.', articles:'Мақолалар', articlesLead:'Банкчивойдан батафсил маслаҳатлар ва таҳлиллар.', loading:'Юкланмоқда…', views:'кўришлар', channel:'Каналга обуна бўлинг', brandTag:'Шахсий молия ва банк маслаҳатлари', privacy:'Махфийлик сиёсати',
      r:{ yangilik:'Ўзбекистон', jahon:'Жаҳон', bank:'Банклар ва молия', kredit:'Кредитлар', omonat:'Омонатлар', tadbirkor:'Тадбиркорлик', faktoring:'Факторинг', ipoteka:'Уй-жой ва ипотека', xavfsizlik:'Молиявий хавфсизлик', mba:'Бепул MBA', tahlil:'Таҳлил', qiziqarli:'Қизиқарли фактлар' } },
    ru:{ onlyUz:'Этот материал доступен только на узбекском языке.', relNews:'Другие новости', newsT:'Новости', newsTLead:'Оперативные новости о банках, финансах и экономике.', allNewsL:'Все новости →', backNews:'← Новости', backArt:'← Статьи', author:'Автор', source:'Источник', translated:'Перевод', bv:'Банкчивой', today:'Сегодня', popular:'Самое читаемое', emptyNews:'Новостей пока нет.', latest:'Свежие статьи', latestLead:'Подробные статьи о банках, кредитах и бизнесе.', all:'Все статьи →', more:'Загрузить ещё', home:'← Главная', allR:'Все',
      share:'Поделиться в Telegram', related:'Другие статьи', notfound:'Статья не найдена или удалена.', err:'Не удалось загрузить статьи. Проверьте интернет и обновите страницу.',
      empty:'Статей пока нет.', articles:'Статьи', articlesLead:'Подробные советы и разборы от Банкчивоя.', loading:'Загрузка…', views:'просмотров', channel:'Подписаться на канал', brandTag:'Личные финансы и банковские советы', privacy:'Политика конфиденциальности',
      r:{ yangilik:'Узбекистан', jahon:'В мире', bank:'Банки и финансы', kredit:'Кредиты', omonat:'Вклады', tadbirkor:'Предпринимательство', faktoring:'Факторинг', ipoteka:'Жильё и ипотека', xavfsizlik:'Финансовая безопасность', mba:'Бесплатный MBA', tahlil:'Аналитика', qiziqarli:'Интересные факты' } },
    en:{ onlyUz:'This material is available only in Uzbek.', relNews:'More news', newsT:'News', newsTLead:'Latest news on banking, finance and the economy.', allNewsL:'All news →', backNews:'← News', backArt:'← Articles', author:'Author', source:'Source', translated:'Translation', bv:'Bankchivoy', today:'Today', popular:'Most read', emptyNews:'No news yet.', latest:'Latest articles', latestLead:'In-depth articles on banking, loans and business.', all:'All articles →', more:'Load more', home:'← Home', allR:'All',
      share:'Share on Telegram', related:'More articles', notfound:'Article not found or removed.', err:'Could not load articles. Check your connection and refresh.',
      empty:'No articles yet.', articles:'Articles', articlesLead:'In-depth tips and analysis from Bankchivoy.', loading:'Loading…', views:'views', channel:'Subscribe', brandTag:'Personal finance and banking advice', privacy:'Privacy policy',
      r:{ yangilik:'Uzbekistan', jahon:'World', bank:'Banks & finance', kredit:'Loans', omonat:'Deposits', tadbirkor:'Business', faktoring:'Factoring', ipoteka:'Housing and mortgage', xavfsizlik:'Financial safety', mba:'Free MBA', tahlil:'Analysis', qiziqarli:'Fun facts' } }
  };
  function lang(){ var l = null; try { l = localStorage.getItem('bm_lang'); } catch(e){} if (!l){ var n = (navigator.language || '').toLowerCase(); l = n.indexOf('ru') === 0 ? 'ru' : n.indexOf('en') === 0 ? 'en' : 'cyr'; } return l; }
  function setLang(l){ try { localStorage.setItem('bm_lang', l); } catch(e){} try { var u = new URL(location.href); if (l === 'cyr') u.searchParams.delete('lang'); else u.searchParams.set('lang', l); history.replaceState(null, '', u); var c = document.querySelector('link[rel=canonical]'); if (c) c.href = c.href.split('?')[0] + (l === 'cyr' ? '' : '?lang=' + l); } catch(e){} }
  function t(k){ var l = lang(), d = UI[l === 'lat' ? 'cyr' : l] || UI.cyr, v = d[k]; return l === 'lat' && typeof v === 'string' ? toLat(v) : v; }
  function rub(k){ var l = lang(), d = (UI[l === 'lat' ? 'cyr' : l] || UI.cyr).r, v = d[k] || ''; return l === 'lat' ? toLat(v) : v; }
  function tx(s){ return lang() === 'lat' ? toLat(s || '') : (s || ''); }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function date(ms){ var d = new Date(ms); return ('0' + d.getDate()).slice(-2) + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + d.getFullYear(); }
  function latHtml(h){ if (lang() !== 'lat') return h; var d = document.createElement('div'); d.innerHTML = h; var w = document.createTreeWalker(d, NodeFilter.SHOW_TEXT), n; while ((n = w.nextNode())) n.nodeValue = toLat(n.nodeValue); return d.innerHTML; }
  function trOf(a){ var l = lang(); return (l === 'ru' || l === 'en') && a.tr && a.tr[l] ? a.tr[l] : null; }
  function title(a){ var t = trOf(a); return t ? t.title : tx(a.title); }
  function summary(a){ var t = trOf(a); return t ? t.summary : tx(a.summary); }
  function body(a){ var t = trOf(a); return t && t.html ? t.html : latHtml(a.html); }
  function untranslated(a){ var l = lang(); return (l === 'ru' || l === 'en') && !trOf(a); }
  var EYE = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>';
  function card(a){
    return '<a class="ncard" href="/maqola/?id=' + a.id + '">' +
      (a.image ? '<span class="nimg fit" style="--bg:url(&quot;' + esc(a.image) + '&quot;)">' : '<span class="nimg">') + (a.image ? '<img src="' + esc(a.image) + '" alt="' + esc(title(a)) + '" loading="lazy">' : '<img class="ph" src="/bv-savol.webp" alt="" loading="lazy">') + '</span>' +
      '<span class="nbody"><span class="npill">' + esc(rub(a.rubric)) + '</span><b>' + esc(title(a)) + '</b><span class="nsum">' + esc(summary(a)) + '</span>' +
      '<span class="nmeta"><span>' + date(a.created) + '</span><span>' + EYE + ' ' + a.views + '</span></span></span></a>';
  }
  function hm(d){ return ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2); }
  function when(ms){ var d = new Date(ms), n = new Date(); return d.toDateString() === n.toDateString() ? hm(d) : date(ms) + ' ' + hm(d); }
  function row(a){
    return '<a class="nrow" href="/maqola/?id=' + a.id + '"><span class="nt"><time>' + when(a.created) + '</time><span class="npill">' + esc(rub(a.rubric)) + '</span></span>' +
      '<b>' + esc(title(a)) + '</b>' + (a.image ? '<img src="' + esc(a.image) + '" alt="' + esc(title(a)) + '" loading="lazy">' : '') + '</a>';
  }
  function raw(path){ return fetch(API + path).then(function(r){ if (!r.ok) throw r.status; return r.json(); }); }
  // Ставкалар сайтнинг ўзидаги /data/rates.json'дан олинади; бўлмаса сервердан.
  function local(){ return fetch('/data/rates.json', { cache:'no-cache' }).then(function(r){ if (!r.ok) throw r.status; return r.json(); }); }
  var MON = { yanvar:1, fevral:2, mart:3, aprel:4, may:5, iyun:6, iyul:7, avgust:8, sentyabr:9, oktyabr:10, noyabr:11, dekabr:12 };
  function dk(s){ var m = /(\d+)-([a-z']+)\s+(\d{4})/i.exec(s || ''); return m ? (+m[3]) * 10000 + (MON[m[2].toLowerCase()] || 0) * 100 + (+m[1]) : 0; }
  function latest(a){ var b = ''; a.forEach(function(x){ if (dk(x.date) > dk(b)) b = x.date; }); return b; }
  function oldest(a){ var b = ''; a.forEach(function(x){ if (!b || dk(x.date) < dk(b)) b = x.date; }); return b; }
  function market(R, m){
    m = m || {};
    var dep = (R.deposits || []).filter(function(x){ return x.rate != null && !x.restricted && (x.cur || 'UZS') === 'UZS'; })
      .map(function(x, i){ return [x, i]; }).sort(function(a, b){ return b[0].rate - a[0].rate || a[1] - b[1]; }).map(function(a){ return a[0]; });
    m.deposits = { date: oldest(dep.slice(0, 5)), items: dep.slice(0, 5).map(function(x){ return { bank:x.bank, name:x.name, rate:x.rate, rate_text:x.rate_text || '', term:x.term || '' }; }) };
    var cr = { date: latest(R.credits || []) };
    ['jismoniy', 'yuridik'].forEach(function(k){
      var g = {};
      (R.credits || []).forEach(function(x){ if (x.kind === k && x.rate != null) (g[x.product] = g[x.product] || []).push(x); });
      cr[k] = Object.keys(g).map(function(p){
        var top = g[p].slice().sort(function(a, b){ return a.rate - b.rate; }).slice(0, 3).map(function(x){ return { bank:x.bank, cond:x.cond || '', date:x.date, mb:!!x.mb, name:x.name || '', rate:x.rate, rate_text:x.rate_text || '', source:x.source || '' }; });
        return { bank: top[0].bank, product: p, rate: top[0].rate, top: top };
      }).sort(function(a, b){ return a.rate - b.rate; });
    });
    m.credits = cr; return m;
  }
  function get(path){
    if (path.indexOf('/api/rates') === 0) return local().catch(function(){ return raw(path); });
    if (path.indexOf('/api/market') === 0) return Promise.all([raw(path).catch(function(){ return null; }), local().catch(function(){ return null; })])
      .then(function(v){ if (!v[0] && !v[1]) throw 0; return v[1] ? market(v[1], v[0]) : v[0]; });
    return raw(path);
  }
  return { title:title, summary:summary, body:body, untranslated:untranslated, row:row, when:when, API:API, toLat:toLat, lang:lang, setLang:setLang, t:t, rub:rub, tx:tx, esc:esc, date:date, latHtml:latHtml, card:card, get:get };
})();
