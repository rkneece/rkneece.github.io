from pathlib import Path
import hashlib, json, re
root = Path(__file__).resolve().parents[2]
folder = Path(__file__).resolve().parent
data = json.loads(re.search(r'<script id="appdata"[^>]*>(.*?)</script>', (root/'sites/43cedar/interactive_map/index.html').read_text(), re.S)[1])
baseline = json.loads((folder/'BASELINE_HASHES.json').read_text())
digest = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()
by_id = {p['id']: p for p in data['photos']}
for id_, expected in baseline['records'].items():
    assert digest(by_id[id_]) == expected, f'Changed original record: {id_}'
for key, expected in baseline['maps'].items():
    value = data[key]
    if key == 'resourceImages':
        value = {k: v for k, v in value.items() if not k.startswith('BRUCE09-') and k not in data.get('woodSillTrimRelease',{}).get('records',[]) and k not in data.get('h02bResourceRelease',{}).get('records',[])}
    if key in ('blenderImages','photorealImages'):
        value = {k:v for k,v in value.items() if k not in data.get('openingCoordinationRelease',{}).get('workingNativeIds',[])+data.get('openingCoordinationRelease',{}).get('workingPhotorealIds',[])+data.get('upstairsUP01Release',{}).get('nativeIds',[])+data.get('upstairsUP01Release',{}).get('photorealIds',[])}
    assert digest(value) == expected, f'Changed original map or image reference: {key}'
print(f"PRESERVATION PASS: all {baseline['count']} previous records and all original images/navigation maps unchanged")

