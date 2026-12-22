from pathlib import Path
import json,re,hashlib,shutil,collections,datetime
R=Path(__file__).resolve().parents[1];W=R/'website';out=W/'candidate';site=out/'sites/43cedar/interactive_map';assets=site/'assets/up01-upstairs';release=out/'releases/up01-upstairs'
assets.mkdir(parents=True,exist_ok=True);release.mkdir(parents=True,exist_ok=True)
base=json.loads((W/'BASELINE_APPDATA.json').read_text());data=json.loads(json.dumps(base));q=json.loads((R/'QUEUE.json').read_text());m=json.loads((R/'PHOTO_MANIFEST.json').read_text())
selected={r['key']:r for r in m['records']if r.get('state')=='reviewed' and r.get('review','').startswith('PASS:')}
assert len(selected)==19,(len(selected),selected.keys())
notes='UP01 proposed working study. Floor-to-floor 103.75in is an unmeasured working assumption. Phillip must confirm floor/roof/stair/winder sections, headroom, openings, closet posts and bearing. Window exterior/roof/trim coordination and fixture product clearances remain pending. Roof-off diagrams remove copied display surfaces only; they do not authorize demolition.'
rows=[];new=[]
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(p,name):
 target=assets/name;shutil.copyfile(p,target);assert H(target)==H(p);return 'assets/up01-upstairs/'+name
for i,v in enumerate(q['views']):
 key=v['key'];p=selected[key];assert p['reviewed_output_sha256']==p['output_sha256'];assert H(Path(p['local_path']))==p['output_sha256'];assert H(Path(v['native_path']))==v['native_sha256']
 native='UP01-R-'+key;photo='UP01-P-'+key
 zone='Primary Bath'if key.startswith('PB-')else 'Hall Bath'if key.startswith('SB-')else 'Second-floor rooms'if key.startswith('HALL')else 'Whole Floor'if key in ['OVERHEAD','CUT-SE','CUT-NE','CUT-SW']else 'Primary Bedroom'if int(key[-2:])<=4 else 'Bedroom 2'
 a=copy(Path(v['native_path']),native+'.png');b=copy(Path(p['local_path']),photo+'.png')
 common=dict(floor='F2',zone=zone,looking=v['title'],confirmed=False,designVersion='UP01 · current upstairs working model',variant='Proposed working study · field validation pending',approval='Published for review; construction and product validation pending',qaStatus='REVIEWED_WORKING_STUDY',sourceSceneSHA256=v['source_scene_sha256'],source='https://github.com/rkneece/43-cedar-blender/issues/44',notes=notes,geometryStatus='Working model; field and structural checks remain open',modelBranch='model/up01-upstairs-publish',viewpointId='UP01-'+key,sequence=1300+i,viewMode='Top'if key=='OVERHEAD'else 'Cutaway overview'if key.startswith('CUT')else 'Room view')
 if zone=='Whole Floor':common.update(proposedMapX=86,proposedMapY=90,proposedMapLocationType='Whole-floor overview marker; not a measured camera position')
 for id,typ,stage,img,sha in [(native,'blender','Proposed · Render',a,v['native_sha256']),(photo,'photoreal','Proposed · Photoreal',b,p['output_sha256'])]:
  row=dict(common,id=id,imageId=id,type=typ,stage=stage,kind='UP01 model render'if typ=='blender'else 'UP01 photographic finish study',filename=id+'.png',imageSHA256=sha,sourceType='Direct native Blender render'if typ=='blender'else p.get('generation','AI edit of native reference'))
  if typ=='photoreal':row.update(sourceNativeId=native,sourceRenderId=native,photorealMethod=p.get('photorealMethod','image_gen'))
  else:row['pairedPhotorealId']=photo
  data['blenderImages'if typ=='blender'else'photorealImages'][id]=img;new.append(row)
  rows.append(dict(id=id,key=key,type=typ,path='sites/43cedar/interactive_map/'+img,sha256=sha,sourceSceneSHA256=v['source_scene_sha256'],sourceNativeId=native if typ=='photoreal'else None,camera=v['camera'],method=row.get('photorealMethod','native_reference')))
data['photos']=new+data['photos'];assert len(data['photos'])==829
data['upstairsUP01Release']=dict(revision='UP01',date='2026-12-21',baseline='3ee2400e5b76ed002e01d3d3f56f51cdbd13cd45',nativeIds=[x['id']for x in new if x['type']=='blender'],photorealIds=[x['id']for x in new if x['type']=='photoreal'],nativeRenders=19,photorealViews=19,aiPhotoreals=16,exactModelFinishViews=3,overheadPairs=1,cutawayPairs=3,publication='Proposed working studies; not construction approval',floorToFloorInches=103.75,floorHeightMeasured=False,exteriorRefreshIncluded=False)
data['floorProposalNotes']['F2']=[dict(area='UP01 · current upstairs views',detail='Current bedrooms, both bathrooms, landing/hallway, overhead and three cutaway angles are in Render and Photoreal. Use search UP01 or the UP01 revision filter. Earlier images remain historical references.'),dict(area='Current vertical level and structure',detail=notes),dict(area='Cabinetry and bath finish study',detail='Shaker fronts and polished-brass levers/pulls. Light natural-oak bath vanities, dual fluted vessel bowls and taller brass faucets. Primary tub filler is on the wall/window side. Secondary compact double vanity remains a product/clearance study.')]+[dict(area='Historical reference · '+x['area'],detail=x['detail'])for x in base['floorProposalNotes']['F2']]
data['openingCoordinationRelease']['historicalScope']='OC02 historical coordination; UP01 is the current upstairs gallery. Prior stair warnings describe OC02; current 103.75in datum remains unmeasured.'
data['counts']=dict(collections.Counter(x['floor']+'|'+x['stage']for x in data['photos']));data['buildId']+=' + UP01';data['generated']=datetime.datetime.now(datetime.timezone.utc).isoformat()
assert {x['id']:x for x in data['photos']if not x['id'].startswith('UP01-')}=={x['id']:x for x in base['photos']}
for k in ['photoImages','blenderImages','photorealImages','resourceImages','plans','proposedPlans']:
 assert all(data[k].get(a)==b for a,b in base[k].items()),k
html=(W/'BASELINE_INDEX.html').read_text();html=re.sub(r'(<script id="appdata"[^>]*>)[\s\S]*?(</script>)',lambda x:x[1]+json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\/')+x[2],html,count=1)
html=html.replace("p.type==='photoreal'?'AI photoreal'", "p.type==='photoreal'?(p.photorealMethod==='native_cycles'?'Photoreal finish render':'AI photoreal')")
html=html.replace("p.type === 'photoreal' ? 'AI photoreal'", "p.type === 'photoreal' ? (p.photorealMethod==='native_cycles'?'Photoreal finish render':'AI photoreal')")
html=html.replace("p.type === 'photoreal' ? 'AI photographic finish study. Use the native source render for architectural geometry; materials and fine details can vary.'", "p.type === 'photoreal' ? (p.photorealMethod==='native_cycles'?'Photographic finish render from the exact model camera and geometry. Design assumptions remain provisional.':'AI photographic finish study. Use the native source render for architectural geometry; materials and fine details can vary.')")
(site/'index.html').write_text(html)
(release/'ASSET_MANIFEST.json').write_text(json.dumps(dict(revision='UP01',assets=rows,priorRecords=791,totalRecords=829),indent=2)+'\n')
(release/'PRESERVATION.json').write_text(json.dumps(dict(baseline='3ee2400e5b76ed002e01d3d3f56f51cdbd13cd45',priorRecords=791,priorPhotoRecordsSHA256=hashlib.sha256(json.dumps(base['photos'],sort_keys=True).encode()).hexdigest(),priorMapsSHA256={k:hashlib.sha256(json.dumps(base[k],sort_keys=True).encode()).hexdigest()for k in ['photoImages','blenderImages','photorealImages','resourceImages','plans','proposedPlans']}),indent=2)+'\n')
print(json.dumps(dict(records=len(data['photos']),new=len(new),native=19,photoreal=19,indexSHA256=H(site/'index.html'))))
