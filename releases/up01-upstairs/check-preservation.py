from pathlib import Path
import re,json,hashlib
root=Path('sites/43cedar/interactive_map');data=json.loads(re.search(r'<script id="appdata"[^>]*>([\s\S]*?)</script>',(root/'index.html').read_text())[1]);proof=json.loads(Path('releases/up01-upstairs/PRESERVATION.json').read_text())
resource_ids=set(data.get('h02bResourceRelease',{}).get('records',[]))
data['photos']=[x for x in data['photos']if x['id']not in resource_ids]
data['resourceImages']={k:v for k,v in data['resourceImages'].items()if k not in resource_ids}
H=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
old=[p for p in data['photos']if not p['id'].startswith('UP01-') and p['id'] not in data.get('woodSillTrimRelease',{}).get('records',[])]
assert len(old)==proof['priorRecords']==791
assert H(old)==proof['priorPhotoRecordsSHA256']
for k,h in proof['priorMapsSHA256'].items():assert H({a:b for a,b in data[k].items()if not a.startswith('UP01-') and a not in data.get('woodSillTrimRelease',{}).get('records',[])})==h,k
print('UP01_PRESERVATION_PASS 791 unchanged prior records; all prior image/plan mappings identical')

