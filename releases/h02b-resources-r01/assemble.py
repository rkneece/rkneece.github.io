"""Apply the resource manifest to the exact declared production baseline."""
from pathlib import Path
import sys,json,re,collections,subprocess,hashlib
folder=Path(__file__).resolve().parent;root=folder.parents[1];m=json.loads((folder/'MANIFEST.json').read_text());site=root/'sites/43cedar/interactive_map/index.html'
html=Path(sys.argv[1]).read_text()if len(sys.argv)>1 else subprocess.check_output(['git','show',m['baselineCommit']+':sites/43cedar/interactive_map/index.html'],cwd=root).decode()
assert hashlib.sha256(html.encode()).hexdigest()==m['baselineHTMLSHA256']
d=json.loads(re.search(r'<script id="appdata"[^>]*>([\s\S]*?)</script>',html)[1]);assert len(d['photos'])==833
d['photos']+=m['records'];d['resourceImages'].update(m['resourceImages']);d['counts']=dict(collections.Counter(p['floor']+'|'+p['stage']for p in d['photos']));d['h02bResourceRelease']=m['release'];d['buildId']+=' + H02B resources R01';d['generated']=m['generated']
html=re.sub(r'(<script id="appdata"[^>]*>)[\s\S]*?(</script>)',lambda z:z[1]+json.dumps(d,separators=(',',':'),ensure_ascii=False).replace('</',r'<\/')+z[2],html,count=1)
site.write_text(html);print('H02B_ASSEMBLED',len(d['photos']))
