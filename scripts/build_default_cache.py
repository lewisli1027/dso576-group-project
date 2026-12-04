"""Precompute the full-data view; custom filters continue querying all selected events."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import final_backend as f

def main():
    _,start,end=f.users_and_dates()
    result=f.selection(start,end,None,use_precomputed=False)
    folder=ROOT/'data/default';folder.mkdir(exist_ok=True)
    meta={'dates':[str(start),str(end)],'calculation_sha256':f.calculation_fingerprint(),'analysis_sha256':hashlib.sha256(f.PATH.read_bytes()).hexdigest(),'headline':result['headline'],'files':{}}
    for key in ['artists','pairs','listeners','daily','coverage']:
        p=folder/(key+'.parquet');result[key].to_parquet(p,index=False,compression='zstd');meta['files'][key]=hashlib.sha256(p.read_bytes()).hexdigest()
    (folder/'manifest.json').write_text(json.dumps(meta,indent=2))
    print('Built full-data cache',meta['headline'],flush=True)
if __name__=='__main__':main()
