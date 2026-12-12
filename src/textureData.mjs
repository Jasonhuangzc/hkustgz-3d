// 离线版和逐帧摄影共用资源。烘焙反射时跳过已生成的六面图，避免重复反射。
import fs from 'node:fs';
export function textureData(probes=true){
 const maps={};
 for(const name of fs.readdirSync('src/textures').sort()){
   if(!name.endsWith('.jpg')||(!probes&&name.startsWith('probe')))continue;
   maps[name.slice(0,-4)]='data:image/jpeg;base64,'+fs.readFileSync('src/textures/'+name).toString('base64');
 }
 return 'const TEXTURES='+JSON.stringify(maps)+';';
}
