// Upload a photo from the device and put it on every advertising screen.
// The photo is decoded and drawn locally into the existing texture sheets;
// it is never uploaded to a server, and refreshing the page restores the
// original (procedurally generated) advertisements.
const photoState={active:false,regions:null,films:null,dusk:null};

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
function photoTargets(){
 const targets=[];
 // Large posters in the main atlas, the column screens in the screen sheet
 // and the small posters in the type sheet.
 for(const name of ['bloom','neon','sky','pink'])
  if(ads[name])targets.push({canvas:atlas,ctx:art,map:paper,rect:regionRect(ads[name],4096,0)});
 for(const name of ['magnet','mint','tea'])
  if(ads[name])targets.push({canvas:screenSheet,ctx:screenArt,map:screenMap,rect:regionRect(ads[name],2048,4)});
 for(const name of ['lime','herb'])
  if(ads[name])targets.push({canvas:typeSheet,ctx:typeArt(),map:typeMap,rect:regionRect(ads[name],2048,2)});
 return targets
}
function typeArt(){return typeSheet.getContext('2d')}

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
function photoUI(){
 for(const id of ['photoBtn','photoKey']){
  const b=$(id);if(b)b.textContent=photoState.active?'换一张照片':'上传照片上大屏'
 }
 for(const id of ['photoRestore','photoRestoreKey']){
  const b=$(id);if(b)b.hidden=!photoState.active
 }
}

async function applyPhoto(file){
 if(!file||!/^image\//.test(file.type)){photoMessage('请选择一张图片');return}
 let img;
 try{img=await decodePhoto(file)}
 catch(e){photoMessage('这张照片读不出来，换一张试试');return}
 // Let the bundled screen images finish applying first, so the snapshot
 // taken below really is the original advertising artwork.
 await Promise.allSettled([...document.images].map(i=>i.decode?i.decode():Promise.resolve()));
 await new Promise(r=>setTimeout(r,60));
 if(!photoState.regions){
  photoState.regions=photoTargets().map(t=>({...t,snap:snapshotRegion(t.canvas,t.rect)}));
  photoState.films=ledFilms.map(f=>{
   const snap=document.createElement('canvas');
   snap.width=f.film.width;snap.height=f.film.height;
   snap.getContext('2d').drawImage(f.film,0,0);
   return {...f,snap}
  });
  const duskCanvas=basic.uniforms.secondAd.value.image;
  const duskSnap=document.createElement('canvas');
  duskSnap.width=duskCanvas.width;duskSnap.height=duskCanvas.height;
  duskSnap.getContext('2d').drawImage(duskCanvas,0,0);
  photoState.dusk={canvas:duskCanvas,snap:duskSnap}
 }
 photoLock=true;
 for(const t of photoState.regions){
  coverDraw(t.ctx,img,t.rect.x,t.rect.y,t.rect.w,t.rect.h);
  padTile(t.ctx,t.canvas,t.rect.x,t.rect.y,t.rect.w,t.rect.h);
  t.map.needsUpdate=true
 }
 for(const f of photoState.films){
  for(let k=0;k<f.count;k++)coverDraw(f.g,img,0,400*k,480,400);
  f.sampler.needsUpdate=true
 }
 if(photoState.dusk){
  const c=photoState.dusk.canvas;
  coverDraw(c.getContext('2d'),img,0,0,c.width,c.height);
  basic.uniforms.secondAd.value.needsUpdate=true
 }
 photoState.active=true;photoUI();
 if(!player.live)draw(player.t||0);
 photoMessage('照片已上大屏 · 只在本页显示，不上传服务器')
}

function restoreAds(){
 if(!photoState.active)return;
 for(const t of photoState.regions){
  t.ctx.drawImage(t.snap,t.rect.x-6,t.rect.y-6);
  t.map.needsUpdate=true
 }
 for(const f of photoState.films){
  f.g.drawImage(f.snap,0,0);f.sampler.needsUpdate=true
 }
 if(photoState.dusk){
  photoState.dusk.canvas.getContext('2d').drawImage(photoState.dusk.snap,0,0);
  basic.uniforms.secondAd.value.needsUpdate=true
 }
 photoLock=false;photoState.active=false;photoUI();
 if(!player.live)draw(player.t||0);
 photoMessage('已恢复原来的广告')
}

function initPhotoUpload(){
 const input=$('photoFile');if(!input)return;
 const pick=()=>input.click();
 for(const id of ['photoBtn','photoKey']){const b=$(id);if(b)b.onclick=pick}
 for(const id of ['photoRestore','photoRestoreKey']){const b=$(id);if(b)b.onclick=restoreAds}
 input.addEventListener('change',()=>{
  applyPhoto(input.files&&input.files[0]);
  input.value=''
 });
 addEventListener('dragover',e=>e.preventDefault());
 addEventListener('drop',e=>{
  e.preventDefault();
  const file=e.dataTransfer&&e.dataTransfer.files&&e.dataTransfer.files[0];
  if(file)applyPhoto(file)
 });
 // Lock the page against pull-to-refresh and rubber-band scrolling.
 // Joystick and look-around use pointer events, which are unaffected.
 document.addEventListener('touchmove',e=>e.preventDefault(),{passive:false});
 document.addEventListener('gesturestart',e=>e.preventDefault());
 photoUI()
}
initPhotoUpload();
