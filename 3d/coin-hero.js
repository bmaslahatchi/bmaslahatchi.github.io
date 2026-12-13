// Бош саҳифа 3Д танга (hero)
import * as THREE from 'three';
import { RoomEnvironment } from '/assets/three/RoomEnvironment.js';
const cv=document.getElementById('coin3d'), hero=cv&&cv.closest('.hero');
let renderer;
if(cv){ try{ renderer=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true}); }catch(e){ document.documentElement.classList.add('no3d'); } }
if(renderer){
  const mob=()=>innerWidth<760, reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  renderer.setPixelRatio(Math.min(devicePixelRatio,mob()?1.6:2));
  renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.05;
  const scene=new THREE.Scene();
  scene.environment=new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(),.04).texture;
  const cam=new THREE.PerspectiveCamera(30,1,.1,100); cam.position.set(0,0,10);
  const key=new THREE.DirectionalLight(0xfff1cc,2.2); key.position.set(4,5,6); scene.add(key);
  const rim=new THREE.DirectionalLight(0x6f8cff,1.2); rim.position.set(-6,-2,-4); scene.add(rim);
  // --- танга юзи (canvas текстуралар) ---
  function face(back){
    const S=1024, c=document.createElement('canvas'); c.width=c.height=S;
    const g=c.getContext('2d'), m=S/2;
    g.fillStyle='#000'; g.fillRect(0,0,S,S);
    if(back){g.translate(S,0);g.scale(-1,1);}
    g.fillStyle='#fff'; g.strokeStyle='#fff';
    g.lineWidth=26; g.beginPath(); g.arc(m,m,486,0,7); g.stroke();       // ташқи гардиш
    g.lineWidth=6;  g.beginPath(); g.arc(m,m,400,0,7); g.stroke();
    for(let i=0;i<72;i++){const a=i/72*Math.PI*2; g.beginPath(); g.arc(m+Math.cos(a)*382,m+Math.sin(a)*382,5,0,7); g.fill();}
    // айлана ёзув
    const txt = back ? 'ЎЗБЕКИСТОН • 2027 • ЎЗБЕКИСТОН • 2027 • ' : 'BANKCHI MASLAHATCHI • BMASLAHATCHI.UZ • ';
    g.font='700 46px Inter, Arial'; g.textAlign='center'; g.textBaseline='middle';
    const n=txt.length;
    for(let i=0;i<n;i++){const a=i/n*Math.PI*2-Math.PI/2; g.save(); g.translate(m+Math.cos(a)*440,m+Math.sin(a)*440); g.rotate(a+Math.PI/2); g.fillText(txt[i],0,0); g.restore();}
    if(!back){
      g.font='800 330px "Playfair Display", Georgia, serif'; g.fillText('BM',m,m+14);
      g.font='700 52px Inter, Arial'; g.fillText('★  ★  ★',m,m+220);
    } else {
      g.font='800 300px "Playfair Display", Georgia, serif'; g.fillText('1',m,m-50);
      g.font='800 120px Inter, Arial'; g.fillText('СЎМ',m,m+150);
    }
    const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.NoColorSpace; t.anisotropy=8; t.center.set(.5,.5); t.rotation=Math.PI/2; if(back){t.wrapS=THREE.RepeatWrapping;t.repeat.set(-1,1);} return t;
  }
  function edge(){
    const c=document.createElement('canvas'); c.width=512; c.height=16;
    const g=c.getContext('2d');
    for(let x=0;x<512;x+=8){g.fillStyle='#fff';g.fillRect(x,0,4,16);g.fillStyle='#000';g.fillRect(x+4,0,4,16);}
    const t=new THREE.CanvasTexture(c); t.wrapS=THREE.RepeatWrapping; t.repeat.set(6,1); return t;
  }
  const goldBase = {color:0xE9B949, metalness:1, roughness:.28, clearcoat:.4, clearcoatRoughness:.2};
  const mats = [];
  function build(){
    const fF=face(false), fB=face(true);
    mats.forEach(m=>m.dispose()); mats.length=0;
    mats.push(new THREE.MeshPhysicalMaterial({...goldBase, bumpMap:edge(), bumpScale:3}));
    mats.push(new THREE.MeshPhysicalMaterial({...goldBase, bumpMap:fF, bumpScale:6, roughnessMap:fF}));
    mats.push(new THREE.MeshPhysicalMaterial({...goldBase, bumpMap:fB, bumpScale:6, roughnessMap:fB}));
    coin.material = mats;
  }
  const geo = new THREE.CylinderGeometry(1.6,1.6,.2,160,1);
  // пастки юзнинг UV ини ойнадек ағдарамиз (ёзув тескари чиқмасин)
  const coin = new THREE.Mesh(geo);
  const pivot = new THREE.Group(); pivot.add(coin); scene.add(pivot);
  coin.rotation.x = Math.PI/2;
  build();
  document.fonts && document.fonts.ready.then(build);

  // --- учқунлар ---
  const N=mob()?50:90, pos=new Float32Array(N*3), sp=new Float32Array(N);
  for(let i=0;i<N;i++){pos[i*3]=(Math.random()-.5)*14;pos[i*3+1]=(Math.random()-.5)*9;pos[i*3+2]=(Math.random()-.5)*6-1;sp[i]=.2+Math.random()*.6;}
  const pg=new THREE.BufferGeometry(); pg.setAttribute('position',new THREE.BufferAttribute(pos,3));
  const pt=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');const r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'rgba(255,230,160,1)');r.addColorStop(1,'rgba(255,200,80,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);})();
  const dust=new THREE.Points(pg,new THREE.PointsMaterial({size:.07,map:pt,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:.8}));
  scene.add(dust);


  let mx=0,my=0;
  addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5;},{passive:true});
  function resize(){ const w=cv.clientWidth,h=cv.clientHeight; renderer.setSize(w,h,false); cam.aspect=w/h; cam.updateProjectionMatrix(); }
  addEventListener('resize',resize); resize();
  let vis=true; new IntersectionObserver(es=>{vis=es[0].isIntersecting;},{}).observe(hero);
  const clock=new THREE.Clock(); let cp=0;
  function tick(){
    requestAnimationFrame(tick);
    const dt=Math.min(clock.getDelta(),.05), T=clock.elapsedTime;
    if(!vis) return;
    const r=hero.getBoundingClientRect(), p=Math.min(1,Math.max(0,-r.top/r.height));
    cp+=(p-cp)*(1-Math.pow(.002,dt));
    const s=(mob()?1.05:1.25)*(1-cp*.25);
    pivot.scale.setScalar(s);
    pivot.position.set(0,(reduce?0:Math.sin(T*1.2)*.08)+cp*1.2,0);
    pivot.rotation.set(.22+my*.25-cp*.5,(reduce?0:Math.sin(T*.6)*.7)+cp*Math.PI*2+mx*.4,Math.sin(T*.7)*.05);
    const a=pg.attributes.position.array;
    if(!reduce){ for(let i=0;i<N;i++){a[i*3+1]+=sp[i]*dt*.25; if(a[i*3+1]>4.5)a[i*3+1]=-4.5;} pg.attributes.position.needsUpdate=true; }
    key.position.x=4+Math.sin(T*.5)*2;
    renderer.render(scene,cam);
  }
  tick();
}
