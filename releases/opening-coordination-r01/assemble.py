"""Publish a sourced design reconciliation without certifying old render geometry."""
from pathlib import Path
import collections, hashlib, html, json, re

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
VIEWER = ROOT / 'sites/43cedar/interactive_map/index.html'
ASSETS = VIEWER.parent / 'assets/opening-coordination-r01'
sha = lambda b: hashlib.sha256(b).hexdigest()

# Deliberately no inferred product sizes, structural dimensions or opening coordinates.
ROWS = [
 ('F1-DIN-S', 'F1', 'Dining room / south glazing', 'Enlarge · owner direction', 'Big and bold: larger, taller glazing with a stronger presence. Coordinate the complete group inside and outside; retain bronze regular sashes/grids and white exterior casings.', 'Bruce sections C/D show two small openings; B05 shows a three-section white-framed window; EX33 south view shows two separated openings. Group count, widths, sill/head heights and header/bearing zones must be resolved before new renders.', ['BRUCE09-F1-P03','BRUCE09-EXT-P02','BRUCE09-F2-P05','B05','EX33-B03']),
 ('F1-LIV-E', 'F1', 'Living room / east front gable', 'Retain accepted EX33 intent', 'Preserve five custom upper panes, three large lower panes and three short bottom panes; clear white-framed glazing, no added grids or brackets on this gable.', 'Use accepted front-gable geometry; verify interior ceiling and full pane pattern against EX33 rather than inventing a new upper window arrangement.', ['BRUCE09-EXT-P02','EX33-B02','B43']),
 ('F1-LIV-S', 'F1', 'Living room / fireplace flanking windows', 'Coordinate taller pair', 'Keep centered fireplace and balanced tall flanking windows, benches and drawers. Match the south exterior openings.', 'Small windows in Bruce sections and older interiors must not override the later tall-window intent. Sill/head dimensions, bench relationship and fireplace clearances remain to coordinate.', ['BRUCE09-F1-P03','EX33-B03','B42']),
 ('F1-B1-N', 'F1', 'Downstairs Bedroom 1 / north wall', 'Two taller openings · structure pending', 'Two taller windows, one on each side of the retained structural support zone. Match the intended height family with Bedroom 2 and Bedroom 1 bath.', 'Bruce sheet3 explicitly calls for a larger header for point load, LVL to be determined or change window. Post position, bearing widths and final opening sizes require designer resolution. Do not erase the support to make glazing continuous.', ['BRUCE09-F1-P03','EX33-B01','B48','B70']),
 ('F1-B1-W', 'F1', 'Downstairs Bedroom 1 / west bed wall and slider', 'Retain clear slider; no extra window', 'Preserve the bedroom slider and usable bed wall. No additional west bed-wall window.', 'Older K4 images include the screened-porch relationship. Coordinate the slider destination with the current exterior deck/porch revision before regenerating this room.', ['BRUCE09-F1-P03','EX33-B04','B17','B69']),
 ('F1-B2-N', 'F1', 'Downstairs Bedroom 2 / north glazing', 'Match taller-window family', 'Coordinate window height with downstairs Bedroom 1 and its bathroom; bronze regular sashes/grids, white exterior casings.', 'Verify exact north-wall position and finished sill/head heights from one opening schedule; older twin-bed images are not proof of revised window sizes.', ['BRUCE09-F1-P03','EX33-B01','B51']),
 ('F1-BATH-N', 'F1', 'Downstairs Bedroom 1 bath / north window', 'Match taller-window family', 'Match the agreed downstairs bedroom window height where fixtures and privacy allow.', 'Coordinate vanity/shower, privacy glazing, sill and head with the revised north elevation. Exact dimensions not released.', ['BRUCE09-F1-P03','EX33-B01','B54']),
 ('F1-KIT-W', 'F1', 'Kitchen / west glazed exterior door', 'Use current EX33 door intent', 'Full-glass navy kitchen door with grille matching the navy frame; keep its exterior position coordinated with kitchen circulation.', 'Older interior views show a kitchen slider/double opening and timber header. Door count, frame/opening width and swing must be reconciled with EX33 before replacement imagery.', ['BRUCE09-F1-P03','EX33-B04','B15','B16']),
 ('F1-ENTRY-E', 'F1', 'Front entry / door and sidelight', 'Coordinate inside and outside', 'Retain the accepted colored wood entry door and sidelight arrangement; check handedness from the interior and exterior.', 'Bruce shows a conventional panel door. Match the accepted door leaf, sidelight position and finish in foyer images; final product size and swing remain field/designer checks.', ['BRUCE09-EXT-P02','EX33-B02','B102']),
 ('F1-PORCH-W', 'F1', 'West screened porch / deck connection', 'Plan-versus-model conflict', 'Bruce sheet3 retains the existing screened porch; current EX33 rear view presents an open deck with the lower rear massing retained.', 'Confirm the exact porch removal/retention scope before using porch interiors as the proposed current design. Preserve existing imagery as reference.', ['BRUCE09-F1-P03','EX33-B04','B58','B69']),
 ('F1-INT-D', 'F1', 'Interior doors / hall and closets', 'Retain accepted interior scheme', 'Carry the current Craftsman door/trim language into both floors; retain existing approved double closet/pantry door functions.', 'Do not copy exterior grille/bronze finish to interior doors. Match actual room door locations and swings to the coordinated plan; furniture clearance checks remain necessary.', ['BRUCE09-F1-P03','B103','B104','B105']),
 ('F2-PLAN', 'F2', 'Upstairs room and door baseline', 'December 9 plan governs proposed layout', 'Two bedrooms, TWO bathrooms, closets, storage and hall around the retained stair. The large southwest bath is reached from Bedroom 1; the smaller north-side bath is reached from the hall.', 'Older planner notes describe one bath and existing-roof studies. Use printed sheet3 for room connections; later accepted exterior changes still require integration.', ['BRUCE09-F2-P03','BRUCE09-F2-P04','BRUCE09-F2-P05']),
 ('F2-B1-W', 'F2', 'Upstairs Bedroom 1 / west window group', 'Larger/grander west glazing', 'Retain the wider central west bedroom window group in EX33 and coordinate it with the proposed Bedroom 1 interior.', 'Locate the window within this room, with sill/head height and bed/furniture clearances. Check lower roof/bump-out clearance; vertical alignment is a design check, not a reason to move a room blindly.', ['BRUCE09-F2-P03','BRUCE09-EXT-P02','EX33-B04']),
 ('F2-B2-WN', 'F2', 'Upstairs Bedroom 2 / west and north windows', 'Coordinate both elevations', 'Keep the west window and north-side window shown in Bruce sheet3; match current exterior geometry and regular-window finishes.', 'Verify room-side location, roof/eave clearance and opening operation. Final bedroom egress/product compliance requires designer verification; no product size is inferred from a drawing code.', ['BRUCE09-F2-P03','BRUCE09-EXT-P02','EX33-B01','EX33-B04']),
 ('F2-PB-W', 'F2', 'Upstairs primary bath / west tub window', 'Single wider window', 'One wider west window above/near the freestanding tub, replacing earlier two-narrow-window studies. Retain the separate south bath window.', 'Bruce west elevation shows a small horizontal window; EX33 shows the later wider intent. Coordinate tub position, opening operation, privacy and the previously requested tub buffer.', ['BRUCE09-F2-P03','BRUCE09-EXT-P02','EX33-B05','RES31']),
 ('F2-PB-S', 'F2', 'Upstairs primary bath / south dormer window', 'Retain separate south opening', 'Keep a separate south-facing bath window, coordinated with the accepted bath-dormer roof and 24-inch overhang intent.', 'Bruce draws a paired south unit; current EX33 shows one glazed opening. Final unit division, size and sill/head height must be agreed before interior modeling.', ['BRUCE09-F2-P03','BRUCE09-EXT-P02','EX33-B03','EX33-B05']),
 ('F2-HB-N', 'F2', 'Upstairs hall bath / north window', 'Retain proposed opening', 'Include the smaller north-side bathroom and its north-facing window; use regular bronze sash/grids and white exterior casing.', 'Coordinate privacy glazing and fixture positions with Bruce sheet3 and the north elevation. Do not omit this room because older concepts had only one upstairs bath.', ['BRUCE09-F2-P03','EX33-B01']),
 ('F2-HALL-E', 'F2', 'Upstairs hall / east-facing upper glazing', 'Resolve front-rake integration', 'Coordinate hall glazing with the five custom upper panes retained in the accepted east/front gable composition.', 'Bruce floor plan and sections show hall openings and low/sloped roof conditions. Room-side ownership, shaped glazing, ceiling intersections and sightlines must be checked together; old loft renders are not the proposed hall.', ['BRUCE09-F2-P03','BRUCE09-F2-P04','EX33-B02','B19']),
 ('F2-ROOF-D', 'F2', 'Upstairs ceilings / stair and interior door heads', 'Sections required before rendering', 'Use Bruce sections A-E with the accepted roof revision to establish actual ceilings, slopes, dormer junctions, stair headroom and door heads.', 'The front hall section has low sloping geometry; other sections draw flat ceilings. Do not turn every room into a cathedral space or assume uniform eight-foot headroom. Structure and final heights remain designer inputs.', ['BRUCE09-F2-P04','BRUCE09-F2-P05']),
 ('EXT-FINISH', 'EXT', 'Whole-house window and door finishes', 'Accepted EX33 finish hierarchy', 'Regular main-house sashes and 2 x 2 grids per section: bronze; exterior outer casings: white. Front gable glazing/frames remain clear/white without new grids. Bedroom slider stays clear; kitchen door and grille navy.', 'Interior jamb/casing finish remains the interior scheme; exterior sash color does not authorize bronze interior trim. ADU openings remain their separate accepted scheme.', ['EX33-RES01','EX33-B02']),
 ('EXT-ROOF', 'EXT', 'Raised roof / dormer coordination', 'Accepted exterior intent; integrate sections', 'Preserve accepted north 30-inch projection, primary-bath 24-inch projection, deeper rakes/closed soffits and designated brackets. Maintain original living-room cathedral space.', 'Exterior ornament/overhang intent does not establish upstairs room headroom or structural attachment. Resolve the combined sections before certifying interior geometry.', ['EX33-RES01','BRUCE09-F2-P04']),
]

def main():
    text = VIEWER.read_text()
    match = re.search(r'(<script id="appdata"[^>]*>)(.*?)(</script>)', text, re.S)
    data = json.loads(match[2])
    baseline = {'count':len(data['photos']), 'records':{p['id']:sha(json.dumps(p,sort_keys=True).encode()) for p in data['photos']},
                'maps':{k:sha(json.dumps(data.get(k),sort_keys=True).encode()) for k in ['photoImages','blenderImages','photorealImages','resourceImages','plans','proposedPlans']}}
    if not (OUT/'BASELINE_HASHES.json').exists():
        (OUT/'BASELINE_HASHES.json').write_text(json.dumps(baseline,indent=2))
    rows = [dict(id=r[0],floor=r[1],area=r[2],status=r[3],direction=r[4],pending=r[5],sourceIds=r[6],widthInches=None,heightInches=None,sillAFFInches=None,headAFFInches=None,geometryVerified=False) for r in ROWS]
    release = dict(revision='OC01',date='2026-12-20',issue=44,scope='First- and second-floor interiors coordinated with exterior intent',
                   status='Design decisions reconciled; dimensions, structure and model integration pending',
                   sourceBaseline='398def1',rows=rows,newNativeRenders=0,newPhotoreals=0,
                   warning='Interior renderings predate this coordination. Openings, doors and upstairs geometry have not yet been refreshed or certified against the December 9 plans and EX33. Dining glazing is to be larger and taller; exact dimensions remain proposed.',
                   documentUrl='assets/opening-coordination-r01/43_Cedar_Opening_Coordination_OC01.html')
    data['openingCoordinationRelease'] = release
    data['proposalNotes']=[n for n in data['proposalNotes'] if n['area']!='Dining windows · big and bold']
    data['proposalNotes'].append(dict(area='Dining windows · big and bold',detail='Owner direction, December 20: enlarge the dining glazing with a larger, taller, more emphatic composition. Current interior/exterior views differ; final grouping, dimensions and header zones remain to coordinate. See the opening schedule below.'))
    data['floorProposalNotes']['F2'] = [
        dict(area='Proposed upstairs · December 9 drawing baseline',detail='Bruce sheet3 shows two bedrooms and TWO bathrooms, with closets/storage and hall around the stair. Use the drawings below for the proposed room layout. The old Blender navigation map and loft renders do not represent this proposed arrangement.'),
        dict(area='Interior and exterior openings',detail='Match the west bedroom group, single wider west primary-bath window, separate south bath window, north bedroom/bath windows and east hall glazing through the shared opening schedule. Sizes, ceiling intersections and structural details remain unresolved where flagged.'),
        dict(area='Ceilings and doors',detail='Use printed sections5/6 and current exterior roof intent together. Check the low front-hall roof, stair headroom and every door swing before new renders; do not assume uniform ceiling heights.')]
    ext = data['floorProposalNotes']['EXT']
    # Recover the utility addendum that a previous release accidentally extended as characters.
    chars=''.join(i for i in ext if isinstance(i,str))
    data['floorProposalNotes']['EXT']=[i for i in ext if isinstance(i,dict)]
    if chars.strip(): data['floorProposalNotes']['EXT'].append(dict(area='Current utilities · U20',detail=chars.strip()))
    for item in data['floorProposalNotes']['EXT']:
        if item['area']=='Latest utility plan': item['detail']='Use current U20 resource sheets and the five-service addendum. Four aboveground tanks at the northwest ADU; retained generator south of house. Buried tank concept superseded.'
    data['floorProposalNotes']['EXT']=[n for n in data['floorProposalNotes']['EXT'] if n['area']!='Interior / exterior opening coordination · OC01']
    data['floorProposalNotes']['EXT'].append(dict(area='Interior / exterior opening coordination · OC01',detail='The shared schedule below reconciles both interior floors with accepted EX33 intent. Dining windows are to be big and bold. Original Bruce drawings remain dated references; unresolved opening sizes and model mismatches are explicitly flagged.'))
    text=text[:match.start(2)]+json.dumps(data,separators=(',',':')).replace('</','<\\/')+text[match.end(2):]
    if '    renderCoordination();' not in text:
        text=text.replace("    renderGallery(list);\n", "    renderCoordination();\n    renderGallery(list);\n",1)
    marker='  // A single overlay history entry'
    js='''  function renderCoordination() {
    let box = document.getElementById('openingCoordination');
    if (!box) { box = document.createElement('section'); box.id = 'openingCoordination'; document.querySelector('.main').before(box); }
    const release = data.openingCoordinationRelease;
    const supported = ['F1','F2','EXT'].includes(state.floor);
    const relevant = state.stage === 'Proposed · Layout' || state.stage === 'Proposed · Render' || state.stage === 'Proposed · Photoreal';
    box.replaceChildren(); box.hidden = !release || !supported || !relevant;
    if (box.hidden) return;
    const h = document.createElement('h2'); h.textContent = 'Windows, doors and interior coordination · ' + release.revision;
    const p = document.createElement('p'); p.textContent = state.stage === 'Proposed · Layout' ? release.status + '. Dining windows: big and bold.' : release.warning;
    const a = document.createElement('a'); a.className = 'document-link'; a.href = release.documentUrl; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Open complete coordination schedule and source references';
    box.append(h,p,a);
    if (state.stage !== 'Proposed · Layout') return;
    const wrap = document.createElement('div'); wrap.className = 'coord-table-wrap';
    const table = document.createElement('table'); table.className = 'coord-table';
    const head = document.createElement('thead'); const tr = document.createElement('tr');
    for (const label of ['Area / opening','Direction','Still to resolve','Sources']) { const th = document.createElement('th'); th.textContent = label; th.scope='col'; tr.append(th); } head.append(tr); table.append(head);
    const body = document.createElement('tbody');
    for (const row of release.rows.filter(r => state.floor === 'EXT' || r.floor === state.floor || r.floor === 'EXT')) {
      const tr = document.createElement('tr');
      for (const value of [row.area + ' · ' + row.status,row.direction,row.pending]) { const td=document.createElement('td'); td.textContent=value; tr.append(td); }
      const td=document.createElement('td');
      for (const id of row.sourceIds) if (byId.has(id)) td.append(makeButton(id,()=>openPhoto(id,[id])));
      tr.append(td); body.append(tr);
    }
    table.append(body); wrap.append(table); box.append(wrap);
  }

'''
    assert marker in text
    text=re.sub(r'  /\* OC01 START \*/.*?  /\* OC01 END \*/\n', '', text, flags=re.S)
    text=text.replace(marker,'  /* OC01 START */\n'+js+'  /* OC01 END */\n'+marker,1)
    css='''#openingCoordination{margin:18px 0;padding:18px;border:1px solid #acbdc7;border-radius:12px;background:#f6f8f8}#openingCoordination[hidden]{display:none}#openingCoordination h2{font-size:20px;margin:0 0 10px}#openingCoordination p{line-height:1.5}.coord-table-wrap{overflow-x:auto}.coord-table{border-collapse:collapse;width:100%;font-size:14px;min-width:700px}.coord-table th,.coord-table td{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #cbd5db;line-height:1.5}.coord-table th{background:#e5edf0}.coord-table button{display:block;margin-bottom:5px;font-size:12px;min-height:36px}.coord-table td:first-child{font-weight:600;width:18%}.coord-table td:last-child{width:14%}'''
    text=re.sub(r'/\* OC01 CSS \*/.*?/\* OC01 CSS END \*/','',text,flags=re.S)
    text=text.replace('</style>','/* OC01 CSS */'+css+'/* OC01 CSS END */</style>',1)
    if "params.get('photo')" not in text:
        text=text.replace('  render();\n})();', "  render();\n  const requestedPhoto = params.get('photo');\n  if (requestedPhoto && byId.has(requestedPhoto)) openPhoto(requestedPhoto, [requestedPhoto]);\n})();",1)
    if 'Historical Blender navigation study only: it predates' not in text:
        text=text.replace('    const src=prop || data.plans?.[state.floor];', "    if (prop && state.floor === 'F2' && data.openingCoordinationRelease) $('mapFoot').textContent='Historical Blender navigation study only: it predates the December 9 TWO-bedroom/TWO-bath proposal. Open Proposed Layout for the architectural plan and OC01 opening schedule. Proposed interior geometry has not been rebuilt.';\n    const src=prop || data.plans?.[state.floor];",1)
    VIEWER.write_text(text)
    (OUT/'SCHEDULE.json').write_text(json.dumps(release,indent=2))
    ASSETS.mkdir(parents=True,exist_ok=True)
    esc=html.escape
    source=lambda id: '../bruce-drawings-20261209/43_Cedar_Drafter_2026-12-09.pdf#page='+str(next((p.get('documentPage',1) for p in data['photos'] if p['id']==id),1)) if id.startswith('BRUCE09') else '../../?floor='+next(p['floor'] for p in data['photos'] if p['id']==id)+'&stage='+('render' if id.startswith(('B','EX33-B')) else 'resources' if 'RES' in id else 'photoreal')+'&photo='+id
    sections=[]
    for floor,label in [('F1','First-floor interiors'),('F2','Second-floor interiors'),('EXT','Shared exterior rules')]:
        body=''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in [r['id']+' · '+r['area'],r['status'],r['direction'],r['pending']])+'<td>'+''.join('<a href="'+esc(source(i),quote=True)+'">'+esc(i)+'</a><br>' for i in r['sourceIds'])+'</td></tr>' for r in rows if r['floor']==floor)
        sections.append('<h2>'+label+'</h2><div class="scroll"><table><thead><tr><th>Opening / area</th><th>Status</th><th>Coordinated intent</th><th>Open checks</th><th>References</th></tr></thead><tbody>'+body+'</tbody></table></div>')
    report='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>43 Cedar · OC01 opening coordination</title><style>body{font:16px/1.55 system-ui;color:#183142;margin:32px;max-width:1500px}h1{font-size:30px}h2{margin-top:40px}.notice{padding:18px;background:#eef3f5;border-left:5px solid #6e8b9a}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;min-width:900px}th,td{padding:12px;text-align:left;vertical-align:top;border:1px solid #ccd7dd}th{background:#e8f0f3}a{color:#174f72}@media print{body{font-size:10px;margin:12px}table{min-width:0}tr{break-inside:avoid}a{color:inherit}}</style><h1>43 Cedar · Windows, doors and interior coordination</h1><p>OC01 · December 20, 2026 · First and second floors + exterior</p><p class="notice">'+esc(release['status'])+'. '+esc(release['warning'])+'</p><p><b>Source order:</b> Bruce December 9 plan/sections establish the proposed room arrangement; later owner-approved EX33 changes establish exterior design intent; the December 20 dining-window request supersedes the small dining-window direction. Conflicts remain explicit until one combined model is checked. Original drawings have not been altered.</p><p><b>Dimensions:</b> no opening widths, heights, sill/head elevations or structural member sizes are issued by this reconciliation. Drawing product codes are not converted into guessed sizes. Accepted intent does not certify construction details.</p>'+''.join(sections)+'<h2>Render sequence</h2><ol><li>Resolve flagged grouping, dimensions, structure and porch/door conflicts.</li><li>Integrate both floors and exterior into the same model; verify windows from inside and outside.</li><li>Render an upstairs overhead, both bedrooms, both baths and landing; refresh affected downstairs views.</li><li>Generate photoreal only from checked current native references, preserving openings and camera geometry.</li></ol></html>'
    (ASSETS/'43_Cedar_Opening_Coordination_OC01.html').write_text(report)
    (OUT/'ASSET_MANIFEST.json').write_text(json.dumps({'issue':44,'assets':[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in [ASSETS/'43_Cedar_Opening_Coordination_OC01.html',OUT/'SCHEDULE.json']]},indent=2))
    print(json.dumps({'recordsPreserved':len(data['photos']),'scheduleRows':len(rows),'newRenders':0,'newPhotoreals':0}))

if __name__=='__main__': main()
