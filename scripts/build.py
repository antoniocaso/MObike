import json, pathlib, shutil, urllib.request, urllib.parse, xml.etree.ElementTree as ET, time, hashlib, datetime, re, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]; SITE=ROOT/'site'; DIST=ROOT/'dist'; STATE=ROOT/'.mobike-cache'; STATE.mkdir(exist_ok=True)
if DIST.exists(): shutil.rmtree(DIST)
shutil.copytree(SITE,DIST); (DIST/'maps').mkdir(exist_ok=True)
NS={'k':'http://www.opengis.net/kml/2.2'}; BOX=(44.615,10.88,44.675,10.97)
def download(url, data=None, timeout=100):
    req=urllib.request.Request(url,data=data,headers={'User-Agent':'MObike-PWA/1.0 (personal Modena bicycle station map; GitHub Actions)'})
    with urllib.request.urlopen(req,timeout=timeout) as response: return response.read()
def save(path,value): path.write_text(json.dumps(value,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def load(path): return json.loads(path.read_text(encoding='utf-8'))
seed=load(SITE/'postazioni.json'); station_cache=STATE/'postazioni.json'; previous=load(station_cache) if station_cache.exists() else seed
try:
    raw=download('https://www.google.com/maps/d/kml?mid=1hWe_ujbRlyyEZcnXs0ZUXZNelgpIhrI2&forcekml=1',timeout=25)
    root=ET.fromstring(raw); points=[]
    for p in root.findall('.//k:Placemark',NS):
        c=p.findtext('.//k:Point/k:coordinates',namespaces=NS)
        if not c: continue
        lon,lat,*_=map(float,c.strip().split(',')); name=p.findtext('k:name',namespaces=NS)
        if not name or not (44.55<lat<44.8 and 10.75<lon<11.15): raise ValueError('Segnaposto inatteso')
        points.append({'nome':name,'lat':lat,'lon':lon,'descrizione':p.findtext('k:description',default='',namespaces=NS)})
    if not 0.7*len(previous['points'])<=len(points)<=1.5*len(previous['points']): raise ValueError('Numero di punti anomalo; verifica manuale necessaria')
    previous={'source':'Google My Maps – KML originale','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'points':points}; print(f'KML aggiornato: {len(points)} punti')
except Exception as exc: print(f'::warning::KML non aggiornato: {exc}. Uso ultimi dati validi.')
save(station_cache,previous); shutil.copyfile(station_cache,DIST/'postazioni.json')
map_cache=STATE/'modena.geojson'; days=30*86400
if not map_cache.exists() or time.time()-map_cache.stat().st_mtime>days:
    bbox=','.join(map(str,BOX)); query=f'''[out:json][timeout:120];(way[highway]({bbox});way[building]({bbox});way[leisure~"^(park|garden|recreation_ground)$"]({bbox});way[natural=water]({bbox});way[waterway]({bbox});way[railway~"^(rail|light_rail)$"]({bbox}););out geom;'''
    for endpoint in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']:
        try:
            raw=download(endpoint,urllib.parse.urlencode({'data':query}).encode(),timeout=155); result=json.loads(raw); features=[]
            if result.get('remark'): raise ValueError(result['remark'])
            for e in result.get('elements',[]):
                t=e.get('tags',{}); coords=[[round(c['lon'],6),round(c['lat'],6)] for c in e.get('geometry',[]) if 'lat' in c and 'lon' in c];
                if len(coords)<2: continue
                if 'highway' in t: kind='road'
                elif 'building' in t: kind='building'
                elif 'leisure' in t: kind='green'
                elif 'waterway' in t or t.get('natural')=='water': kind='water'
                else: kind='rail'
                polygon=kind in ('building','green','water') and len(coords)>=4 and coords[0]==coords[-1] and 'waterway' not in t
                if kind in ('building','green') and not polygon: continue
                features.append({'type':'Feature','properties':{'kind':kind,**({'type':t['highway']} if kind=='road' else {}),**({'name':t['name']} if kind=='road' and t.get('name') else {})},'geometry':{'type':'Polygon' if polygon else 'LineString','coordinates':[coords] if polygon else coords}})
            if len(features)<1000: raise ValueError('Cartografia incompleta')
            order={'green':0,'water':1,'building':2,'rail':3,'road':4}; features.sort(key=lambda f:order[f['properties']['kind']]); save(map_cache,{'type':'FeatureCollection','features':features,'source':'OpenStreetMap contributors','generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}); print(f'Cartografia: {len(features)} elementi'); break
        except Exception as exc: print(f'::warning::Overpass {endpoint}: {exc}')
if map_cache.exists(): shutil.copyfile(map_cache,DIST/'maps/modena.geojson')
else:
    save(DIST/'maps/modena.geojson',{'type':'FeatureCollection','features':[]}); print('::warning::Cartografia offline non disponibile; sarà ritentata al prossimo aggiornamento.')
# Local Leaflet is downloaded by the workflow; no CDN dependency on iPhone.
vendor=DIST/'vendor'; vendor.mkdir(exist_ok=True); src=ROOT/'node_modules'/'leaflet';
for f in ['leaflet.js','leaflet.css']: shutil.copyfile(src/'dist'/f,vendor/f)
shutil.copytree(src/'dist'/'images',vendor/'images'); shutil.copyfile(src/'LICENSE',vendor/'LICENSE')
# Version the SW by the exact published content, not the date of the run.
h=hashlib.sha256()
for p in sorted(DIST.rglob('*')):
    if p.is_file(): h.update(str(p.relative_to(DIST)).encode()); h.update(p.read_bytes())
sw=DIST/'service-worker.js'; sw.write_text(sw.read_text().replace('__VERSION__',h.hexdigest()[:16])); (DIST/'.nojekyll').touch()
