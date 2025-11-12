from pathlib import Path


def map_results(geodata_path: str, results_csv: str, out_html: str):
    print('Placeholder: map_results')


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--geo', default='data/processed/connected.geojson')
    p.add_argument('--res', default='dss/results.csv')
    p.add_argument('--out', default='webmaps/results_map.html')
    args = p.parse_args()
    map_results(args.geo, args.res, args.out)
