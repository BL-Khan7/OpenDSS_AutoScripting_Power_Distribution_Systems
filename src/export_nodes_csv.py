"""Export nodes.geojson to a CSV compatible with OpenDSS bus names.
"""
from pathlib import Path
import json

ROOT = Path(__file__).parent.parent
NODE_GEOJSON = ROOT / 'data' / 'processed' / 'nodes.geojson'
OUT = ROOT / 'dss' / 'results' / 'nodes.csv'

def main():
    if not NODE_GEOJSON.exists():
        print(f"nodes.geojson not found: {NODE_GEOJSON}")
        return 1
    data = json.loads(NODE_GEOJSON.read_text())
    feats = data.get('features', [])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', encoding='utf8') as f:
        f.write('bus,osmid,lon,lat\n')
        for feat in feats:
            props = feat.get('properties', {})
            geom = feat.get('geometry', {})
            coords = geom.get('coordinates', [None, None])
            lon, lat = coords[0], coords[1]
            osmid = props.get('osmid')
            bus = f'N_{osmid}' if osmid is not None else ''
            f.write(f'{bus},{osmid},{lon},{lat}\n')
    print(f'Wrote {OUT}')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
