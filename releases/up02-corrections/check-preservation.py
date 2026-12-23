from pathlib import Path
import json,re,hashlib
rel=Path(__file__).resolve().parent;root=rel.parents[1];html=(root/'sites/43cedar/interactive_map/index.html').read_text();d=json.loads(re.search(r'<script id="appdata"[^>]*>([\s\S]*?)</script>',html)[1]);p=json.loads((rel/'PRESERVATION.json').read_text());patch=json.loads((rel/'PATCH.json').read_text())
resource_ids=set(d.get('h02bResourceRelease',{}).get('records',[]))
d['photos']=[x for x in d['photos']if x['id']not in resource_ids]
d['resourceImages']={k:v for k,v in d['resourceImages'].items()if k not in resource_ids}
H=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest();allowed=set(p['changedIds'])
assert len(d['photos'])==p['totalRecords']==833;assert len({x['id']for x in d['photos']})==833
old=[x for x in d['photos']if x['id']not in allowed];assert len(old)==p['untouchedRecords']==803;assert H(old)==p['untouchedRecordsSHA256']
for k,h in p['untouchedMapsSHA256'].items():assert H({a:b for a,b in d[k].items()if a not in allowed})==h,k
for k,h in p['allOtherMetadataSHA256'].items():assert H(d[k])==h,k
assert d['floorProposalNotes']['F2'][2:]==p['originalF2Notes'];assert len(d['upstairsUP01Release']['nativeIds'])==len(d['upstairsUP01Release']['photorealIds'])==20
rows={x['id']:x for x in d['photos']}
for x in patch['records']:
 assert rows[x['id']]==x;assert x['correctionRevision']=='UP02';assert not x['confirmed'];key='blenderImages'if x['type']=='blender'else'photorealImages';path=root/'sites/43cedar/interactive_map'/d[key][x['imageId']];assert hashlib.sha256(path.read_bytes()).hexdigest()==x['imageSHA256'];assert '103.75in'in x['notes']and 'Phillip'in x['notes']
assert not d['upstairsUP02Release']['floorHeightMeasured'];assert d['upstairsUP02Release']['secondaryToiletShiftInchesProposed']==9
print('UP02_PRESERVATION_PASS 803 untouched records, all unrelated mappings/metadata,30 reviewed corrected assets')

