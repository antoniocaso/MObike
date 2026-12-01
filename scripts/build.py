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
# Use only the municipal PBF committed to this repository. No regional downloads.
import subprocess, tempfile
city=ROOT/'data'/'modena.osm.pbf'
generator=ROOT/'scripts'/'cartografia.py'
if not city.is_file():
    raise FileNotFoundError('Manca data/modena.osm.pbf nel repository')
key=hashlib.sha256(city.read_bytes()+generator.read_bytes()).hexdigest()
map_cache=STATE/'modena-comune.json'; key_file=STATE/'modena-comune.sha256'
if not map_cache.exists() or not key_file.exists() or key_file.read_text().strip()!=key:
    print(f'Estratto comunale locale: {city.stat().st_size/1024**2:.2f} MiB',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        output=pathlib.Path(tmp)/'modena.json'
        subprocess.run([sys.executable,str(generator),str(city),str(output)],check=True,timeout=240)
        bundle=load(output)
        if len(bundle['map']['features'])<1000 or len(bundle['graph']['edges'])<1000:
            raise ValueError('Cartografia comunale incompleta')
        shutil.copyfile(output,map_cache.with_suffix('.tmp')); map_cache.with_suffix('.tmp').replace(map_cache)
        key_file.write_text(key)
else:
    print('Cartografia comunale invariata: riuso cache',flush=True)
shutil.copyfile(map_cache,DIST/'maps/modena.json')
# Local Leaflet is downloaded by the workflow; no CDN dependency on iPhone.
vendor=DIST/'vendor'; vendor.mkdir(exist_ok=True); src=ROOT/'node_modules'/'leaflet';
for f in ['leaflet.js','leaflet.css']: shutil.copyfile(src/'dist'/f,vendor/f)
shutil.copytree(src/'dist'/'images',vendor/'images'); shutil.copyfile(src/'LICENSE',vendor/'LICENSE')
font=ROOT/'node_modules'/'@fontsource-variable'/'manrope'; (vendor/'fonts').mkdir(exist_ok=True)
for subset in ['latin','latin-ext']:
    f=f'manrope-{subset}-wght-normal.woff2'; shutil.copyfile(font/'files'/f,vendor/'fonts'/f)
shutil.copyfile(font/'LICENSE',vendor/'fonts'/'LICENSE')
# Version the SW by the exact published content, not the date of the run.
h=hashlib.sha256()
for p in sorted(DIST.rglob('*')):
    if p.is_file(): h.update(str(p.relative_to(DIST)).encode()); h.update(p.read_bytes())
sw=DIST/'service-worker.js'; sw.write_text(sw.read_text().replace('__VERSION__',h.hexdigest()[:16])); (DIST/'.nojekyll').touch()
