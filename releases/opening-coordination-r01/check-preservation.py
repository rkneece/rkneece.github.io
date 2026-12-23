from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parents[2]
folder=Path(__file__).resolve().parent
data=json.loads(re.search(r'<script id="appdata"[^>]*>(.*?)</script>',(root/'sites/43cedar/interactive_map/index.html').read_text(),re.S)[1])
baseline=json.loads((folder/'BASELINE_HASHES.json').read_text())
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
new_ids=set(data.get('h02bResourceRelease',{}).get('records',[])+data.get('woodSillTrimRelease',{}).get('records',[])+data.get('openingCoordinationRelease',{}).get('workingNativeIds',[])+data.get('openingCoordinationRelease',{}).get('workingPhotorealIds',[])+data.get('upstairsUP01Release',{}).get('nativeIds',[])+data.get('upstairsUP01Release',{}).get('photorealIds',[]))
assert len(data['photos'])==baseline['count']+len(new_ids)
records={p['id']:p for p in data['photos']}
assert set(records)==set(baseline['records'])|new_ids
for id_,expected in baseline['records'].items(): assert digest(records[id_])==expected,id_
for key,expected in baseline['maps'].items():
 value=data[key]
 if key in ('blenderImages','photorealImages','resourceImages'):value={k:v for k,v in value.items()if k not in new_ids}
 assert digest(value)==expected,key
print('OC01 PRESERVATION PASS:',baseline['count'],'original records; all image references and navigation map bytes unchanged')
