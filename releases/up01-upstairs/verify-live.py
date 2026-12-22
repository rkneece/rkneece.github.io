from pathlib import Path
import json,hashlib,time,urllib.request,concurrent.futures
R=Path('sites/43cedar/interactive_map');rel=Path('releases/up01-upstairs');url='https://richkneece.com/sites/43cedar/interactive_map/';H=lambda b:hashlib.sha256(b).hexdigest();expected=H((R/'index.html').read_bytes());out=rel/'qa-output';out.mkdir(exist_ok=True)
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'Cache-Control':'no-cache','User-Agent':'43-Cedar-UP01-live-verification'}),timeout=40).read()
for attempt in range(30):
 try:
  live=H(get(url+'?up01verify='+expected));
  if live==expected:break
 except Exception as e:print(type(e).__name__,flush=True)
 time.sleep(15)
else:raise RuntimeError('Deployed HTML did not reach the checked UP01 candidate within 7.5 minutes')
m=json.loads((rel/'ASSET_MANIFEST.json').read_text())
def verify(a):
 b=get(url+a['path'].replace('sites/43cedar/interactive_map/','')+'?sha='+a['sha256']);assert H(b)==a['sha256'],a['id'];return dict(id=a['id'],sha256=a['sha256'],verified=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:assets=list(pool.map(verify,m['assets']))
assert len(assets)==40
report=dict(passed=True,url=url,indexSHA256=expected,assets=assets);(out/'LIVE_HASH_VERIFICATION.json').write_text(json.dumps(report,indent=2));print('UP01_LIVE_HASH_PASS',expected,len(assets),flush=True)
