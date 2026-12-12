import {gzipSync,gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
// 相邻坐标和索引的差值多为小整数，按字节分列后更容易压缩。

function pack(buffer, data) {
  for (const object of data.objects) for (const [,n,m,offset] of object.m) {
    const points = new Int32Array(buffer, offset, 3*n);
    const indices = new (n>=65536 ? Uint32Array : Uint16Array)(buffer, offset+12*n, m);
    for (let i=indices.length-1; i>=1; i--) indices[i] -= indices[i-1];
    for (let i=points.length-1; i>=3; i--) points[i] -= points[i-3];
    const bytes = new Uint8Array(buffer, offset, 12*n);
    const saved = bytes.slice();
    for (let i=0; i<12; i++) for (let j=0; j<n; j++) bytes[i*n+j] = saved[12*j+i];
  }
}

// 同一个解码函数用于发布前逐字节校验和浏览器还原。
export function restoreCampus(buffer, data) {
  for (const object of data.objects) for (const [,n,m,offset] of object.m) {
    const bytes = new Uint8Array(buffer, offset, 12*n);
    const saved = bytes.slice();
    for (let i=0; i<12; i++) for (let j=0; j<n; j++) bytes[12*j+i] = saved[i*n+j];
    const points = new Int32Array(buffer, offset, 3*n);
    const indices = new (n>=65536 ? Uint32Array : Uint16Array)(buffer, offset+12*n, m);
    for (let i=3; i<points.length; i++) points[i] += points[i-3];
    for (let i=1; i<indices.length; i++) indices[i] += indices[i-1];
  }
  return buffer;
}


export function compressGeometry(raw,data) {
 const encoded=Uint8Array.from(raw);
 pack(encoded.buffer,data);
 const compressed=gzipSync(encoded,{level:8});
 const decoded=Uint8Array.from(gunzipSync(compressed));
 assert.equal(Buffer.compare(raw,Buffer.from(restoreCampus(decoded.buffer,data))),0,'网格压缩校验失败');
 return compressed;
}
