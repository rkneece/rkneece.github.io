from pathlib import Path
import json,re,hashlib,collections
folder=Path(__file__).resolve().parent;root=folder.parents[1];site=root/'sites/43cedar/interactive_map'
data=json.loads(re.search(r'<script id="appdata"[^>]*>([\s\S]*?)</script>',(site/'index.html').read_text())[1]);m=json.loads((folder/'MANIFEST.json').read_text());ids=set(m['newIds'])
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()
assert len(ids)==8 and all(i.startswith('H02B-RES-')for i in ids)
assert len(data['photos'])==m['totalRecords']==841
assert len({p['id']for p in data['photos']})==841
assert digest([p for p in data['photos']if p['id']not in ids])==m['priorPhotosSHA256']
assert len([p for p in data['photos']if p['id']not in ids])==833
assert digest({k:v for k,v in data['resourceImages'].items()if k not in ids})==m['priorResourceImagesSHA256']
for k,h in m['priorMetadataSHA256'].items():assert digest(data[k])==h,k
assert data['counts']==dict(collections.Counter(p['floor']+'|'+p['stage']for p in data['photos']))
assert data['counts']['F2|Proposed · Resources']==14
assert data['h02bResourceRelease']['records']==m['newIds']
byid={p['id']:p for p in data['photos']}
for row in m['records']:
 assert byid[row['id']]==row
 assert row['floor']=='F2'and row['stage']=='Proposed · Resources'and row['type']=='resource'
 assert not row['confirmed']
 assert row['documentPage']>=1
for p,v in m['files'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==v['sha256'],p
for p,h in m['reusedGraphics'].items():assert hashlib.sha256((site/p).read_bytes()).hexdigest()==h,p
print('H02B_RESOURCE_PRESERVATION_PASS: 833 existing records and all prior metadata/mappings exact; 8 new F2 resources, 841 total.')
