from pathlib import Path
import json,re,argparse,collections
p=argparse.ArgumentParser();p.add_argument('baseline');p.add_argument('output');a=p.parse_args();root=Path(__file__).resolve().parent;s=Path(a.baseline).read_text();m=re.search(r'(<script[^>]*id="appdata"[^>]*>)(.*?)(</script>)',s,re.S);d=json.loads(m[2]);before=json.loads(m[2]);patch=json.loads((root/'PATCH_DATA.json').read_text());byid={p['id']:p for p in d['photos']}
old=byid['RES34'];old['stage']='Proposed - Tests';old['approval']='SUPERSEDED / HISTORICAL ROOF INSTRUCTIONS';old['designVersion']='Historical roof instructions - November2026';old['notes']+=' Superseded for current exterior approval by EX33 guide and current native views. Retained as historical reference.'
for item in patch['items']:
 q=item['record'];assert q['id']not in byid;d['photos'].append(q)
 kind='blenderImages'if q['type']=='blender'else'photorealImages'if q['type']=='photoreal'else'resourceImages';d.setdefault(kind,{})[q['imageId']]=item['asset']
d['trenchU20Release']=patch['trenchU20Release'];d['exteriorEX33Release']=patch['metadata'];d.setdefault('proposedPlans',{})['EXT']=patch['plan'];d.setdefault('proposedPlanInfo',{})['EXT']=patch['plan_info'];d.setdefault('floorProposalNotes',{})['EXT']=patch['notes'];d['counts']=dict(collections.Counter(p['floor']+'|'+p['stage']for p in d['photos']));d['proposedResources']['records']=[i for i in d['proposedResources']['records']if i!='RES34']+patch['metadata']['resource_ids']
for p in before['photos']:
 if p['id']!='RES34':assert next(q for q in d['photos']if q['id']==p['id'])==p
for key in['plans','photoImages']:assert d[key]==before[key]
for key in['blenderImages','photorealImages','resourceImages']:
 for k,v in before.get(key,{}).items():assert d[key][k]==v
for key in['ADU','F1','F2']:
 assert d.get('proposedPlans',{}).get(key)==before.get('proposedPlans',{}).get(key)
assert len(d['photos'])==len(before['photos'])+42==771
payload=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</script','<\\/script');s=s[:m.start(2)]+payload+s[m.end(2):]
# Proposed exterior now uses a north-up native context map; existing-photo map keeps its prior orientation.
s=s.replace("$('mapFoot').textContent=state.floor==='EXT'?", "$('mapFoot').textContent=prop&&data.proposedPlanInfo?.[state.floor]?.notes?data.proposedPlanInfo[state.floor].notes:state.floor==='EXT'?")
s=s.replace("isTests() ? (state.floor==='ADU' ?","isTests() ? (state.floor==='EXT' ? 'Historical exterior roof instructions - superseded by EX33' : state.floor==='ADU' ?")
Path(a.output).write_text(s)
qa={'passed':True,'baseline_records':729,'retained_records':729,'unmodified_records':728,'deliberate_history_move':'RES34 -> Proposed - Tests','new_records':42,'total_records':771,'original_assets_unchanged':True,'ADU_records_and_plans_unchanged':True,'existing_plans_unchanged':True,'new_counts':dict(collections.Counter(q['stage']for q in d['photos']if q['id'].startswith('EX33-')))}
(root/'ASSEMBLY_QA.json').write_text(json.dumps(qa,indent=2));print(json.dumps(qa))
