// 每个文件独立重试。浏览器缓存未变动的文件，几何解压在后台线程完成。
import {gunzipSync} from 'fflate';
const stage=document.getElementById('stage');
const specs=CAMPUS_FILES;
// 只在连接停滞时重试。对慢速移动网络，下载大于 26 秒也能保留已接收的字节。
const progress=new Map();
let percent=-1;
function received(url,bytes){
 progress.set(url,Math.max(progress.get(url)||0,bytes));
 const sum=Array.from(progress.values()).reduce((a,b)=>a+b,0);
 const next=Math.min(95,Math.floor(95*sum/specs.size));
 if(next!==percent){
   percent=next;
   if(!document.querySelector('#cover.still'))stage.textContent='正在载入三维校园　'+percent+'%';
 }
 window.lastCampusPacket=performance.now();
}
const read=async url=>{
 for(let attempt=0;attempt<2;attempt++){
   const abort=new AbortController();
   let timer;
   const watch=()=>{clearTimeout(timer);timer=setTimeout(()=>abort.abort(),42000)};
   try{
     watch();
     const response=await fetch(url,{signal:abort.signal,cache:attempt?'reload':'default'});
     if(!response.ok)throw Error(url+' '+response.status);
     if(!response.body?.getReader){
       clearTimeout(timer);
       const file=await response.arrayBuffer();received(url,file.byteLength);return file;
     }
     const reader=response.body.getReader(), chunks=[];
     let size=0;
     while(true){
       watch();
       const {done,value}=await reader.read();
       if(done)break;
       chunks.push(value);size+=value.byteLength;received(url,size);
     }
     const bytes=new Uint8Array(size);
     let pos=0;
     for(const chunk of chunks){bytes.set(chunk,pos);pos+=chunk.byteLength}
     return bytes.buffer;
   }catch(err){if(attempt)throw err}
   finally{clearTimeout(timer)}
 }
};
function unpack(parts,data){
 const bytes=new Uint8Array(parts.reduce((s,p)=>s+p.byteLength,0));
 let n=0;
 for(const part of parts){bytes.set(new Uint8Array(part),n);n+=part.byteLength}
 const raw=gunzipSync(bytes);
 return RESTORE_BYTES(raw.buffer,data);
}
async function decode(parts,data){
 if(!window.Worker||!window.DecompressionStream)return unpack(parts,data);
 const source="onmessage=async({data:[parts,meta]})=>{try{const stream=new Blob(parts).stream().pipeThrough(new DecompressionStream('gzip'));const raw=await new Response(stream).arrayBuffer();const buf=("+RESTORE_BYTES.toString()+")(raw,meta);postMessage(buf,[buf])}catch{postMessage(null)}}";
 const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
 let w;
 try{
   w=new Worker(url);
   const result=await new Promise((resolve,reject)=>{
     w.onmessage=e=>resolve(e.data);w.onerror=reject;w.postMessage([parts,data]);
   });
   if(result)return result;
 }catch{}finally{w?.terminate();URL.revokeObjectURL(url)}
 return unpack(parts,data);
}
async function start(){
 const canvas=document.getElementById('scene');
 if(!canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'})){
   window.galleryFallback('此浏览器不支持三维显示，可浏览外景');return;
 }
 const dec=new TextDecoder();
 const meta=read(specs.meta).then(buf=>JSON.parse(dec.decode(buf)));
 const terrain=Promise.all([Promise.all(specs.parts.map(read)),meta]).then(([parts,[data]])=>decode(parts,data));
 const textures=read(specs.images).then(file=>{
   const buf=new Uint8Array(file),offset=buf.indexOf(10);
   const index=JSON.parse(dec.decode(buf.subarray(0,offset)));
   const result={};let pos=offset+1;
   for(const [key,len] of index){
     result[key]=URL.createObjectURL(new Blob([buf.subarray(pos,pos+len)],{type:'image/jpeg'}));pos+=len;
   }
   if(pos!==buf.byteLength)throw Error('材质文件不完整');
   return result;
 });
 const [[DATA,VIEWS],RAW,TEXTURES]=await Promise.all([meta,terrain,textures]);
 stage.textContent='正在绘制建筑与水面';
 await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
 addEventListener('campus-ready',()=>Object.values(TEXTURES).forEach(url=>URL.revokeObjectURL(url)),{once:true});
 // 把场景数据传给已打包的查看器，避免动态执行下载的代码。
 START_VIEWER(DATA,VIEWS,RAW,TEXTURES);
}
start().catch(e=>{console.error(e);window.galleryFallback()});
