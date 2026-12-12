// 在草地和铺石上按实例位置计算树下散射光遮蔽。只查询当前 4 米小格，脚下和树根不会悬浮。
import * as T from 'three';
const count=288,limit=12;
const cells=new Map();
for(const [name,x,y,z,s] of [...DATA.trees,...DATA.people]){
 const person=name.includes('行人'),shrub=name.startsWith('@矮');
 const radius=(person?.74:shrub?1.16:3.85)*s;
 for(let i=Math.floor((x-radius)/4);i<=Math.floor((x+radius)/4);i++){
   for(let j=Math.floor((-y-radius)/4);j<=Math.floor((-y+radius)/4);j++){
     const id=i+144+count*(j+144);
     const near=Math.hypot(x-4*i-2,-y-4*j-2)/radius;
     if(!cells.has(id))cells.set(id,[]);
     cells.get(id).push([x,-y,z,person?-radius:radius,near]);
   }
 }
}
const grid=new Float32Array(count*count*limit*4);
for(const [id,items] of cells){
 if(id<0||id>=count*count)continue;
 items.sort((a,b)=>a[4]-b[4]).slice(0,limit).forEach((r,i)=>grid.set(r.slice(0,4),4*(id*limit+i)));
}
const table=new T.DataTexture(grid,count*limit,count,T.RGBAFormat,T.FloatType);
table.needsUpdate=true;
export const contactTable={value:table};
export const contactCode=`
uniform sampler2D occluders;
float contact(vec3 p){
 ivec2 cell=ivec2(floor(p.xz*.25))+ivec2(144);
 if(min(cell.x,cell.y)<0||max(cell.x,cell.y)>=288)return 1.;
 float light=1.;
 for(int t=0;t<12;t++){
   vec4 obj=texelFetch(occluders,ivec2(cell.x*12+t,cell.y),0);
   if(obj.w==.0)break;
   vec3 d=p-obj.xzy;d.y*=1.55;
   float r2=dot(d,d)/(obj.w*obj.w);
   if(r2>=1.)continue;
   float softness=(1.-r2)*(1.-r2);
   float value=obj.w<.0?.39*softness:.195*softness+.46*exp(-24.*r2);
   light*=1.-value;
 }
 return max(.34,light);
}`;
