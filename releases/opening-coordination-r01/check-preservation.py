from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parents[2]
folder=Path(__file__).resolve().parent
data=json.loads(re.search(r'<script id="appdata"[^>]*>(.*?)</script>',(root/'sites/43cedar/interactive_map/index.html').read_text(),re.S)[1])
baseline=json.loads((folder/'BASELINE_HASHES.json').read_text())
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
assert len(data['photos'])==baseline['count']
records={p['id']:p for p in data['photos']}
assert set(records)==set(baseline['records'])
for id_,expected in baseline['records'].items(): assert digest(records[id_])==expected,id_
for key,expected in baseline['maps'].items(): assert digest(data[key])==expected,key
print('OC01 PRESERVATION PASS:',baseline['count'],'original records; all image references and navigation map bytes unchanged')
