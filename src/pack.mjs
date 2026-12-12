import {compressGeometry,restoreCampus} from './codec.mjs';
import {textureData} from './textureData.mjs';
import {build} from 'esbuild';
import fs from 'node:fs';
let text=f=>fs.readFileSync(f,'utf8');
let app=await build({entryPoints:['src/viewer.js'],bundle:true,minify:true,write:false,format:'iife',legalComments:'inline',target:'es2020'});
const packed=compressGeometry(fs.readFileSync('build/campus.bin'),JSON.parse(text('build/campus.json')));
fs.writeFileSync('build/campus.packed',packed);
let payload='const RESTORE='+restoreCampus.toString()+';'+textureData()+'const DATA='+text('build/campus.json')+',VIEWS='+text('src/views.json')+',ASSET="'+packed.toString('base64')+'";';
const credits=[
  '原创模型 © 2026 Jasonhuangzc · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/',
  'https://jasonhuangzc.github.io/hkustgz-3d/',
  '开放素材 · Poly Haven · https://polyhaven.com/license · MakeHuman · https://creativecommons.org/publicdomain/zero/1.0/',
  text('LICENSE'),
  ...['three','fflate'].map(name=>text('node_modules/'+name+'/LICENSE'))
].join('\n');
const script='/*!\n'+credits+'\n*/\n'+payload+app.outputFiles[0].text.replaceAll('</script','<\\/script');
const poster=fs.readFileSync('src/cover.jpg').toString('base64');
const page=text('src/index.html').replace('<!--首屏预览-->', '<style>#cover{--poster:url("data:image/jpeg;base64,'+poster+'")}</style>');
fs.writeFileSync('作品/港科广三维校园.html',page.replace('/*APP*/',()=>script));
