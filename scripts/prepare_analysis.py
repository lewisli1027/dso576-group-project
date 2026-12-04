"""Derive original M4 identity/countability rules once, not per browser request."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pandas as pd
import kpi_analysis as k

def main():
    raw=pd.read_parquet(ROOT/'data/listens.parquet')
    data=k.derive_columns(raw.replace('',pd.NA))
    data.to_parquet(ROOT/'data/analysis.parquet',index=False,compression='zstd')
    m=json.loads((ROOT/'data/manifest.json').read_text())
    m['derived_sha256']=hashlib.sha256((ROOT/'data/analysis.parquet').read_bytes()).hexdigest()
    m['own_artist_mbid_rows']=int(raw.artist_mbids_parsed.ne('[]').sum())
    m['own_recording_mbid_rows']=int(raw.recording_mbid.ne('').sum())
    m['countable_listens']=int(data.is_countable.sum())
    m['artist_ids']=data.artist_id.nunique()
    m['daily_counts']=data.groupby('listen_day').size().sort_index().rename_axis('day').reset_index(name='listens').assign(day=lambda x:x.day.astype(str)).to_dict('records')
    m['sample_exact_duplicates_removed']=1000000-len(raw)
    (ROOT/'data/manifest.json').write_text(json.dumps(m,indent=2))
    print(json.dumps({k:m[k] for k in ['rows','listeners','countable_listens','artist_ids','largest_listener_share','top5_listener_share']},indent=2),flush=True)
if __name__=='__main__':main()
