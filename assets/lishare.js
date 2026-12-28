// LinkedIn улашиш: телефонда LinkedIn иловаси матнни қабул қилмайди,
// шунинг учун матн аввал буферга нусхаланади, кейин LinkedIn ҳавола билан очилади.
(function(){
  var MSG = { cyr: 'Матн нусхаланди. LinkedIn очилгач, «Кимдан» қаторида саҳифани танланг ва матнни жойлаштиринг (Вставить).',
    ru: 'Текст скопирован. В LinkedIn выберите, от чьего имени публиковать, и вставьте текст.',
    en: 'Text copied. In LinkedIn, choose who to post as and paste the text.' };
  function lang(){ var l = document.documentElement.lang || ''; return /^ru/.test(l) ? 'ru' : (/^en/.test(l) ? 'en' : 'cyr'); }
  function toast(t){ var d = document.createElement('div'); d.textContent = t;
    d.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);max-width:92%;background:#0E2A5C;color:#fff;padding:12px 16px;border-radius:12px;font:500 15px/1.4 Inter,system-ui,sans-serif;z-index:99999;box-shadow:0 6px 24px rgba(0,0,0,.25);text-align:center';
    document.body.appendChild(d); setTimeout(function(){ d.remove(); }, 6000); }
  function copy(t){ if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t).catch(function(){ fallback(t); });
    fallback(t); return Promise.resolve(); }
  function fallback(t){ var x = document.createElement('textarea'); x.value = t; x.setAttribute('readonly', ''); x.style.position = 'fixed'; x.style.opacity = '0';
    document.body.appendChild(x); x.select(); try { document.execCommand('copy'); } catch(e){} x.remove(); }
  document.addEventListener('click', function(ev){
    var a = ev.target.closest && ev.target.closest('a[data-li]'); if (!a) return;
    var t = a.getAttribute('data-li'); fallback(t);
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).catch(function(){});
    toast(MSG[lang()]);
  }, true);
})();
