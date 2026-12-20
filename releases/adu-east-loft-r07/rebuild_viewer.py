from pathlib import Path
import argparse,re,json
p=argparse.ArgumentParser();p.add_argument('baseline');p.add_argument('output');a=p.parse_args();r=Path(__file__).resolve().parent;s=Path(a.baseline).read_text();patch=json.loads((r/'PATCH_DATA.json').read_text());m=re.search(r'(<script[^>]*id="appdata"[^>]*>)(.*?)(</script>)',s,re.S);d=json.loads(m[2]);ids={x['id']:x for x in d['photos']}
for item in patch['records']:
 q=item['record']
 if q['id']in ids:assert ids[q['id']]==q
 else:d['photos'].append(q)
 key='blenderImages'if q['type']=='blender'else'photorealImages'if q['type']=='photoreal'else'resourceImages';d.setdefault(key,{})[q['imageId']]=item['asset']
d.update(patch['metadata']);d.setdefault('proposedPlans',{})['ADU']=patch['adu_proposed_plan'];d.setdefault('proposedPlanInfo',{})['ADU']=patch['adu_plan_info'];d.setdefault('floorProposalNotes',{})['ADU']=patch['adu_notes'];d.setdefault('proposedTests',{})['adu_historical_ids']=patch['adu_test_ids'];payload=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</script','<\\/script');s=s[:m.start(2)]+payload+s[m.end(2):];js=(r/'viewer.js').read_text();s=re.sub(r'(<script>).*?(</script>)',lambda m:m[1]+js+m[2],s,count=1,flags=re.S)
css='.document-link{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 14px;margin:4px 0 10px;border:1px solid #a8bdc8;border-radius:9px;background:#edf4f7;color:#173c50;text-decoration:none;font-size:12px;font-weight:700}.document-link:hover{background:#dceaf0}.document-link:focus-visible{outline:3px solid #dca24f;outline-offset:3px}'
if '.document-link{'not in s:s=s.replace('</style>',css+'</style>',1)
Path(a.output).write_text(s)
