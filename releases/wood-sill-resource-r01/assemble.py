"""Add the owner-requested trim PDF to both main-house Resources galleries.

Usage: python assemble.py BASELINE_HTML PDF OUTPUT_ROOT
Preserves every existing record, mapping and UI byte outside appdata.
"""
from pathlib import Path
import collections, hashlib, json, re, shutil, sys
import fitz

baseline, pdf, root = map(Path, sys.argv[1:])
viewer = root / 'sites/43cedar/interactive_map'
assets = viewer / 'assets/wood-sill-r01'
release = root / 'releases/wood-sill-resource-r01'
assets.mkdir(parents=True, exist_ok=True)
release.mkdir(parents=True, exist_ok=True)
html = baseline.read_text()
match = re.search(r'(<script id="appdata" type="application/json">)(.*?)(</script>)', html, re.S)
before = json.loads(match[2])
data = json.loads(match[2])
assert not any(p['id'].startswith('TRIM01-') for p in data['photos'])
target_pdf = assets / pdf.name
shutil.copyfile(pdf, target_pdf)
doc = fitz.open(pdf)
assert len(doc) == 2
preview = assets / 'craftsman-casing-wood-sill-r01.png'
page = doc[0]
page.get_pixmap(matrix=fitz.Matrix(900/page.rect.width,900/page.rect.width)).save(preview)
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
records = []
for floor in ['F1', 'F2']:
    id = 'TRIM01-' + floor
    record = dict(id=id,imageId=id,floor=floor,stage='Proposed · Resources',type='resource',
        zone='Interior trim',kind='Contractor instructions',
        looking='Craftsman casing + natural wood window sills - contractor PDF',
        filename=preview.name,designVersion='Trim R01 · December 22, 2026',
        source='Owner finish direction · Interior Style Guide Revision 10 + wood-stool addendum',
        sourceRevision='R01',sourceType='Two-page contractor finish guide',
        documentUrl='assets/wood-sill-r01/'+pdf.name,documentPage=1,
        documentLabel='Open / download Craftsman casing + wood sills PDF (2 pages)',
        documentSourceSHA256=digest(target_pdf),imageSHA256=digest(preview),
        notes='Applies to both main-house floors. Projecting interior sill/stool: natural wood ledge, including front edge and ends; surrounding casing, jamb extensions and apron stay Swiss Coffee OC-45 at custom 75% strength, satin. Windows without a projecting stool: painted Craftsman casing on all four sides. Includes established casing/baseboard dimensions, proposed stool/apron sample dimensions, wood selection and clear-finish instructions. Confirm stool versus four-sided treatment window by window and approve onsite sample before bulk fabrication. ADU specifications unchanged.',
        referenceStatus='Contractor finish direction; new stool/apron dimensions subject to onsite sample confirmation',
        approval='Owner requested publication to Resources',publishedAt='2026-12-22',updatedAt='2026-12-22')
    data['photos'].insert(0,record)
    data['resourceImages'][id]='assets/wood-sill-r01/'+preview.name
    data['proposedResources']['records'].append(id)
    records.append(id)
data['counts']=dict(collections.Counter(p['floor']+'|'+p['stage'] for p in data['photos']))
data['woodSillTrimRelease']=dict(revision='R01',issue=48,records=records,
    documentUrl='assets/wood-sill-r01/'+pdf.name,documentSHA256=digest(target_pdf),
    baselineHTMLSHA256=digest(baseline),date='2026-12-22')
result=html[:match.start(2)]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+html[match.end(2):]
(viewer/'index.html').write_text(result)
old={p['id']:p for p in before['photos']};new={p['id']:p for p in data['photos']}
assert len(old)==829 and len(new)==831
assert all(new[id]==p for id,p in old.items())
for key in before:
    if key not in ['photos','resourceImages','proposedResources','counts']:
        assert data[key]==before[key], key
assert all(data['resourceImages'][k]==v for k,v in before['resourceImages'].items())
assert data['proposedResources']['records'][:-2]==before['proposedResources']['records']
assert result[:match.start(2)]==html[:match.start(2)]
assert result.endswith(html[match.end(2):])
manifest=dict(issue=48,baseline_commit='a000a2a13de89b8b17a459b018633fca1358c52f',
    branch='release/wood-sill-resource-20261222',baseline_records=829,total_records=831,
    added_records=records,preserved_records=829,ui_unchanged=True,
    files={str(p.relative_to(root)):dict(sha256=digest(p),bytes=p.stat().st_size) for p in [viewer/'index.html',target_pdf,preview]})
(release/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
