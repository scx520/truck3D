import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=id=>document.getElementById(id);
const data=JSON.parse($('data').textContent);
$('data').remove();
const labels=[
 ['车架','车架总成','两根纵梁通过横梁连接，承载驾驶室、动力总成和鞍座。'],
 ['车桥悬架','车桥与悬架','前桥负责转向，双后桥承受载荷。钢板弹簧与减振器共同缓冲路面冲击。'],
 ['发动机','发动机总成','可观察缸体、增压器、滤清器及前端附件轮系。'],
 ['传动系统','变速器与传动轴','变速器调节扭矩，传动轴通过万向节把动力送到驱动桥。'],
 ['冷却模块','冷却模块','风扇引导气流穿过散热器芯体，带走冷却液中的热量。'],
 ['侧置箱体','侧置箱体与附件','燃油箱、储气筒和后处理箱沿车架两侧布置。'],
 ['牵引鞍座','牵引鞍座','鞍座锁止半挂车牵引销，并允许主车和挂车相对转动。'],
 ['车轮','车轮总成','前轴采用单胎，后两轴采用双胎。可对比前后轮辋及轮毂。'],
 ['驾驶室','驾驶室总成','高顶驾驶室包含风挡、门板、导流件和基础内饰。'],
 ['外后视镜','外后视镜组件','上下分区镜面与辅助镜共同拓展驾驶视野。'],
 ['前围格栅','前围与进气格栅','双层蜂窝进气格栅位于冷却模块前方。'],
 ['保险杠灯组','保险杠与灯组','前保险杠集成分层灯组、雾灯、辅助进气口与登车踏板。']
];
let frame=0,playing=false,part=0,live=false,render3d,building,job=0,start=0,shown=-1;
const pad=n=>String(n).padStart(2,'0');
const pages=['explode','whole','power','rear','orbit'];
const keyframes=[0,...labels.map((_,i)=>Math.ceil((40+i*27+(i===9?3:0))*156/389))];
keyframes[12]=156;
function tab(id){pages.forEach(p=>$(p).classList.toggle('on',id===p))}
function caption(tag,title,copy){
 $('tag').textContent=tag;$('title').textContent=title;$('copy').textContent=copy;
}
function status(n){
 $('num').textContent=pad(n);$('progress').value=frame;
 $('progress').style.setProperty('--p',frame/1.56+'%');
 const k=part||((playing||frame>0&&frame<156)?n:0);
 if(k!==shown){
  shown=k;
  Array.from($('parts').children).forEach((el,i)=>el.classList.toggle('active',i+1===k));
  if(k&&$('parts').scrollWidth>$('parts').clientWidth)$('parts').children[k-1].scrollIntoView({block:'nearest',inline:'nearest'});
 }
 $('prev').disabled=frame===0;$('next').disabled=frame===156;
}
function stop(){
 playing=false;$('sym').setAttribute('d','M4 2 L18 10 4 18Z');
 $('action').textContent=frame===156?'重播装配':frame?'继续装配':'播放装配';
}
function picture(url){$('still').src='data:image/webp;base64,'+url}
function draw(f){
 frame=Math.round(T.MathUtils.clamp(f,0,156));
 const n=keyframes.findIndex(end=>frame<=end);
 if(live){render3d.show(frame,part)}
 else {picture(frame===0?data.shots[0]:frame===156?data.shots[1]:data.frames[frame]);}
 status(n);
 tab(live?'orbit':frame===156?'whole':'explode');
 if(part) caption('HOWO   /   '+pad(part)+'  —  12',labels[part-1][1],labels[part-1][2]);
 else if(frame===0||frame===156)caption('HOWO   /   TRACTOR','三轴牵引车',frame===156?'整车展示':'十二总成拆解');
 else caption('ASSEMBLY   /   '+pad(n)+'  —  12',labels[n-1][1],'分步装配');
}
function controls(){
 $('stage').classList.toggle('live',live);$('back').hidden=!part;
 $('tools').hidden=$('hint').hidden=!live;
 $('hint').textContent=part?'拖动旋转　·　滚轮缩放':'拖动旋转　·　滚轮缩放　·　点选部件';
}
function hideBusy(){job++;$('busy').hidden=true}
function photo(i){
 hideBusy();part=0;live=false;controls();stop();draw(i===1||i===3?156:0);stop();
 $('blur').style.backgroundImage='url(data:image/webp;base64,'+data.blurs[i]+')';
 if(i>1){tab(pages[i]);picture(data.shots[i]);caption('HOWO   /   DETAIL',i===2?'动力系统':'后桥与鞍座','')}
}
function seek(f){
 hideBusy();part=0;controls();stop();draw(f);stop();
}
function tick(){
 if(!playing)return;
 const f=Math.min(156,Math.floor((performance.now()-start)*.012));
 if(f!==frame)draw(f);
 if(f>=156){stop();status(12);return}
 requestAnimationFrame(tick);
}
$('play').onclick=()=>{
 if(playing){stop();return}
 seek(frame===156?0:frame);
 playing=true;start=performance.now()-frame/.012;$('sym').setAttribute('d','M4 2H8V18H4ZM12 2H16V18H12Z');$('action').textContent='暂停装配';
 tick();
};
$('progress').oninput=e=>seek(Number(e.target.value));
$('prev').onclick=()=>seek(keyframes.filter(v=>v<frame).pop()??0);
$('next').onclick=()=>seek(keyframes.find(v=>v>frame)??156);
$('reset').onclick=()=>{seek(0);if(live)render3d.fit()};
$('back').onclick=()=>seek(frame);
pages.slice(0,4).forEach((id,i)=>$(id).onclick=()=>photo(i));
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
$('orbit').onclick=()=>open3d(0);
labels.forEach(([short,long],i)=>{
 const btn=document.createElement('button');btn.title='单独查看'+long;
 btn.innerHTML='<i>'+pad(i+1)+'</i>'+short;
 btn.onclick=()=>open3d(i+1);
 $('parts').append(btn);
});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&part)seek(frame);
 if(e.code==='Space'&&e.target===document.body){e.preventDefault();$('play').click()}
});
async function open3d(id){
 const ticket=++job;stop();
 $('busy').hidden=false;$('busy').textContent='正在加载三维模型…';
 try{
  if(!building)building=setup();
  render3d=await building;
  if(job!==ticket)return;
  part=id;live=true;controls();draw(frame);render3d.fit();$('busy').hidden=true;
 }catch(e){
  console.error(e);building=null;
  if(ticket!==job)return;
  photo(0);$('busy').hidden=false;$('busy').textContent='三维模式需要 WebGL 2，请启用硬件加速。仍可播放装配。';
 }
}
async function setup(){
 const raw=Uint8Array.from(atob(data.model),c=>c.charCodeAt(0));
 const buf=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const gltf=await new GLTFLoader().parseAsync(buf,'');
 const root=gltf.scene;
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'});
 const canvas=renderer.domElement;$('screen').replaceChildren(canvas);
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(22,1,.01,220);
 const env=new T.PMREMGenerator(renderer),room=new RoomEnvironment();
 scene.environment=env.fromScene(room,.035).texture;room.dispose();env.dispose();scene.environmentIntensity=.56;
 scene.add(root,new T.HemisphereLight(0xcad9ef,0x837f81,.41));
 for(const [pos,color,power] of [[[-3,6,4],0xfff7f0,2.04],[[4,5,-2],0xbccfff,2.4],[[-6,2,-6],0xffecdc,1.09]]){
   const sun=new T.DirectionalLight(color,power);sun.position.set(...pos);scene.add(sun);
 }
 const mixer=new T.AnimationMixer(root),clip=gltf.animations[0],act=mixer.clipAction(clip);
 act.setLoop(T.LoopOnce,1);act.clampWhenFinished=true;act.play();
 root.traverse(o=>{
   if(o.isMesh&&o.material.transmission>0){
     const glass=o.material;glass.transmission=0;glass.transparent=true;glass.depthWrite=false;
     glass.opacity=glass.name.startsWith('G01')?.65:.25;glass.color.setHex(0x273938);glass.roughness=.145;
   }
 });
 const ctrl=new OrbitControls(camera,canvas);ctrl.enablePan=false;ctrl.maxPolarAngle=Math.PI*.95;ctrl.minDistance=.24;ctrl.maxDistance=90;
 // Soft contact shadows under the chassis and the six wheel positions.
 const pad=document.createElement('canvas');pad.width=pad.height=128;
 const ctx=pad.getContext('2d'),falloff=ctx.createRadialGradient(64,64,0,64,64,64);
 falloff.addColorStop(0,'#000d');falloff.addColorStop(.42,'#0007');falloff.addColorStop(1,'#0000');
 ctx.fillStyle=falloff;ctx.fillRect(0,0,128,128);
 const map=new T.CanvasTexture(pad),shadows=new T.Group();scene.add(shadows);
 function contact(x,z,w,h,opacity,anchor){
   const plane=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,opacity,depthWrite:false}));
   plane.rotation.x=-Math.PI/2;plane.position.set(x,.001,z);plane.userData={anchor,x,z};shadows.add(plane);
 }
 contact(0,-3.53,4.3,9.2,.64);
 const wheels=root.children.filter(g=>g.userData.assembly===8);
 for(const side of [-1,1]){
    contact(side*1.04,-1.51,1.42,2.1,.98,wheels[0]);
    for(const y of [4.86,6.21])contact(side*.9,-y,1.86,2.2,.98,wheels[side===-1?1:2]);
 }
 const bounds=new T.Box3();let targetId=-1,dirty=false;
 const invalidate=()=>{
   if(!live||dirty)return;
   dirty=true;requestAnimationFrame(()=>{dirty=false;if(live)renderer.render(scene,camera)});
 };
 ctrl.addEventListener('change',invalidate);
 function fit(){
   const w=$('stage').clientWidth,h=$('stage').clientHeight;
   camera.clearViewOffset();camera.aspect=w/h;
   const shift=part&&w>700 ? .088 : 0;
   if(shift)camera.setViewOffset(w,h,-shift*w,0,w,h);
   camera.updateProjectionMatrix();
   renderer.setPixelRatio(Math.min(1.45,devicePixelRatio,Math.sqrt(2280000/w/h)));
   renderer.setSize(w,h,false);
   const target=new T.Vector3();
   const full=frame===156;
   const axis=new T.Vector3(-9,3.2,6.8);
   if(part){
     bounds.makeEmpty();
     root.children.filter(g=>g.visible).forEach(g=>bounds.expandByObject(g,true));
     bounds.getCenter(target);
     if([11,12,5,10].includes(part))axis.set(-3.4,1.98,9);
     if([1,2,4,7,8].includes(part))axis.set(-8,5.35,4.8);
   }else target.set(0,full?1.76:2.705,full?-3.32:-2.06);
   camera.position.copy(target).addScaledVector(axis.normalize(),20);camera.lookAt(target);
   const right=new T.Vector3(1,0,0).applyQuaternion(camera.quaternion);
   const up=new T.Vector3(0,1,0).applyQuaternion(camera.quaternion);
   let distance=0;
   if(part){
    const half=Math.tan(camera.fov*Math.PI/360);
    const v=new T.Vector3();
    for(let i=0;i<8;i++){
      v.set(i&1?bounds.min.x:bounds.max.x,i&2?bounds.min.y:bounds.max.y,i&4?bounds.min.z:bounds.max.z).sub(target);
      distance=Math.max(distance,v.dot(axis)+1.22*Math.max(Math.abs(v.dot(right))/(camera.aspect*(1-2*shift)),Math.abs(v.dot(up)))/half);
    }
   }else distance=full?Math.max(15.6,26/camera.aspect):Math.max(22.5,36.8/camera.aspect);
   camera.position.copy(target).addScaledVector(axis,distance);
   ctrl.target.copy(target);ctrl.update();invalidate();
 }
 function show(f,id){
   act.reset().play();mixer.setTime(clip.duration*(id?1:f/156));
   root.children.forEach(g=>{g.visible=!id||g.userData.assembly===id});
   shadows.visible=!id;
   for(const p of shadows.children){
     const {anchor,x,z}=p.userData;
     if(anchor)p.position.set(x,.001+anchor.position.y*.2,z+anchor.position.z);
   }
   const key=id||((f===156)?-2:0);if(key!==targetId){targetId=key;fit()}
   invalidate();
 }
 addEventListener('resize',()=>{if(live)fit()});
 $('home').onclick=fit;
 for(const [id,k] of [['plus',.8],['minus',1.25]])$(id).onclick=()=>{
    camera.position.sub(ctrl.target).multiplyScalar(k).add(ctrl.target);ctrl.update();invalidate();
 };
 const ray=new T.Raycaster();let down;
 canvas.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);
 canvas.addEventListener('pointerup',e=>{
  if(part||!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return;
  const r=canvas.getBoundingClientRect();
  ray.setFromCamera(new T.Vector2((e.clientX-r.left)*2/r.width-1,1-(e.clientY-r.top)*2/r.height),camera);
  let node=ray.intersectObject(root,true)[0]?.object;
  while(node&&!node.userData.assembly)node=node.parent;
  if(node)open3d(node.userData.assembly);
 });
 return {show,fit};
}
photo(0);
