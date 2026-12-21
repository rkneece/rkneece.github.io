"""Add the delivered architectural sheets without changing navigation maps or designs."""
from pathlib import Path
import argparse, collections, hashlib, json, re, shutil
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RELEASE = Path(__file__).resolve().parent
ASSETS = ROOT / 'sites/43cedar/interactive_map/assets/bruce-drawings-20261209'
VIEWER = ROOT / 'sites/43cedar/interactive_map/index.html'
PREFIX = 'BRUCE09-'
sha = lambda b: hashlib.sha256(b).hexdigest()

def assemble(source):
    ASSETS.mkdir(parents=True, exist_ok=True)
    pdf = ASSETS / '43_Cedar_Drafter_2026-12-09.pdf'
    shutil.copyfile(source, pdf)
    doc = fitz.open(pdf)
    assert len(doc) == 5
    images = []
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(matrix=fitz.Matrix(3600 / page.rect.width, 3600 / page.rect.width))
        image = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        output = ASSETS / f'pdf-page-{i:02}.webp'
        image.save(output, 'WEBP', lossless=True, method=6)
        images.append(output)
    # Printed numbering jumps from sheet 3 to sheet 5; preserve it exactly.
    sheets = {1: ('1', 'Exterior perspective'), 2: ('2', 'East, north, west and south elevations'),
              3: ('3', 'Main floor and second-floor plans'),
              4: ('5', 'Building sections A, B, D and E'), 5: ('6', 'Building section C')}
    assignments = [('EXT', 2), ('EXT', 1), ('EXT', 4), ('EXT', 5),
                   ('F2', 3), ('F2', 4), ('F2', 5), ('F1', 3)]
    html = VIEWER.read_text()
    match = re.search(r'(<script id="appdata"[^>]*>)(.*?)(</script>)', html, re.S)
    data = json.loads(match[2])
    if not any(p['id'].startswith(PREFIX) for p in data['photos']):
        (RELEASE / 'BASELINE_HASHES.json').write_text(json.dumps({
            'records': {p['id']: sha(json.dumps(p, sort_keys=True).encode()) for p in data['photos']},
            'maps': {k: sha(json.dumps(data.get(k), sort_keys=True).encode()) for k in
                     ['photoImages', 'blenderImages', 'photorealImages', 'resourceImages', 'plans', 'proposedPlans', 'proposedPlanInfo']},
            'count': len(data['photos'])}, indent=2))
    data['photos'] = [p for p in data['photos'] if not p['id'].startswith(PREFIX)]
    records = []
    for floor, page in assignments:
        sheet, label = sheets[page]
        record_id = f'{PREFIX}{floor}-P{page:02}'
        image_url = 'assets/bruce-drawings-20261209/' + images[page - 1].name
        record = dict(id=record_id, imageId=record_id, floor=floor, stage='Proposed · Layout',
            type='resource', zone='Architectural drawings', kind='Architectural drawing',
            looking=f'Dec 9 · Sheet {sheet} · {label}', filename=images[page - 1].name,
            designVersion='Architectural drawings · December 9, 2026',
            source='C.N.Z. Drafting / Ogunquit River Builder · delivered architectural PDF',
            sourceType='Original architectural drawing sheet', sourceRevision='2026-12-09',
            documentUrl='assets/bruce-drawings-20261209/' + pdf.name, documentPage=page,
            documentLabel='Open full architectural drawing set (5 pages)', printedSheet=sheet,
            notes=f'Delivered December 9 drawing set. Printed sheet {sheet}; PDF page {page} of 5. '
                  'Full-sheet preview preserves the original proportions and content. '
                  'Use the original PDF for dimensions and print quality. Later owner design revisions remain in their dated planner entries.',
            referenceStatus='Delivered architectural reference dated December 9, 2026',
            imageSHA256=sha(images[page - 1].read_bytes()))
        records.append(record)
        data['resourceImages'][record_id] = image_url
    data['photos'].extend(records)
    data['architecturalDrawingsRelease'] = dict(issue=43, revision='2026-12-09', records=[p['id'] for p in records],
        originalPdfSHA256=sha(pdf.read_bytes()), pdfPages=5, printedSheets=['1','2','3','5','6'],
        baseline='d7b42cef4fc47625c0e26dee6b5363d3a97d1c63')
    data['counts'] = dict(collections.Counter(p['floor']+'|'+p['stage'] for p in data['photos']))
    html = html[:match.start(2)] + json.dumps(data, separators=(',', ':')).replace('</', '<\\/') + html[match.end(2):]
    html = html.replace("state.room || 'Photo gallery';", "state.stage === 'Proposed · Layout' ? 'Architectural drawings' : state.room || 'Photo gallery';")
    html = html.replace("'Layout guidance is shown above. Use Map to explore available proposed views.'", "'Layout guidance is shown above. Clear filters to view available drawings, or use Map to explore proposed views.'")
    html = html.replace('<p class="sub">Guidance only. The original CubiCasa plans and native Blender model remain the geometry references.</p>',
                        '<p class="sub">Open a drawing below to zoom or view the complete PDF. Drawings retain their stated date; later design revisions appear in their dated planner entries.</p>')
    if 'body.layout-stage .tile img{' not in html:
        html = html.replace('</style>', 'body.layout-stage .tile img{object-fit:contain;background:#fff}body.layout-stage .gallery{grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}</style>', 1)
    VIEWER.write_text(html)
    (RELEASE / 'RECORDS.json').write_text(json.dumps(records, indent=2))
    assets = [pdf] + images
    (RELEASE / 'ASSET_MANIFEST.json').write_text(json.dumps({'issue':43,'assets':[
        dict(path=p.relative_to(ROOT).as_posix(), bytes=p.stat().st_size, sha256=sha(p.read_bytes())) for p in assets]}, indent=2))
    print(json.dumps({'records':len(records),'total_records':len(data['photos']), 'assets':len(assets),
        'bytes':sum(p.stat().st_size for p in assets), 'pdf_sha256':sha(pdf.read_bytes())}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source_pdf', type=Path)
    assemble(parser.parse_args().source_pdf)
