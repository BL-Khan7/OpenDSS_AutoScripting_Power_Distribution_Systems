"""
03_export_opendss.py

Export synthesized network to OpenDSS text files (Master.dss, Lines.dss, Loads.dss, Transformers.dss)
"""
from pathlib import Path


def export_to_dss(synthesized_data_path: str, out_dir: str):
    print('Placeholder: export_to_dss')


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--in', dest='infile', default='dss/synth.pq')
    p.add_argument('--out', default='dss')
    args = p.parse_args()
    export_to_dss(args.infile, args.out)
