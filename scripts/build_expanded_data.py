"""Build a bounded, genuine CC0 extract from an official ListenBrainz dump.
No synthetic listens; stream tar members without extracting filesystem paths.
Run with the project's Python plus zstandard and requests installed.
"""
import json, time, hashlib, tarfile, random
from pathlib import Path
import requests, zstandard, pandas as pd
ROOT=Path(__file__).resolve().parents[1]
URL='https://data.metabrainz.org/pub/musicbrainz/listenbrainz/incremental/listenbrainz-dump-2828-20261204-000003-incremental/listenbrainz-listens-dump-2828-20261204-000003-incremental.tar.zst'
LIMIT=1_000_000

def main():
    rows=[]; scanned=0; skipped=0; valid=0; rng=random.Random(576); source_headers={}
    digest=hashlib.sha256()
    class Reader:
        def read(self,n=-1):
            b=response.raw.read(n); digest.update(b); return b
    expected=requests.get(URL+".sha256",timeout=30).text.strip().split()[0]
    with requests.get(URL,stream=True,timeout=90,headers={'User-Agent':'DSO576-DiscoveryAtlas-Final/1.0 (https://github.com/lewisli1027/dso576-group-project)'}) as response:
        response.raise_for_status()
        with zstandard.ZstdDecompressor().stream_reader(Reader()) as z:
            with tarfile.open(fileobj=z,mode='r|') as archive:
                for member in archive:
                    if not member.isfile():continue
                    file=archive.extractfile(member)
                    if not member.name.endswith('.listens'):
                        if member.size<10000:source_headers[Path(member.name).name]=file.read().decode('utf8','replace')
                        continue
                    for line in file:
                        scanned+=1
                        event=json.loads(line); md=event.get('track_metadata',{}); ai=md.get('additional_info',{}); mapping=md.get('mbid_mapping',{})
                        username=event.get('user_name'); ts=event.get('timestamp',event.get('listened_at')); artist=md.get('artist_name'); title=md.get('track_name')
                        if not username or not ts or not artist or not title:skipped+=1;continue
                        msid=event.get('recording_msid') or 'name:'+hashlib.sha256((artist+'|'+title).casefold().encode()).hexdigest()
                        valid+=1
                        slot=len(rows) if len(rows)<LIMIT else rng.randrange(valid)
                        if slot>=LIMIT:continue
                        mbids=mapping.get('artist_mbids') or ai.get('artist_mbids') or []
                        if not isinstance(mbids,list):mbids=[]
                        mbids=json.dumps(mbids)
                        row=[username,str(ts),title,artist,md.get('release_name',''),msid,mbids,mapping.get('recording_mbid') or ai.get('recording_mbid',''),mapping.get('release_mbid') or ai.get('release_mbid',''),'',mbids]
                        if len(rows)<LIMIT:rows.append(row)
                        else:rows[slot]=row
                        if scanned%500000==0:print('SCANNED',scanned,'SAMPLED',len(rows),flush=True)
            while z.read(1024*1024):pass
        while response.raw.read(1024*1024):pass
    if digest.hexdigest()!=expected:raise RuntimeError('Official compressed dump checksum mismatch')
    cols=['username','listened_at','track_name','artist_name','release_name','recording_msid','artist_mbids','recording_mbid','release_mbid','listened_at_utc','artist_mbids_parsed']
    df=pd.DataFrame(rows,columns=cols).fillna('')
    df=df.drop_duplicates(['username','listened_at','recording_msid']).reset_index(drop=True)
    df['listened_at_utc']=pd.to_datetime(pd.to_numeric(df.listened_at),unit='s',utc=True).map(lambda x:x.isoformat())
    if df.username.nunique()<100:raise RuntimeError('Insufficient listener diversity; do not publish')
    path=ROOT/'data/listens.parquet'; df.to_parquet(path,index=False,compression='zstd')
    meta={'source_url':URL,'license':'CC0-1.0','acquired_utc':pd.Timestamp.now(tz='UTC').isoformat(),'selection':'Uniform reservoir sample (Algorithm R, seed 576), up to 1,000,000 real events across the COMPLETE official daily submission dump, then exact-event deduplication. Not a representative sample of the full ListenBrainz population; imported histories and one submission day can be biased. No per-listener cap.','rows':len(df),'listeners':df.username.nunique(),'start':df.listened_at_utc.min(),'end':df.listened_at_utc.max(),'scanned':scanned,'valid_source_events':valid,'sampling_seed':576,'official_dump_sha256':expected,'download_sha256':digest.hexdigest(),'largest_listener_share':float(df.username.value_counts().iloc[0]/len(df)),'top5_listener_share':float(df.username.value_counts().head(5).sum()/len(df)),'excluded_invalid_or_exact_duplicate':skipped,'parquet_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'dump_headers':source_headers}
    (ROOT/'data/manifest.json').write_text(json.dumps(meta,indent=2))
    print(json.dumps({k:v for k,v in meta.items() if k!='dump_headers'},indent=2),flush=True)
if __name__=='__main__':main()
