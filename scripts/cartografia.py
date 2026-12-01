import json, math, heapq, sys, datetime, collections, pathlib
import osmium

S,W,N,E=44.560,10.780,44.745,11.015
R=6371000

def length(a,b):
    dy=math.radians(b[1]-a[1]); dx=math.radians(b[0]-a[0])*math.cos(math.radians((a[1]+b[1])/2))
    return math.hypot(dx,dy)*R

def inside(p): return W<=p[0]<=E and S<=p[1]<=N

def midpoint(coords):
    if not coords: return None
    if len(coords)==1: return coords[0]
    ds=[length(a,b) for a,b in zip(coords,coords[1:])]; target=sum(ds)/2
    for a,b,d in zip(coords,coords[1:],ds):
        if target<=d:
            t=target/d if d else 0; return [round(a[0]+t*(b[0]-a[0]),6),round(a[1]+t*(b[1]-a[1]),6)]
        target-=d
    return coords[-1]

def walkable(t):
    h=t.get('highway',''); foot=t.get('foot',''); access=t.get('access','')
    if foot in ('no','private','use_sidepath') or t.get('construction') or t.get('area')=='yes': return False
    if foot in ('yes','designated','permissive'): return h not in ('construction','proposed')
    if access in ('no','private','customers','delivery','agricultural','forestry'): return False
    return h in {'trunk','primary','secondary','tertiary','unclassified','residential','living_street','service','pedestrian','track','footway','path','steps','cycleway','road','primary_link','secondary_link','tertiary_link'} and h!='trunk'

class Extract(osmium.SimpleHandler):
    def __init__(self):
        super().__init__(); self.features=[]; self.coords={}; self.edges={}; self.named=collections.defaultdict(list); self.addresses=set(); self.barriers=set()
    def address(self,t,p):
        street=t.get('addr:street') or t.get('addr:place'); no=t.get('addr:housenumber')
        if street and no and inside(p): self.addresses.add((street,no,*p))
    def node(self,n):
        if not n.location.valid(): return
        p=(round(n.location.lon,6),round(n.location.lat,6)); t=dict(n.tags)
        self.address(t,p)
        if t.get('foot') in ('no','private') or (t.get('barrier') in ('wall','fence','hedge','block','gate','lift_gate') and t.get('access') in ('no','private') and t.get('foot') not in ('yes','designated','permissive')): self.barriers.add(n.id)
    def way(self,w):
        t=dict(w.tags); ns=[]
        for n in w.nodes:
            if not n.location.valid(): return
            ns.append((n.ref,(round(n.location.lon,6),round(n.location.lat,6))))
        if len(ns)<2 or not any(inside(p) for _,p in ns): return
        ids=[i for i,p in ns]; cs=[p for i,p in ns]; closed=ids[0]==ids[-1] and len(ids)>=4
        if t.get('addr:housenumber'):
            p=(round(sum(c[0] for c in cs[:-1])/len(cs[:-1]),6),round(sum(c[1] for c in cs[:-1])/len(cs[:-1]),6)) if closed else midpoint(cs)
            self.address(t,p)
        kind=None
        if t.get('highway') and t['highway'] not in ('proposed','construction','raceway'): kind='road'
        elif t.get('building') and closed: kind='building'
        elif t.get('leisure') in ('park','garden','recreation_ground') and closed: kind='green'
        elif t.get('natural')=='water' or t.get('waterway'): kind='water'
        elif t.get('railway') in ('rail','light_rail','tram'): kind='rail'
        if kind:
            poly=closed and kind in ('building','green','water') and not t.get('waterway'); props={'kind':kind}
            if kind=='road': props.update(type=t['highway'],**({'name':t['name']} if t.get('name') else {}))
            self.features.append({'type':'Feature','properties':props,'geometry':{'type':'Polygon' if poly else 'LineString','coordinates':[cs] if poly else cs}})
        if kind=='road' and t.get('name'):
            self.named[t['name']].append(ns)
        if kind!='road' or not walkable(t): return
        for (a,p),(b,q) in zip(ns,ns[1:]):
            if a==b or a in self.barriers or b in self.barriers: continue
            d=length(p,q)
            if d<.01: continue
            self.coords[a]=p; self.coords[b]=q
            key=tuple(sorted((a,b))); self.edges[key]=min(d,self.edges.get(key,math.inf))

def street_center(parts):
    # Use the longest connected mapped stretch, then half its approximate diameter.
    adj=collections.defaultdict(list); coords={}
    for part in parts:
        for (a,p),(b,q) in zip(part,part[1:]):
            d=length(p,q)
            if d<=0: continue
            coords[a]=p; coords[b]=q; adj[a].append((b,d)); adj[b].append((a,d))
    if not adj: return midpoint([p for _,p in parts[0]])
    def sweep(start):
        ds={start:0}; prev={}; h=[(0,start)]
        while h:
            d,a=heapq.heappop(h)
            if d!=ds[a]: continue
            for b,w in adj[a]:
                nd=d+w
                if nd<ds.get(b,math.inf): ds[b]=nd;prev[b]=a;heapq.heappush(h,(nd,b))
        far=max(ds,key=ds.get); return far,ds,prev
    unseen=set(adj); best=(-1,None)
    while unseen:
        a,ds,_=sweep(next(iter(unseen))); unseen.difference_update(ds)
        b,dd,prev=sweep(a); path=[b]
        while path[-1]!=a: path.append(prev[path[-1]])
        if dd[b]>best[0]: best=(dd[b],midpoint([coords[k] for k in path]))
    return best[1]

def build(src,out):
    h=Extract(); h.apply_file(str(src),locations=True,idx='flex_mem')
    if len(h.features)<1000 or len(h.edges)<1000 or len(h.named)<100: raise ValueError('Estratto incompleto')
    order={'green':0,'water':1,'building':2,'rail':3,'road':4}; h.features.sort(key=lambda f:order[f['properties']['kind']]); ids={k:i for i,k in enumerate(h.coords)}
    data={'schema':2,'source':'OpenStreetMap contributors / Estratti OpenStreetMap Italia (Wikimedia Italia)','license':'ODbL 1.0 – https://www.openstreetmap.org/copyright','generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'bounds':[S,W,N,E],'map':{'type':'FeatureCollection','features':h.features},'graph':{'nodes':list(h.coords.values()),'edges':[[ids[a],ids[b],round(d,2)] for (a,b),d in h.edges.items()]},'streets':[[name,street_center(parts)] for name,parts in sorted(h.named.items())],'addresses':[list(a) for a in sorted(h.addresses)]}
    pathlib.Path(out).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8'); print(f"Cartografia: {len(h.features)} elementi; {len(h.edges)} archi; {len(h.named)} strade; {len(h.addresses)} civici")
if __name__=='__main__': build(*sys.argv[1:])
