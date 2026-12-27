# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Open Tool contributors
import argparse,json,sys
from pathlib import Path
from . import core
from .io import load_json,load_csv,save_json,save_csv,save_text,output_path

def parser():
    p=argparse.ArgumentParser(description='Buffer GeoJSON geometries in an explicitly selected projected CRS and transform the results back.')
    p.add_argument("input",help="Local input file or directory; see README for the expected format.")
    p.add_argument("-o","--output",required=True,help="Output path; JSON/text tools accept - for stdout.")
    p.add_argument("--overwrite",action="store_true",help="Explicitly replace the requested output if it exists.")
    p.add_argument('--distance',type=float,required=True,help='Buffer distance in metres; negative values are allowed where geometry supports them.')
    p.add_argument('--working-crs',required=True,help='Suitable projected CRS with metre axes.')
    p.add_argument('--source-crs',default='EPSG:4326')
    return p

def main(argv=None):
    p=parser();a=p.parse_args(argv)
    try:
        result=core.buffer_features(load_json(a.input),a.distance,a.working_crs,a.source_crs)
        save_json(result,a.output,a.overwrite)
        return 0
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print("Error: "+str(exc),file=sys.stderr);return 2
