'use strict';
// All routing and geocoding are local; no location is transmitted by this module.
const Routing=(()=>{
 const rad=Math.PI/180,R=6371000;
 function distance(a,b){const x=(b[0]-a[0])*rad*Math.cos((a[1]+b[1])*rad/2),y=(b[1]-a[1])*rad;return R*Math.hypot(x,y)}
 function direction(a,b){const d=(b[0]-a[0])*rad, p=a[1]*rad,q=b[1]*rad;const br=(Math.atan2(Math.sin(d)*Math.cos(q),Math.cos(p)*Math.sin(q)-Math.sin(p)*Math.cos(q)*Math.cos(d))/rad+360)%360;return ['Nord','Nord-est','Est','Sud-est','Sud','Sud-ovest','Ovest','Nord-ovest'][Math.round(br/45)%8]}
 function normalize(s){return String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[’']/g,' ').replace(/[^a-z0-9]+/g,' ').trim().replace(/\s+/g,' ')}
 function civic(s){return normalize(s).replace(/\s/g,'')}
 function streetKey(s){return normalize(s).replace(/^(via|viale|piazza|piazzale|piazzola|corso|strada|largo|vicolo|traversa|borgo)\s+/,'')}
 function geocode(input,data){let q=normalize(input.replace(/,?\s*modena\s*$/i,''));const match=(data.streets||[]).some(x=>normalize(x[0])===q)?null:q.match(/^(.*?)\s+(\d+\s*(?:[a-z]|bis|ter)?)$/);const name=match?match[1]:q,no=match?civic(match[2]):null;
  const all=data.streets||[];let found=all.filter(x=>normalize(x[0])===name);if(!found.length)found=all.filter(x=>streetKey(x[0])===streetKey(name));if(!found.length&&name.length>=3)found=all.filter(x=>normalize(x[0]).includes(name)||streetKey(x[0]).includes(streetKey(name)));
  if(no){const exact=(data.addresses||[]).filter(a=>civic(a[1])===no&&(normalize(a[0])===name||streetKey(a[0])===streetKey(name)||found.some(s=>normalize(s[0])===normalize(a[0]))));if(exact.length){const unique=[];for(const a of exact){const p=[a[2],a[3]];if(!unique.some(x=>x.label===`${a[0]} ${a[1]}`&&distance(x.coord,p)<30))unique.push({label:`${a[0]} ${a[1]}`,coord:p});}return {choices:unique,missing:false};}}
  return {choices:found.filter(x=>x[1]).slice(0,20).map(x=>({label:x[0]+' · centro strada',coord:x[1]})),missing:!!no};
 }
 class Heap{constructor(){this.a=[]}push(x){let a=this.a,i=a.length;a.push(x);while(i){let p=(i-1)>>1;if(a[p][0]<=x[0])break;a[i]=a[p];i=p}a[i]=x}pop(){const a=this.a,r=a[0],x=a.pop();if(a.length){let i=0;while(i*2+1<a.length){let c=i*2+1;if(c+1<a.length&&a[c+1][0]<a[c][0])c++;if(a[c][0]>=x[0])break;a[i]=a[c];i=c}a[i]=x}return r}get size(){return this.a.length}}
 function make(graph){const nodes=graph.nodes,edges=graph.edges,adj=Array.from({length:nodes.length},()=>[]);for(const [a,b,w] of edges){adj[a].push([b,w]);adj[b].push([a,w])}
  function snap(p){let best=null,dd=Infinity;const scale=Math.cos(p[1]*rad);for(let i=0;i<edges.length;i++){const [a,b,w]=edges[i],u=nodes[a],v=nodes[b];const ax=(u[0]-p[0])*scale,ay=u[1]-p[1],bx=(v[0]-p[0])*scale,by=v[1]-p[1],dx=bx-ax,dy=by-ay;const t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));const z=(ax+t*dx)**2+(ay+t*dy)**2;if(z<dd){dd=z;best={i,a,b,w,t,offset:Math.sqrt(z)*rad*R}}}return best&&best.offset<=150?best:null}
  function rank(origin,stations){const src=snap(origin);if(!src)return [];const ds=new Float64Array(nodes.length);ds.fill(Infinity);const heap=new Heap();function add(a,d){if(d<ds[a]){ds[a]=d;heap.push([d,a])}}add(src.a,src.offset+src.t*src.w);add(src.b,src.offset+(1-src.t)*src.w);while(heap.size){const [d,a]=heap.pop();if(d!==ds[a])continue;for(const [b,w] of adj[a])add(b,d+w)}return stations.flatMap(({p,s})=>{if(!s)return [];let d=Math.min(ds[s.a]+s.t*s.w,ds[s.b]+(1-s.t)*s.w)+s.offset;if(src.i===s.i)d=Math.min(d,src.offset+Math.abs(src.t-s.t)*s.w+s.offset);return Number.isFinite(d)?[{p,d,dir:direction(origin,[p.lon,p.lat])}]:[]}).sort((a,b)=>a.d-b.d).slice(0,3)}
  return {prepare:points=>points.map(p=>({p,s:snap([p.lon,p.lat])})),rank};
 }
 return {distance,direction,geocode,make};
})();
if(typeof module!=='undefined')module.exports=Routing;
