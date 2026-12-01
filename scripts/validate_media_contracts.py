#!/usr/bin/env python3
"""Validate media contracts locally, without external calls."""
import argparse, json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]

def validate(kind, data):
    schema=json.loads((ROOT/'schemas'/f'media-{kind}.schema.json').read_text())
    Draft202012Validator(schema).validate(data)
    if kind=='storyboard':
        prev=0; seen=set()
        for shot in data['shots']:
            if shot['shot_id'] in seen or shot['start_ms']!=prev or shot['end_ms']<=shot['start_ms']:
                raise ValueError('duplicate ID, gap, overlap, or nonpositive duration')
            prev=shot['end_ms']; seen.add(shot['shot_id'])
        if prev!=data['duration_ms']: raise ValueError('duration mismatch')
    if kind=='assets':
        ids=[x['asset_id'] for x in data['assets']]
        if len(set(ids))!=len(ids): raise ValueError('duplicate asset ID')
    if kind in ('handoff','qa'):
        for check in data['checks']:
            if check['status']=='pass' and not check['evidence'].strip(): raise ValueError('pass requires evidence')
    return True

def release_ready(checks):
    required=[c for c in checks if c['required']]
    return bool(required) and all(c['status']=='pass' and c['evidence'].strip() for c in required)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['handoff','storyboard','assets','qa']);p.add_argument('file',type=Path);a=p.parse_args();validate(a.kind,json.loads(a.file.read_text()));print('Contract valid; this is not a media or publication approval.')
