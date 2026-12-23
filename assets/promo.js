(function(){
  /* Ёпилса 7 кун қайта чиқмайди. */
  try{ var off=+localStorage.getItem('bm_promo_off'); if(off && Date.now()-off < 7*864e5) return; }catch(e){}
  if(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var css=document.createElement('style');
  css.textContent=
    '.bm-pv{position:fixed;right:14px;bottom:226px;z-index:42;width:132px;border-radius:16px;overflow:visible;box-shadow:0 12px 28px rgba(10,31,69,.28);border:2px solid #E6C47A;background:#0E2A5C;cursor:pointer}'+
    '.bm-pv video{display:block;width:100%;height:auto;border-radius:14px}'+
    '.bm-pv .x{position:absolute;top:-11px;left:-11px;width:26px;height:26px;border-radius:50%;border:1px solid #ECE6D8;background:#fff;color:#0E2A5C;font-size:15px;line-height:1;cursor:pointer;box-shadow:0 2px 6px rgba(0,0,0,.15)}'+
    '.bm-pv-full{position:fixed;inset:0;z-index:100;background:rgba(6,18,42,.86);display:flex;align-items:center;justify-content:center;padding:16px}'+
    '.bm-pv-full video{max-height:92vh;max-width:100%;border-radius:18px;border:2px solid #E6C47A}'+
    '@media (max-width:1300px) and (min-width:601px){.bm-pv{width:84px;bottom:160px}}'+
    '@media (min-width:1001px){html.sketch .bm-pv{left:14px;right:auto;bottom:150px}}'+
    '.bm-pv.in{position:absolute;right:18px;bottom:22px;left:auto;width:92px;z-index:3;border-radius:14px}.bm-pv.in video{border-radius:12px}'+
    '@media (max-width:600px){.bm-pv{width:34vw;max-width:150px;bottom:140px;left:10px;right:auto;border-radius:12px}.bm-pv video{border-radius:10px}}'+
    /* Кенг экранда — чап бўш майдонда катта, дарров кўринади */
    '@media (min-width:1628px){.bm-pv,.bm-pv.in,html.sketch .bm-pv{--w:min(300px,calc((100vw - 1328px)/2 - 48px));position:fixed;width:var(--w);left:calc(((100vw - 1328px)/2 - var(--w))/2);right:auto;top:150px;bottom:auto;z-index:42;border-radius:18px}.bm-pv video{border-radius:16px}}';
  document.head.appendChild(css);
  var box=document.createElement('div'); box.className='bm-pv';
  box.innerHTML='<video src="/media/promo.mp4" poster="/media/promo.jpg" muted loop playsinline preload="none" aria-label="bmaslahatchi.uz"></video><button class="x" type="button" aria-label="close">×</button>';
  var host = document.querySelector('.hero-in > div:first-child');
  var v=box.querySelector('video');
  function play(){ var p=v.play&&v.play(); if(p&&p.catch)p.catch(function(){}); }
  var wide = window.matchMedia && matchMedia('(min-width:1628px)').matches;
  if (wide){ document.body.appendChild(box); play(); }
  else if (host && !document.documentElement.classList.contains('sketch') && window.matchMedia && matchMedia('(min-width:1001px)').matches){ box.className = 'bm-pv in'; host.style.position = 'relative'; host.appendChild(box); play(); }
  else {
    /* Сузиб юрувчи ойна дарров эмас: саҳифа ярмигача ўқилганда ёки 40 сониядан кейин чиқади. */
    var shown=false, tm=setTimeout(show, 40000);
    function onScroll(){ var d=document.documentElement, h=d.scrollHeight-innerHeight; if(h>0 && (scrollY||d.scrollTop)/h>=0.5) show(); }
    function show(){ if(shown) return; shown=true; clearTimeout(tm); removeEventListener('scroll', onScroll); document.body.appendChild(box); play(); }
    addEventListener('scroll', onScroll, {passive:true});
  }
  box.querySelector('.x').onclick=function(e){ e.stopPropagation(); box.remove(); try{localStorage.setItem('bm_promo_off',String(Date.now()))}catch(_){} };
  box.onclick=function(){
    var f=document.createElement('div'); f.className='bm-pv-full';
    f.innerHTML='<video src="/media/promo.mp4" autoplay muted loop playsinline controls></video>';
    f.onclick=function(e){ if(e.target===f) f.remove(); };
    document.addEventListener('keydown',function k(e){ if(e.key==='Escape'){ f.remove(); document.removeEventListener('keydown',k);} });
    document.body.appendChild(f);
  };
})();
