"""Rebuild the corrected viewer from its committed baseline and reviewed patch."""
from pathlib import Path
import json,re,hashlib,collections
rel=Path(__file__).resolve().parent;root=rel.parents[1];site=root/'sites/43cedar/interactive_map';patch=json.loads((rel/'PATCH.json').read_text());html=(rel/'BASELINE_INDEX.html').read_text();assert hashlib.sha256(html.encode()).hexdigest()==patch['baselineSHA256']
data=json.loads(re.search(r'<script id="appdata"[^>]*>([\s\S]*?)</script>',html)[1]);rows={p['id']:p for p in patch['records']};data['photos']=[rows.get(p['id'],p)for p in data['photos']]+[rows[i]for i in patch['newIds']]
for p in patch['records']:
 key='blenderImages'if p['type']=='blender'else'photorealImages';data[key][p['imageId']]='assets/up02-corrections/'+p['filename']
data['upstairsUP01Release']=patch['upstairsUP01Release'];data['upstairsUP02Release']=patch['upstairsUP02Release'];data['floorProposalNotes']['F2']=patch['floorNotes']+data['floorProposalNotes']['F2'];data['counts']=dict(collections.Counter(p['floor']+'|'+p['stage']for p in data['photos']));data['buildId']+=' + UP02';data['generated']=patch['generated']
html=re.sub(r'(<script id="appdata"[^>]*>)[\s\S]*?(</script>)',lambda m:m[1]+json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</',r'<\/')+m[2],html,count=1)
html=html.replace("'Current upstairs working studies · UP01'","'Current upstairs working studies · UP01 · corrected UP02'")
old='Bedrooms, both bathrooms, landing/hallway, overhead and three cutaways. Floor-to-floor height is assumed; Phillip’s structural/field checks and final fixture clearances remain pending. Older studies are retained for comparison.'
new='Corrected bedrooms, both bathrooms, hallway and east windows, overhead and three cutaways. Floor-to-floor height is assumed; Phillip’s structural/field checks and final fixture clearances remain pending. Search UP02 for corrected views or UP01 for the full current upstairs set.'
assert old in html;html=html.replace(old,new);site.mkdir(parents=True,exist_ok=True);(site/'index.html').write_text(html);print('UP02_ASSEMBLED',len(data['photos']))
