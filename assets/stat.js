/* bmaslahatchi.uz — anonim statistika: sahifa ochilishi va tugmalar bosilishi. Shaxsiy ma'lumot yuborilmaydi. */
(function(){
  var API = 'https://bankchi.pythonanywhere.com/api/hit';
  if (!/bmaslahatchi/.test(location.hostname)) return;
  function send(o){
    try {
      var b = JSON.stringify(o);
      if (navigator.sendBeacon && navigator.sendBeacon(API, new Blob([b], { type:'text/plain' }))) return;
      fetch(API, { method:'POST', body:b, mode:'no-cors', keepalive:true });
    } catch(e) {}
  }
  var p = location.pathname;
  if (p.indexOf('/maqola/') === 0) p = '/maqola/';
  if (p === '/index.html') p = '/';
  var u = '';
  try { u = new URLSearchParams(location.search).get('utm_source') || ''; } catch(e) {}
  send({ t:'pv', p:p, r:document.referrer || '', u:u });
  document.addEventListener('click', function(ev){
    var el = ev.target.closest ? ev.target.closest('a,button') : null;
    if (!el) return;
    var d = el.dataset || {}, n = '';
    if (d.tab) n = 'tab:' + d.tab;
    else if (d.kind) n = 'kind:' + d.kind;
    else if (d.cur) n = 'cur:' + d.cur;
    else if (d.term) n = 'term:' + d.term;
    else if (d.lang) n = 'lang:' + d.lang;
    else if (el.tagName === 'A') {
      var h = el.href || '';
      if (h.indexOf('BankchiTanlovBot') > -1) n = 'out:bot';
      else if (h.indexOf('t.me/bankchimaslahati') > -1 || d.tg) n = 'out:channel';
      else if (el.host && el.host !== location.host && el.closest('.rcard')) n = 'out:bank';
      else if (el.host === location.host && el.pathname !== location.pathname) n = 'go:' + (el.pathname.indexOf('/maqola/') === 0 ? '/maqola/' : el.pathname);
    }
    if (n) send({ t:'ev', e:n });
  }, true);
  document.addEventListener('change', function(ev){
    var t = ev.target;
    if (t && (t.id === 'prod' || t.id === 'crSel')) { var o = t.options[t.selectedIndex]; send({ t:'ev', e:'prod:' + (o ? o.text : '') }); }
  }, true);
})();
