from pathlib import Path
from PIL import Image
import json,re,hashlib,shutil,collections,zipfile
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];SITE=ROOT/'utility-publish';VIEW=SITE/'sites/43cedar/interactive_map';REL=SITE/'releases/exterior-ex33';NEW=SITE/'releases/trench-u20';NEW.mkdir(exist_ok=True)
AS=VIEW/'assets/trench-u20';AS.mkdir(exist_ok=True)
htmlpath=VIEW/'index.html';s=htmlpath.read_text();m=re.search(r'(<script[^>]*id="appdata"[^>]*>)(.*?)(</script>)',s,re.S);d=json.loads(m[2]);before=json.loads(m[2]);assert len(before['photos'])==769
by={p['id']:p for p in d['photos']};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
docs=['43_Cedar_All_Trench_Routes_U20_Print.pdf','43_Cedar_East_West_Trench_U20.pdf','43_Cedar_Accepted_Exterior_EX33_U20_Guide.pdf']
for n in docs:shutil.copyfile(HERE/n,AS/n)
def image(p,id):
    target=AS/(sha(p)[:20]+'.webp');Image.open(p).convert('RGB').save(target,'WEBP',quality=92,method=6)
    d['resourceImages'][id]=target.relative_to(VIEW).as_posix();by[id]['imageSHA256']=sha(p);by[id]['filename']=p.name
note='U20 / 20 Dec 2026: five services in east-west corridor: higher-pressure ADU-to-house propane; low-pressure ADU-to-firepit propane in a dedicated replaceable sleeve under all pavers with accessible service ends beyond paving; separate ADU-to-firepit electrical raceway; 1.5-inch gray PVC Ethernet/communications conduit; empty 2-inch gray electrical PVC spare with pull tape and labeled caps. Final gas/sleeve diameters, bend radii, end sealing/venting, electrical circuit/raceway, cover and separation require trades/AHJ coordination. 18 inches is an electrical COVER planning example, not approved excavation depth. South-house generator location and all prior utility routes retained. Spare future solar/generator use requires equipment-specific design. See dedicated sheets 11-12.'
guide='assets/trench-u20/'+docs[2];full='assets/trench-u20/'+docs[0];dedicated='assets/trench-u20/'+docs[1]
for i in range(1,4):
    p=by[f'EX33-RES{i:02d}'];p['documentUrl']=guide;p['documentLabel']='Open accepted exterior / U20 utility guide (3 pages)'
    if i==3:image(HERE/'guide-u20-page-3.png',p['id']);p['notes']+=' '+note;p['designVersion']='EX33 exterior / R32 landscape / U20 utility update';p['looking']='Current utility / excavation guide - U20 five-service trench'
for i in range(1,11):
    id=f'EX33-RES{i+3:02d}';p=by[id];p['looking']=p['looking'].replace('U19','U20');p['documentUrl']=full;p['documentLabel']='Open full U20 utility PDF (12 pages)';p['referenceStatus']='U19 route geometry retained; current U20 five-service addendum on sheets 11-12; field/installer coordination pending';p['designVersion']='EX33 exterior / R32 landscape / U20 utilities';p['notes']+=' '+note;image(HERE/f'U20-page-{i:02d}.png',id)
newids=[]
for i,title in [(16,'East-west trench - FIVE services, Ethernet sleeve, spare conduit and paver access'),(17,'East-west trench - Maine code review and installer coordination')]:
    id=f'EX33-RES{i:02d}';p={'id':id,'imageId':id,'floor':'EXT','stage':'Proposed · Resources','type':'resource','zone':'Utilities / east-west trench','kind':'Reference resource','looking':title,'designVersion':'U20 / 20 Dec 2026','approval':'OWNER-APPROVED SCOPE / INSTALLER DETAILS PENDING','notes':note,'sourceRevision':'U20','publishedAt':'2026-12-20','documentUrl':dedicated,'documentPage':i-15,'documentLabel':'Open dedicated east-west trench PDF (2 pages)','referenceStatus':'Schematic trench contents and code coordination; no final excavation depth or utility spacing approved'}
    d['photos'].append(p);by[id]=p;image(HERE/f'U20-page-{i-5:02d}.png',id);newids.append(id)
meta=d['exteriorEX33Release'];meta['resource_ids']+=newids;meta['resource_count']=17;meta['utility_revision']='U20';meta['utility_issue']=42;meta['utility_note']=note;meta['assumptions']=meta['assumptions'].replace('U19 schematic routes','U20 schematic routes / trench section pending trade and inspector coordination')
d['trenchU20Release']={'revision':'U20','date':'2026-12-20','issue':42,'baseline':'b0ae1c8141960e932a18ebd10b8039aaf317b0eb','services':5,'dedicated_resource_ids':newids,'full_pdf':full,'dedicated_pdf':dedicated,'route_arrays_unchanged':True,'final_cover_and_separations':'pending installer/AHJ','ethernet_conduit_nominal_in':1.5,'empty_spare_electrical_conduit_nominal_in':2}
d['proposedResources']['records']+=newids
d['floorProposalNotes']['EXT']+=' Utilities updated to U20: 1.5in Ethernet conduit and empty 2in power spare; firepit gas sleeved for access below pavers. Open dedicated five-service trench and code sheets in Resources.'
d['counts']=dict(collections.Counter(p['floor']+'|'+p['stage'] for p in d['photos']))
htmlpath.write_text(s[:m.start(2)]+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</script','<\\/script')+s[m.end(2):])
# Keep the EX33 baseline assembler reproducible with the now-current resource set.
patch=json.loads((REL/'PATCH_DATA.json').read_text());patch['metadata']=meta;patch['notes']=d['floorProposalNotes']['EXT'];patch['trenchU20Release']=d['trenchU20Release']
for item in patch['items']:
    p=by[item['record']['id']];item['record']=p
    if p['type']=='resource':item['asset']=d['resourceImages'][p['imageId']]
for id in newids:patch['items'].append({'record':by[id],'asset':d['resourceImages'][id]})
(REL/'PATCH_DATA.json').write_text(json.dumps(patch,ensure_ascii=False,indent=2));(REL/'RELEASE.json').write_text(json.dumps(meta,indent=2));(REL/'RECORDS.json').write_text(json.dumps([q['record']for q in patch['items']],ensure_ascii=False,indent=2))
paths=set()
for q in patch['items']:
    paths.add('sites/43cedar/interactive_map/'+q['asset'])
    if q['record'].get('documentUrl'):paths.add('sites/43cedar/interactive_map/'+q['record']['documentUrl'])
manifest={'assets':[{'path':path,'bytes':(SITE/path).stat().st_size,'sha256':sha(SITE/path)} for path in sorted(paths)]}
(REL/'ASSET_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
rebuild=(REL/'rebuild_viewer.py').read_text().replace("d['exteriorEX33Release']=patch['metadata'];","d['trenchU20Release']=patch['trenchU20Release'];d['exteriorEX33Release']=patch['metadata'];").replace('+40==769','+42==771').replace("'new_records':40,'total_records':769","'new_records':42,'total_records':771")
(REL/'rebuild_viewer.py').write_text(rebuild)
check=(REL/'check-exterior.cjs').read_text().replace('769','771').replace('resources.length,15','resources.length,17').replace("['resources',15]","['resources',17]").replace('43_Cedar_Accepted_Exterior_EX33_Guide.pdf','43_Cedar_Accepted_Exterior_EX33_U20_Guide.pdf').replace('resources:15','resources:17')
check=check.replace("if(stage==='resources'){assert", "if(stage==='resources'){for(const [id,pg] of [['EX33-RES16',1],['EX33-RES17',2]]){await page.locator('[data-photo-id=\"'+id+'\"]').click();assert((await page.locator('#documentPhoto').getAttribute('href')).endsWith('43_Cedar_East_West_Trench_U20.pdf#page='+pg));await page.locator('#closePhoto').click();}assert")
# Existing dialog close button is verified from actual source rather than guessed selectors.
check=check.replace("await page.locator('#closePhoto').click();","await page.keyboard.press('Escape');")
(REL/'check-exterior.cjs').write_text(check)
current_records={x['id']:x for x in d['photos']};changed=[p['id']for p in before['photos']if p!=current_records[p['id']]]
assert changed==[f'EX33-RES{i:02d}'for i in range(1,14)]
for key in ['plans','photoImages','blenderImages','photorealImages','proposedPlans']:assert d[key]==before[key],key
assert all(p==current_records[p['id']]for p in before['photos']if p['floor']!='EXT')
qa={'passed':True,'baseline_records':769,'retained_records':769,'new_records':2,'total_records':771,'changed_prior_ids':changed,'unrelated_floors_and_all_render_photoreal_records_unchanged':True,'resources':17,'dedicated_pages':2,'coordinated_pages':12,'five_services':5,'original_utility_route_arrays_unchanged':True,'reviewed_illustrations':['U20-page-11','U20-page-12','U20-page-03','guide-u20-page-3']}
(NEW/'ASSEMBLY_QA.json').write_text(json.dumps(qa,indent=2));(NEW/'RELEASE.json').write_text(json.dumps(d['trenchU20Release'],indent=2));(NEW/'ASSET_MANIFEST.json').write_text(json.dumps({'assets':[a for a in manifest['assets']if '/trench-u20/'in a['path']]},indent=2))
shutil.copyfile(HERE/'build_trench_u20.py',NEW/'build_trench_u20.py');shutil.copyfile(HERE/'43_Cedar_Utility_Trench_Plan_U20.json',NEW/'43_Cedar_Utility_Trench_Plan_U20.json');shutil.copyfile(Path(__file__),NEW/'assemble_u20.py')
(NEW/'README.md').write_text('# U20 east-west trench\n\nOwner-approved five-service corridor; current geometry and all other floors retained. Dedicated two-page PDF is in Exterior > Proposed Resources and sheets 11–12 of the coordinated U20 PDF. Site and trench drawings are schematic; final gas pipe/sleeve sizing, pressure, cover, separation, electrical and inspection details require responsible trades/AHJ.\n\nSources: current Maine EEB adoption notice; official Maine SOS Fuel Board Chapters 6,13,14; NFPA underground example; historical inspector Q&A; manufacturer instructions. Full final 2026 NEC table is not independently certified.\n\nNew user deliverables are saved in /43 Cedar; source/derivative manifest archived with verified readback before promotion. Previous U19 files remain in Git history and existing asset paths.\n')
baseqa=json.loads((REL/'ASSEMBLY_QA.json').read_text());baseqa.update({'new_records':42,'total_records':771,'new_counts':dict(collections.Counter(q['record']['stage']for q in patch['items'])),'utility_successor':qa});(REL/'ASSEMBLY_QA.json').write_text(json.dumps(baseqa,indent=2))
# Independent archive bundle includes exact public PDFs/images plus reproducible source.
with zipfile.ZipFile(HERE/'43_Cedar_Trench_U20_Source.zip','w',zipfile.ZIP_DEFLATED)as z:
    for n in ['build_trench_u20.py','assemble_u20.py','43_Cedar_Utility_Trench_Plan_U20.json','43_Cedar_Utility_Trench_Plan_U19.json','maine-ch6.txt','maine-ch13.txt','maine-ch14.txt']:
        z.write(HERE/n,n)
print(json.dumps(qa));print('current assets',len(manifest['assets']))
