/* «Тилаклар арчаси» — Янги йил 2027 режими (фақат бош саҳифа).
 * Ўчириш: пастдаги ON = false қилинг. Акс ҳолда 2027 йил 5 январь кун охиригача (Тошкент вақти) ишлайди ва ўзи ўчади.
 * Тилаклар серверда: bankchi.pythonanywhere.com/api/wishes (код: tools/archa_server/wishes.py).
 * Банкчивой расмини алмаштириш: BV ўзгарувчиси.
 */
(function(){
  var ON = true;
  var END = Date.UTC(2027, 0, 5, 19, 0, 0); // 6 январь 00:00, Тошкент (UTC+5)
  var API = 'https://bankchi.pythonanywhere.com/api/wishes';
  var B = window.BM_ARCHA_BASE != null ? window.BM_ARCHA_BASE : '/';
  var BV = { src:B + 'bv-sehrgar.webp', w:560, h:610, tipX:89.5, tipY:17 }; // таёқча учи (расмга нисбатан %)
  if (!ON || Date.now() >= END || window.__bmArcha) return;
  var hero = document.querySelector('.hero'); if (!hero) return;
  window.__bmArcha = 1;

  var MAXLEN = 80;
  var TX = {
    cyr:{ t:'Тилаклар арчаси', s:'2027 йил учун тилагингизни ёзинг. У байрам арчасига безак бўлиб осилади.', ft:'Сиз ҳам тилак қўшинг!', fs:'Тилагингиз текширувдан кейин арчада ҳамма учун кўринади.', ph:'Сизнинг тилагингиз…', btn:'Арчага қўшиш', cnt:'Арчага қўшилган тилаклар', mine:'Сизнинг тилагингиз · текширувда', bv:'Банкчивой', start:'2027 йилда ҳаммага барака!',
      ok:'Раҳмат! Тилагингиз арчага осилди. Текширувдан кейин уни ҳамма кўради.', lim:'Бугун тилак қўшгансиз. Эртага яна ёзишингиз мумкин.', bad:'Тилакда ҳавола, реклама ёки ножўя сўз бўлмасин.', len:'Тилак 3 тадан 80 тагача белгидан иборат бўлсин.', err:'Ҳозир қабул қила олмадим. Бироздан кейин яна уриниб кўринг.', send:'Юборилмоқда…', rules:'Ҳавола ва реклама қабул қилинмайди. Кунига битта тилак.', alt:'Шамлар ёнган байрам залидаги безатилган арча', bvAlt:'Банкчивой сеҳргар кийимида', close:'Ёпиш' },
    lat:{ t:'Tilaklar arçasi', s:'2027-yil uçun tilagingizni yozing. U bayram arçasiga bezak bölib osiladi.', ft:'Siz ham tilak qöşing!', fs:'Tilagingiz tekşiruvdan keyin arçada hamma uçun körinadi.', ph:'Sizning tilagingiz…', btn:'Arçaga qöşiş', cnt:'Arçaga qöşilgan tilaklar', mine:'Sizning tilagingiz · tekşiruvda', bv:'Bankçivoy', start:'2027-yilda hammaga baraka!',
      ok:'Rahmat! Tilagingiz arçaga osildi. Tekşiruvdan keyin uni hamma köradi.', lim:'Bugun tilak qöşgansiz. Ertaga yana yozişingiz mumkin.', bad:'Tilakda havola, reklama yoki nojöya söz bölmasin.', len:'Tilak 3 tadan 80 tagaça belgidan iborat bölsin.', err:'Hozir qabul qila olmadim. Birozdan keyin yana urinib köring.', send:'Yuborilmoqda…', rules:'Havola va reklama qabul qilinmaydi. Kuniga bitta tilak.', alt:'Şamlar yongan bayram zalidagi bezatilgan arça', bvAlt:'Bankçivoy sehrgar kiyimida', close:'Yopiş' },
    ru:{ t:'Ёлка желаний', s:'Напишите своё желание на 2027 год, и оно повиснет на праздничной ёлке.', ft:'Добавьте и своё желание!', fs:'После проверки ваше желание увидят все.', ph:'Ваше желание…', btn:'Повесить на ёлку', cnt:'Желаний на ёлке', mine:'Ваше желание · на проверке', bv:'Банкчивой', start:'Всем достатка в 2027 году!',
      ok:'Спасибо! Ваше желание на ёлке. После проверки его увидят все.', lim:'Сегодня вы уже добавили желание. Завтра можно ещё одно.', bad:'В желании не должно быть ссылок, рекламы и грубых слов.', len:'Желание должно быть от 3 до 80 символов.', err:'Сейчас не получилось принять. Попробуйте чуть позже.', send:'Отправляем…', rules:'Ссылки и реклама не принимаются. Одно желание в день.', alt:'Нарядная ёлка в праздничном зале со свечами', bvAlt:'Банкчивой в костюме волшебника', close:'Закрыть' },
    en:{ t:'Wishing tree', s:'Write your wish for 2027 and it will hang on the holiday tree.', ft:'Add your wish too!', fs:'Once checked, your wish will be visible to everyone.', ph:'Your wish…', btn:'Hang it on the tree', cnt:'Wishes on the tree', mine:'Your wish · being checked', bv:'Bankchivoy', start:'Prosperity to all in 2027!',
      ok:'Thank you! Your wish is on the tree. Everyone will see it once it is checked.', lim:'You have already added a wish today. You can add another tomorrow.', bad:'Please leave out links, ads and rude words.', len:'A wish should be 3 to 80 characters long.', err:'Could not accept it right now. Please try again a bit later.', send:'Sending…', rules:'No links or ads. One wish a day.', alt:'Decorated tree in a candle-lit holiday hall', bvAlt:'Bankchivoy dressed as a wizard', close:'Close' }
  };
  function lang(){ var l = 'cyr'; try { l = localStorage.getItem('bm_lang') || 'cyr'; } catch(e){} return TX[l] ? l : 'cyr'; }
  function t(k){ return TX[lang()][k]; }
  function get(k){ try { return localStorage.getItem(k); } catch(e){ return null; } }
  function put(k, v){ try { localStorage.setItem(k, v); } catch(e){} }

  // Арчадаги жойлар (расмга нисбатан %, x — марказ, y — ип боши). Телефонда MOB.
  var DESK = [[50,20],[39,31],[61,31],[50,43],[31,46],[69,46],[40,58],[60,58],[26,63],[74,63]];
  var MOB = [[50,19],[34,34],[66,34],[50,49],[45,65],[73,63]];
  var SLOTS = DESK;

  var css = document.createElement('style');
  css.textContent =
    '#archa{position:relative;max-width:1160px;margin:22px auto 0;border-radius:28px;overflow:hidden;background:#140d08;color:#FBF3E0;isolation:isolate}' +
    '@media (max-width:1192px){#archa{margin:12px 16px 0}}' +
    '#archa .az-blur{position:absolute;inset:-40px;width:calc(100% + 80px);max-width:none;height:calc(100% + 80px);object-fit:cover;filter:blur(24px) brightness(.7) saturate(1.15);z-index:-1}' +
    '#archa .az-in{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,580px) minmax(260px,1fr);align-items:end;min-height:560px}' +
    '#archa .az-head{grid-column:1/-1;grid-row:1;align-self:start;z-index:3;padding:26px 32px 0;max-width:420px}' +
    '#archa h2{margin:0 0 6px;font:700 clamp(28px,3.4vw,42px)/1.1 Georgia,"Times New Roman",serif;color:#F3D488;text-shadow:0 2px 14px rgba(0,0,0,.6),0 0 22px rgba(230,180,80,.35)}' +
    '#archa .az-head p{margin:0;font-size:15.5px;line-height:1.45;color:#F7EBD0;text-shadow:0 1px 8px rgba(0,0,0,.7)}' +
    '#archa .az-stage{grid-column:2;grid-row:1;position:relative;width:100%;aspect-ratio:1312/1199;margin-top:70px}' +
    '#archa .az-tree{width:100%;height:100%;object-fit:cover;-webkit-mask:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent),linear-gradient(transparent,#000 10%,#000 90%,transparent);-webkit-mask-composite:source-in;mask:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent),linear-gradient(transparent,#000 10%,#000 90%,transparent);mask-composite:intersect}' +
    '#archa .az-bv{grid-column:1;grid-row:1;position:relative;align-self:end;justify-self:end;width:min(380px,135%);margin-right:-120px;z-index:2;pointer-events:none}' +
    '#archa .az-bv img{width:100%;height:auto;filter:drop-shadow(0 10px 24px rgba(0,0,0,.55))}' +
    '#archa .az-spark{position:absolute;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:radial-gradient(circle,#fff 0,#FFE7A0 18%,rgba(255,200,90,.55) 38%,transparent 70%);animation:azGlow 2.4s ease-in-out infinite}' +
    '#archa .az-spark i{position:absolute;left:50%;top:50%;width:5px;height:5px;border-radius:50%;background:#FFE7A0;box-shadow:0 0 8px #FFD36B;opacity:0;animation:azFly 2.6s linear infinite}' +
    '@keyframes azGlow{50%{transform:scale(1.35);opacity:.8}}' +
    '@keyframes azFly{0%{opacity:0;transform:translate(0,0) scale(1)}15%{opacity:1}100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.3)}}' +
    '#archa .az-side{grid-column:3;grid-row:1;align-self:center;justify-self:stretch;max-width:300px;margin:80px 16px 24px 8px;z-index:3;display:flex;flex-direction:column;gap:14px}' +
    '#archa .az-card{background:linear-gradient(180deg,#FBF1DA,#F1DFB8);color:#3A2410;border:2px solid #C9A24A;border-radius:18px;padding:18px 18px 16px;box-shadow:0 18px 40px rgba(0,0,0,.45),inset 0 0 30px rgba(160,110,40,.18)}' +
    '#archa .az-card h3{margin:0 0 6px;font:700 22px/1.15 Georgia,serif;color:#5A1712}' +
    '#archa .az-card p{margin:0 0 12px;font-size:14px;line-height:1.4}' +
    '#archa textarea{display:block;width:100%;min-height:68px;resize:none;border:1.5px solid #D9C08A;border-radius:12px;padding:10px 12px;font:16px/1.35 Inter,system-ui,sans-serif;color:#2A1A0C;background:#FFFCF4}' +
    '#archa textarea:focus{outline:2px solid #C9A24A;outline-offset:1px}' +
    '#archa .az-meta{display:flex;justify-content:space-between;gap:8px;font-size:12px;color:#7A5A30;margin:5px 2px 10px}' +
    '#archa .az-btn{width:100%;min-height:48px;border:0;border-radius:12px;background:linear-gradient(180deg,#8E1F22,#6A1216);color:#FBE9C0;font:700 15.5px Inter,system-ui,sans-serif;cursor:pointer;box-shadow:0 6px 16px rgba(106,18,22,.35)}' +
    '#archa .az-btn:disabled{opacity:.6;cursor:default}' +
    '#archa .az-msg{margin:10px 0 0;font-size:13.5px;font-weight:600;line-height:1.4;min-height:1px}' +
    '#archa .az-msg.ok{color:#1F6A34}#archa .az-msg.no{color:#8E1F22}' +
    '#archa .az-hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}' +
    '#archa .az-count{display:flex;align-items:center;gap:12px;background:rgba(20,12,6,.72);border:1.5px solid #C9A24A;border-radius:16px;padding:12px 16px;box-shadow:0 10px 26px rgba(0,0,0,.4)}' +
    '#archa .az-count span{font-size:13.5px;color:#F1E2BE;line-height:1.3}' +
    '#archa .az-count b{display:block;font:700 30px/1.05 Georgia,serif;color:#F3D488}' +
    '#archa .az-tag{position:absolute;transform:translateX(-50%);width:16.5%;display:flex;flex-direction:column;align-items:center;transform-origin:50% 0;animation:azSwing 5s ease-in-out infinite;transition:opacity .6s;z-index:1;cursor:pointer;border:0;background:none;padding:0;font:inherit;color:inherit}' +
    '#archa .az-tag::before{content:"";width:1.5px;height:12px;background:linear-gradient(#E8C46A,#B88A2E)}' +
    '#archa .az-tag svg{width:34%;height:auto;margin:-10px 0 -9px;position:relative;z-index:2;filter:drop-shadow(0 1px 2px rgba(0,0,0,.4))}' +
    '#archa .az-tag p{margin:0;width:100%;padding:12% 8% 10%;background:radial-gradient(ellipse at 50% 35%,#FFF6DF,#F1DCAE 75%,#E3C58A);border:1.5px solid #B8892F;border-radius:46% 46% 42% 42%/30% 30% 46% 46%;box-shadow:0 6px 14px rgba(0,0,0,.45),0 0 18px rgba(255,210,120,.25);color:#3A2410;font:600 clamp(9.5px,1.12vw,12.5px)/1.25 Georgia,serif;text-align:center;overflow:hidden;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow-wrap:break-word;hyphens:auto}' +
    '#archa .az-tag small{display:block;font:italic 600 .82em/1.2 Georgia,serif;color:#8A5A18;margin-top:2px}' +
    '#archa .az-tag.mine p{border-color:#8E1F22;box-shadow:0 0 0 2px rgba(142,31,34,.25),0 6px 14px rgba(0,0,0,.45),0 0 22px rgba(255,210,120,.45)}' +
    '#archa .az-tag.hide{opacity:0}' +
    '#archa .az-tag:nth-child(2n){animation-duration:6s;animation-delay:-2s}#archa .az-tag:nth-child(3n){animation-duration:5.5s;animation-delay:-1s}' +
    '@keyframes azSwing{0%,100%{transform:translateX(-50%) rotate(-2.2deg)}50%{transform:translateX(-50%) rotate(2.2deg)}}' +
    '#archa .az-full{position:absolute;left:50%;bottom:4%;transform:translateX(-50%);width:min(88%,380px);z-index:5;background:#FBF1DA;color:#3A2410;border:2px solid #C9A24A;border-radius:14px;padding:12px 40px 12px 14px;font:600 15px/1.4 Georgia,serif;box-shadow:0 12px 30px rgba(0,0,0,.5)}' +
    '#archa .az-full button{position:absolute;top:6px;right:6px;width:30px;height:30px;border:0;border-radius:50%;background:#EEDDB5;color:#5A1712;font-size:18px;cursor:pointer}' +
    '#archa .az-fly{position:absolute;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;background:#FFE7A0;box-shadow:0 0 14px 6px rgba(255,210,110,.8);z-index:6;transition:left 1s cubic-bezier(.3,.7,.4,1),top 1s cubic-bezier(.3,.7,.4,1),opacity .3s}' +
    'body:has(#archa) .bm-tree{display:none}' +
    '@media (min-width:861px){#archa.az-mid .az-in{grid-template-columns:minmax(0,1fr) minmax(0,520px) 250px}#archa.az-mid .az-bv{width:260px;margin-right:-90px}#archa.az-mid .az-side{margin:80px 14px 24px 0}}' +
    '@media (max-width:860px){' +
      '#archa{border-radius:22px}' +
      '#archa .az-in{display:block;min-height:0}' +
      '#archa .az-head{padding:20px 18px 0;max-width:none}' +
      '#archa .az-head p{font-size:14.5px}' +
      '#archa .az-stage{margin:0 auto;width:min(100%,560px)}' +
      '#archa .az-tag{width:25%}#archa .az-tag p{font-size:clamp(8px,2.4vw,11.5px);-webkit-line-clamp:3;padding:12% 6% 9%}' +
      '#archa .az-bv{position:absolute;left:-3%;bottom:-2%;width:30%;margin:0}' +
      '#archa .az-side{width:auto;max-width:none;margin:0;padding:6px 16px 18px}' +
      '#archa .az-count{order:-1}' +
    '}' +
    '@media (prefers-reduced-motion:reduce){#archa .az-tag,#archa .az-spark,#archa .az-spark i{animation:none}#archa .az-spark i{display:none}}' +
    '@media print{#archa{display:none}}';
  document.head.appendChild(css);

  var BOW = '<svg viewBox="0 0 40 22" aria-hidden="true"><path d="M20 11C14 2 4 0 3 6s7 10 17 5zM20 11c6-9 16-11 17-5s-7 10-17 5z" fill="#A8161C" stroke="#6E0C10" stroke-width="1.2"/><path d="M18 12l-5 9 4-1 2 2 1-10zM22 12l5 9-4-1-2 2-1-10z" fill="#8E1219"/><circle cx="20" cy="11" r="3.2" fill="#C9A24A"/></svg>';

  var sec = document.createElement('section');
  sec.id = 'archa'; sec.setAttribute('aria-labelledby', 'az-t');
  var SRC = 'srcset="' + B + 'archa-zal-m.webp 640w, ' + B + 'archa-zal.webp 1100w" sizes="(max-width:860px) 100vw, 600px"';
  sec.innerHTML =
    '<img class="az-blur" ' + SRC + ' src="' + B + 'archa-zal-m.webp" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
    '<div class="az-in">' +
      '<div class="az-head"><h2 id="az-t"></h2><p class="az-s"></p></div>' +
      '<div class="az-stage"><img class="az-tree" ' + SRC + ' src="' + B + 'archa-zal.webp" width="1312" height="1199" alt="" loading="lazy" decoding="async"><div class="az-tags"></div>' +
        '<div class="az-bv"><img src="' + BV.src + '" width="' + BV.w + '" height="' + BV.h + '" alt="" loading="lazy" decoding="async"><span class="az-spark" style="left:' + BV.tipX + '%;top:' + BV.tipY + '%"></span></div>' +
      '</div>' +
      '<div class="az-side">' +
        '<form class="az-card" novalidate><h3 class="az-ft"></h3><p class="az-fs"></p>' +
          '<label class="az-hp" aria-hidden="true">Website <input name="website" tabindex="-1" autocomplete="off"></label>' +
          '<textarea name="t" maxlength="' + MAXLEN + '" rows="2" required></textarea>' +
          '<div class="az-meta"><span class="az-rules"></span><span class="az-n">0/' + MAXLEN + '</span></div>' +
          '<button class="az-btn" type="submit"></button><p class="az-msg" role="status" aria-live="polite"></p></form>' +
        '<div class="az-count"><svg width="36" height="36" viewBox="0 0 24 24" fill="#E6C47A" aria-hidden="true"><path d="M12 2l2.6 4.4H9.4zM12 5l4 6h-2.4l3.4 5H14l3.5 5h-11L10 16H7l3.4-5H8z"/></svg><span><span class="az-cl"></span><b class="az-c">…</b></span></div>' +
      '</div>' +
    '</div>';
  var after = hero.nextElementSibling && hero.nextElementSibling.classList.contains('trust') ? hero.nextElementSibling : hero;
  after.parentNode.insertBefore(sec, after.nextSibling);

  // Банкчивойни арча саҳнасига (телефонда) ёки чап устунга (компьютерда) жойлаш
  var bvBox = sec.querySelector('.az-bv'), stage = sec.querySelector('.az-stage'), inn = sec.querySelector('.az-in');
  var mq = window.matchMedia('(max-width:860px)');
  function placeBv(){ if (mq.matches){ if (bvBox.parentNode !== stage) stage.appendChild(bvBox); } else if (bvBox.parentNode !== inn) inn.insertBefore(bvBox, stage); }
  function onMq(){ placeBv(); if (typeof draw === 'function' && tags) draw(); }
  function fitW(){ sec.classList.toggle('az-mid', sec.clientWidth <= 1060); }
  fitW(); window.addEventListener('resize', fitW);
  placeBv(); if (mq.addEventListener) mq.addEventListener('change', onMq); else if (mq.addListener) mq.addListener(onMq);

  var spark = sec.querySelector('.az-spark');
  for (var i = 0; i < 7; i++){ var p = document.createElement('i'); p.style.setProperty('--dx', (40 + Math.random() * 120) + 'px'); p.style.setProperty('--dy', (-30 - Math.random() * 90) + 'px'); p.style.animationDelay = (i * .37) + 's'; spark.appendChild(p); }

  var $ = function(s){ return sec.querySelector(s); };
  var form = $('form'), ta = $('textarea'), msg = $('.az-msg'), btn = $('.az-btn'), cEl = $('.az-c'), tags = $('.az-tags');
  var count = null, items = [], mine = null;
  try { mine = JSON.parse(get('bm_archa_mine') || 'null'); } catch(e){}
  if (mine && (!mine.t || Date.now() - (mine.at || 0) > 7 * 864e5)) mine = null;

  function texts(){
    sec.lang = { cyr:'uz-Cyrl', lat:'uz-Latn', ru:'ru', en:'en' }[lang()];
    $('#az-t').textContent = t('t'); $('.az-s').textContent = t('s');
    $('.az-ft').textContent = t('ft'); $('.az-fs').textContent = t('fs');
    ta.placeholder = t('ph'); ta.setAttribute('aria-label', t('ph'));
    btn.textContent = btn.disabled ? t('send') : t('btn');
    $('.az-rules').textContent = t('rules'); $('.az-cl').textContent = t('cnt');
    $('.az-tree').alt = t('alt'); bvBox.querySelector('img').alt = t('bvAlt');
    if (msg.dataset.k) msg.textContent = t(msg.dataset.k);
    draw();
  }
  function fmt(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
  function showCount(){ cEl.textContent = count == null ? '—' : fmt(count); }

  // Арчага тилак осиш
  var shown = [], pool = [], rot = 0;
  function slotN(){ SLOTS = mq.matches ? MOB : DESK; return SLOTS.length; }
  function tagEl(i, w){
    var b = document.createElement('button'); b.type = 'button'; b.className = 'az-tag' + (w.mine ? ' mine' : '');
    b.style.left = SLOTS[i][0] + '%'; b.style.top = SLOTS[i][1] + '%';
    b.innerHTML = BOW + '<p></p>';
    var p = b.querySelector('p'); p.textContent = w.t;
    if (w.sign){ var s = document.createElement('small'); s.textContent = w.sign; p.appendChild(s); }
    b.onclick = function(){ full(w); };
    return b;
  }
  function list(){
    var L = items.slice();
    if (mine && !L.some(function(x){ return x.id === mine.id; })) L.unshift({ id:'m', t:mine.t, mine:1, sign:t('mine') });
    if (!L.length) L.push({ id:'bv', t:t('start'), sign:'— ' + t('bv') });
    return L;
  }
  function draw(){
    var L = list(), N = slotN(), n = Math.min(N, L.length), free = [], take = L.slice(0, n);
    for (var s = 0; s < N; s++) free.push(s);
    tags.textContent = ''; shown = [];
    // битта тилак ёки ўз тилаги — марказда (4-жой), қолганлари тартиб билан
    take.forEach(function(w){ if ((w.mine || n === 1) && shown[3] == null){ shown[3] = w; free.splice(free.indexOf(3), 1); w._c = 1; } });
    take.forEach(function(w){ if (!w._c) shown[free.shift()] = w; delete w._c; });
    for (s = 0; s < SLOTS.length; s++) if (shown[s]) tags.appendChild(tagEl(s, shown[s]));
    pool = L.slice(n);
  }
  function rotate(){
    if (!pool.length || document.hidden) return;
    var els = tags.querySelectorAll('.az-tag:not(.mine)'); if (!els.length) return;
    var el = els[rot++ % els.length], idx = SLOTS.findIndex(function(sl){ return el.style.left === sl[0] + '%' && el.style.top === sl[1] + '%'; });
    if (idx < 0) return;
    var next = pool.shift(); pool.push(shown[idx]); shown[idx] = next;
    el.classList.add('hide');
    setTimeout(function(){ var nEl = tagEl(idx, next); nEl.classList.add('hide'); el.replaceWith(nEl); requestAnimationFrame(function(){ requestAnimationFrame(function(){ nEl.classList.remove('hide'); }); }); }, 650);
  }
  setInterval(rotate, 5000);

  function full(w){
    var old = $('.az-full'); if (old) old.remove();
    var d = document.createElement('div'); d.className = 'az-full'; d.setAttribute('role', 'dialog');
    d.innerHTML = '<span></span><button type="button">×</button>';
    d.firstChild.textContent = w.t + (w.sign ? ' ' + w.sign : '');
    d.lastChild.setAttribute('aria-label', t('close')); d.lastChild.onclick = function(){ d.remove(); };
    stage.appendChild(d); d.lastChild.focus();
  }

  function load(){
    fetch(API, { cache:'no-store' }).then(function(r){ if (!r.ok) throw r.status; return r.json(); }).then(function(j){
      count = typeof j.count === 'number' ? j.count : null;
      items = (j.items || []).filter(function(x){ return x && typeof x.t === 'string'; }).map(function(x){ return { id:x.id, t:x.t }; });
      if (mine && items.some(function(x){ return x.id === mine.id; })){ mine = null; try { localStorage.removeItem('bm_archa_mine'); } catch(e){} }
      showCount(); draw();
    }).catch(function(){ showCount(); });
  }

  ta.addEventListener('input', function(){ $('.az-n').textContent = ta.value.length + '/' + MAXLEN; });
  function say(k, ok){ msg.dataset.k = k; msg.textContent = t(k); msg.className = 'az-msg ' + (ok ? 'ok' : 'no'); }
  function fly(){
    var sr = stage.getBoundingClientRect(), from = spark.getBoundingClientRect(), slot = SLOTS[3];
    var f = document.createElement('span'); f.className = 'az-fly';
    f.style.left = (from.left + from.width / 2 - sr.left) + 'px'; f.style.top = (from.top + from.height / 2 - sr.top) + 'px';
    stage.appendChild(f);
    requestAnimationFrame(function(){ requestAnimationFrame(function(){ f.style.left = slot[0] + '%'; f.style.top = (slot[1] + 4) + '%'; }); });
    setTimeout(function(){ f.style.opacity = '0'; setTimeout(function(){ f.remove(); }, 400); }, 1000);
  }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    var v = ta.value.replace(/\s+/g, ' ').trim();
    if (v.length < 3 || v.length > MAXLEN) return say('len');
    if (/(https?:\/\/|www\.|t\.me|@\w{3,})/i.test(v)) return say('bad');
    var last = +get('bm_archa_last') || 0;
    if (Date.now() - last < 864e5) return say('lim');
    var cid = get('bm_cid'); if (!cid){ cid = Math.random().toString(36).slice(2) + Date.now().toString(36); put('bm_cid', cid); }
    btn.disabled = true; btn.textContent = t('send'); msg.textContent = ''; msg.dataset.k = '';
    fetch(API, { method:'POST', headers:{ 'Content-Type':'text/plain' }, body:JSON.stringify({ t:v, c:cid, lang:lang(), hp:form.website.value }) })
      .then(function(r){ return r.json().catch(function(){ return {}; }).then(function(j){ return { s:r.status, j:j }; }); })
      .then(function(res){
        var j = res.j || {};
        if (j.ok){
          put('bm_archa_last', String(Date.now()));
          mine = { id:j.id, t:v, at:Date.now() }; put('bm_archa_mine', JSON.stringify(mine));
          if (typeof j.count === 'number'){ count = j.count; showCount(); }
          ta.value = ''; $('.az-n').textContent = '0/' + MAXLEN; say('ok', 1); fly(); setTimeout(draw, 700);
          try { fetch('https://bankchi.pythonanywhere.com/api/hit', { method:'POST', body:JSON.stringify({ t:'ev', e:'archa:add' }), mode:'no-cors', keepalive:true }); } catch(_){}
        } else if (j.err === 'limit'){ put('bm_archa_last', String(Date.now() - 864e5 + (j.wait || 0) * 1000)); say('lim'); }
        else if (j.err === 'bad') say('bad');
        else if (j.err === 'len') say('len');
        else say('err');
      }).catch(function(){ say('err'); })
      .then(function(){ btn.disabled = false; btn.textContent = t('btn'); });
  });

  document.addEventListener('click', function(e){ if (e.target.closest && e.target.closest('[data-lang]')) setTimeout(texts, 0); });
  texts();
  // Тилакларни бўлим кўринишига яқинлашганда юклаймиз (саҳифа тез очилсин)
  if ('IntersectionObserver' in window){ var io = new IntersectionObserver(function(en){ if (en[0].isIntersecting){ io.disconnect(); load(); } }, { rootMargin:'400px' }); io.observe(sec); } else load();
})();
