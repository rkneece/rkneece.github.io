from pathlib import Path
import json,re,subprocess,hashlib
rel=Path(__file__).resolve().parent;root=rel.parents[1];target=root/'sites/43cedar/interactive_map/index.html';ref='3ee2400e5b76ed002e01d3d3f56f51cdbd13cd45';spec=json.loads((rel/'REBUILD_INPUT.json').read_text())
html=subprocess.check_output(['git','show',ref+':sites/43cedar/interactive_map/index.html'],cwd=root).decode();data=json.loads(re.search(r'<script id="appdata"[^>]*>([\s\S]*?)</script>',html)[1]);assert len(data['photos'])==791
for k,v in spec['newMaps'].items():data[k].update(v)
data['photos']=spec['newPhotos']+data['photos']
for k in ['upstairsUP01Release','generated','buildId','counts']:data[k]=spec[k]
data['floorProposalNotes']['F2']=spec['floorNotes'];data['openingCoordinationRelease']['historicalScope']=spec['historicalScope']
html=re.sub(r'(<script id="appdata"[^>]*>)[\s\S]*?(</script>)',lambda x:x[1]+json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')+x[2],html,count=1)
html=html.replace("p.type==='photoreal'?'AI photoreal'", "p.type==='photoreal'?(p.photorealMethod==='native_cycles'?'Photoreal finish render':'AI photoreal')")
html=html.replace("p.type === 'photoreal' ? 'AI photoreal'", "p.type === 'photoreal' ? (p.photorealMethod==='native_cycles'?'Photoreal finish render':'AI photoreal')")
html=html.replace("p.type === 'photoreal' ? 'AI photographic finish study. Use the native source render for architectural geometry; materials and fine details can vary.'", "p.type === 'photoreal' ? (p.photorealMethod==='native_cycles'?'Photographic finish render from the exact model camera and geometry. Design assumptions remain provisional.':'AI photographic finish study. Use the native source render for architectural geometry; materials and fine details can vary.')")
html=html.replace("const h = document.createElement('h2'); h.textContent = 'Windows, doors and interior coordination · ' + release.revision;","const currentUpstairs = !!data.upstairsUP01Release && state.floor === 'F2' && state.stage !== 'Proposed · Layout';\n    const h = document.createElement('h2'); h.textContent = currentUpstairs ? 'Current upstairs working studies · UP01' : 'Windows, doors and interior coordination · ' + release.revision;")
html=html.replace("const p = document.createElement('p'); p.textContent = state.stage === 'Proposed · Layout' ? release.status + '. Dining windows: big and bold.' : release.warning;","const p = document.createElement('p'); p.textContent = currentUpstairs ? 'Bedrooms, both bathrooms, landing/hallway, overhead and three cutaways. Floor-to-floor height is assumed; Phillip’s structural/field checks and final fixture clearances remain pending. Older studies are retained for comparison.' : state.stage === 'Proposed · Layout' ? release.status + '. Dining windows: big and bold.' : release.warning;")
html=html.replace("a.textContent = 'Open complete coordination schedule and source references';","a.textContent = currentUpstairs ? 'Historical opening schedule and source references' : 'Open complete coordination schedule and source references';")
target.write_text(html);print('UP01_REBUILT',hashlib.sha256(target.read_bytes()).hexdigest())
