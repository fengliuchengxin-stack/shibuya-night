// Upload photos from the device and put each one on a chosen billboard
// group (or on every group at once). Photos are decoded and drawn locally
// into the existing texture sheets; they are never uploaded to a server,
// and refreshing the page restores the original advertisements.
const photoGroups=[
 {id:'all',name:'全部广告牌',hint:'一张照片铺满所有大屏'},
 {id:'main',name:'主海报大屏',hint:'路口最醒目的大海报'},
 {id:'column',name:'圆柱屏',hint:'大楼转角的竖长屏'},
 {id:'east',name:'东侧 LED',hint:'东侧滚动播放的 LED 屏'},
 {id:'west',name:'西侧 LED',hint:'西侧滚动播放的 LED 屏'},
 {id:'dusk',name:'黄昏屏',hint:'定时切换的黄昏画面屏'},
 {id:'small',name:'小海报',hint:'街边小尺寸海报'}
];
const photoState={pending:'all',groups:{}};
for(const g of photoGroups)if(g.id!=='all')photoState.groups[g.id]={active:false,snap:null};

function coverDraw(g,img,x,y,w,h){
 const scale=Math.max(w/img.width,h/img.height);
 const sw=w/scale,sh=h/scale,sx=(img.width-sw)/2,sy=(img.height-sh)/2;
 g.drawImage(img,sx,sy,sw,sh,x,y,w,h)
}
function regionRect(region,sheet,offset){
 return {x:(region[0]-offset)*sheet,y:(1-region[3])*sheet,
         w:(region[2]-region[0])*sheet,h:(region[3]-region[1])*sheet}
}
function snapshotRegion(canvas,rect){
 const snap=document.createElement('canvas');
 snap.width=Math.ceil(rect.w)+12;snap.height=Math.ceil(rect.h)+12;
 snap.getContext('2d').drawImage(canvas,rect.x-6,rect.y-6,snap.width,snap.height,0,0,snap.width,snap.height);
 return snap
}
function typeArt(){return typeSheet.getContext('2d')}

// The drawable targets behind one billboard group.
function groupTargets(id){
 if(id==='main')return ['bloom','neon','sky','pink'].filter(n=>ads[n])
  .map(n=>({kind:'region',canvas:atlas,ctx:art,map:paper,rect:regionRect(ads[n],4096,0)}));
 if(id==='column')return ['magnet','mint','tea'].filter(n=>ads[n])
  .map(n=>({kind:'region',canvas:screenSheet,ctx:screenArt,map:screenMap,rect:regionRect(ads[n],2048,4)}));
 if(id==='small')return ['lime','herb'].filter(n=>ads[n])
  .map(n=>({kind:'region',canvas:typeSheet,ctx:typeArt(),map:typeMap,rect:regionRect(ads[n],2048,2)}));
 if(id==='east'||id==='west')
  return ledFilms.filter(f=>f.east===(id==='east')).map(f=>({kind:'film',...f}));
 if(id==='dusk'){
  const canvas=basic.uniforms.secondAd.value.image;
  return [{kind:'dusk',canvas,ctx:canvas.getContext('2d')}]
 }
 return []
}
function snapshotTargets(targets){
 return targets.map(t=>{
  if(t.kind==='region')return {...t,snap:snapshotRegion(t.canvas,t.rect)};
  const snap=document.createElement('canvas');
  snap.width=t.kind==='film'?t.film.width:t.canvas.width;
  snap.height=t.kind==='film'?t.film.height:t.canvas.height;
  snap.getContext('2d').drawImage(t.kind==='film'?t.film:t.canvas,0,0);
  return {...t,snap}
 })
}
function drawTarget(t,img){
 if(t.kind==='region'){
  coverDraw(t.ctx,img,t.rect.x,t.rect.y,t.rect.w,t.rect.h);
  padTile(t.ctx,t.canvas,t.rect.x,t.rect.y,t.rect.w,t.rect.h);
  t.map.needsUpdate=true
 }else if(t.kind==='film'){
  for(let k=0;k<t.count;k++)coverDraw(t.g,img,0,400*k,480,400);
  t.sampler.needsUpdate=true
 }else{
  coverDraw(t.ctx,img,0,0,t.canvas.width,t.canvas.height);
  basic.uniforms.secondAd.value.needsUpdate=true
 }
}
function restoreTarget(t){
 if(t.kind==='region'){t.ctx.drawImage(t.snap,t.rect.x-6,t.rect.y-6);t.map.needsUpdate=true}
 else if(t.kind==='film'){t.g.drawImage(t.snap,0,0);t.sampler.needsUpdate=true}
 else{t.ctx.drawImage(t.snap,0,0);basic.uniforms.secondAd.value.needsUpdate=true}
}

async function decodePhoto(file){
 let bmp=null;
 try{bmp=await createImageBitmap(file,{imageOrientation:'from-image'})}
 catch(e){try{bmp=await createImageBitmap(file)}catch(e2){}}
 if(!bmp){
  bmp=await new Promise((resolve,reject)=>{
   const img=new Image(),url=URL.createObjectURL(file);
   img.onload=()=>{URL.revokeObjectURL(url);resolve(img)};
   img.onerror=()=>{URL.revokeObjectURL(url);reject(new Error('decode'))};
   img.src=url
  })
 }
 const max=1600,scale=Math.min(1,max/Math.max(bmp.width,bmp.height));
 if(scale>=1)return bmp;
 const c=document.createElement('canvas');
 c.width=Math.round(bmp.width*scale);c.height=Math.round(bmp.height*scale);
 c.getContext('2d').drawImage(bmp,0,0,c.width,c.height);
 return c
}

function photoMessage(text){
 const help=$('help');if(!help)return;
 help.textContent=text;help.style.opacity=1;
 clearTimeout(photoMessage.timer);
 photoMessage.timer=setTimeout(()=>help.style.opacity=0,3700)
}
function anyPhoto(){return Object.values(photoState.groups).some(g=>g.active)}
function groupName(id){const g=photoGroups.find(g=>g.id===id);return g?g.name:id}
function photoUI(){
 const any=anyPhoto();
 for(const id of ['photoBtn','photoKey']){
  const b=$(id);if(b)b.textContent=any?'换照片上大屏':'上传照片上大屏'
 }
 for(const id of ['photoRestore','photoRestoreKey']){
  const b=$(id);if(b)b.hidden=!any
 }
 const all=$('photoAllRestore');if(all)all.disabled=!any;
 for(const g of photoGroups){
  const st=$('photoState-'+g.id),undo=$('photoUndo-'+g.id);
  const active=g.id==='all'?any:photoState.groups[g.id].active;
  if(st){st.textContent=active?'已换照片':'原广告';st.className=active?'on':''}
  if(undo)undo.disabled=!active
 }
}
function redrawIfStill(){if(!player.live)draw(player.t||0)}

async function applyPhoto(file,targetId){
 if(!file||!/^image\//.test(file.type)){photoMessage('请选择一张图片');return}
 let img;
 try{img=await decodePhoto(file)}
 catch(e){photoMessage('这张照片读不出来，换一张试试');return}
 // Let the bundled screen images finish applying first, so snapshots
 // taken below really are the original advertising artwork.
 await Promise.allSettled([...document.images].map(i=>i.decode?i.decode():Promise.resolve()));
 await new Promise(r=>setTimeout(r,60));
 const ids=targetId==='all'?Object.keys(photoState.groups):[targetId];
 photoLock=true;
 for(const id of ids){
  const state=photoState.groups[id];
  if(!state.snap)state.snap=snapshotTargets(groupTargets(id));
  for(const t of state.snap)drawTarget(t,img);
  state.active=true
 }
 photoUI();redrawIfStill();
 photoMessage('照片已上「'+groupName(targetId)+'」· 只在本页显示，不上传服务器')
}

function restoreGroup(id){
 const ids=id==='all'?Object.keys(photoState.groups):[id];
 let changed=false;
 for(const gid of ids){
  const state=photoState.groups[gid];
  if(!state.active||!state.snap)continue;
  for(const t of state.snap)restoreTarget(t);
  state.active=false;changed=true
 }
 if(!changed)return;
 if(!anyPhoto())photoLock=false;
 photoUI();redrawIfStill();
 photoMessage(id==='all'?'已全部恢复原来的广告':'已恢复「'+groupName(id)+'」的原广告')
}

function buildPhotoPanel(){
 const list=$('photoList');if(!list||list.children.length)return;
 for(const g of photoGroups){
  const row=document.createElement('div');row.className='photoRow';
  const pick=document.createElement('button');
  pick.className='photoPick';pick.id='photoPick-'+g.id;
  pick.innerHTML='<span>'+g.name+'<small>'+g.hint+'</small></span><span id="photoState-'+g.id+'">原广告</span>';
  pick.onclick=()=>{
   photoState.pending=g.id;
   $('photoPanel').hidden=true;
   $('photoFile').click()
  };
  const undo=document.createElement('button');
  undo.className='photoUndo';undo.id='photoUndo-'+g.id;undo.textContent='恢复';
  undo.setAttribute('aria-label','恢复'+g.name+'的原广告');
  undo.onclick=()=>restoreGroup(g.id);
  row.append(pick,undo);list.append(row)
 }
}

function initPhotoUpload(){
 const input=$('photoFile');if(!input)return;
 buildPhotoPanel();
 const panel=$('photoPanel');
 const open=()=>{panel.hidden=false;photoUI()};
 for(const id of ['photoBtn','photoKey']){const b=$(id);if(b)b.onclick=open}
 for(const id of ['photoRestore','photoRestoreKey']){const b=$(id);if(b)b.onclick=()=>restoreGroup('all')}
 const close=$('photoClose');if(close)close.onclick=()=>panel.hidden=true;
 const all=$('photoAllRestore');if(all)all.onclick=()=>restoreGroup('all');
 input.addEventListener('change',()=>{
  applyPhoto(input.files&&input.files[0],photoState.pending);
  input.value=''
 });
 addEventListener('dragover',e=>e.preventDefault());
 addEventListener('drop',e=>{
  e.preventDefault();
  const file=e.dataTransfer&&e.dataTransfer.files&&e.dataTransfer.files[0];
  if(file)applyPhoto(file,'all')
 });
 // Lock the page against pull-to-refresh and rubber-band scrolling.
 // Joystick and look-around use pointer events, which are unaffected.
 panel.addEventListener('touchmove',e=>e.stopPropagation(),{passive:true});
 document.addEventListener('touchmove',e=>e.preventDefault(),{passive:false});
 document.addEventListener('gesturestart',e=>e.preventDefault());
 photoUI()
}
initPhotoUpload();
