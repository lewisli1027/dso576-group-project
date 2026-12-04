"""Bounded-memory analytical queries over the full expanded Parquet extract.
Same M4 definitions; no listener/sample downsampling in response to controls.
"""
from pathlib import Path
from contextlib import contextmanager
import tempfile
import json, hashlib
import duckdb
import numpy as np
import pandas as pd
import kpi_analysis as kpi

PATH=Path(__file__).resolve().parent/'data/analysis.parquet'

def literal(value): return "'"+str(value).replace("'","''")+"'"

@contextmanager
def connection(start=None,end=None,users=None,path=PATH):
    with tempfile.TemporaryDirectory(prefix='atlas-sql-') as temp:
        con=duckdb.connect()
        con.execute("SET TimeZone='UTC'")
        con.execute("SET memory_limit='384MB'")
        con.execute('SET threads=2')
        con.execute('SET temp_directory='+literal(temp))
        condition=['true']
        if start is not None:condition.append('listened_at_utc >= TIMESTAMPTZ '+literal(pd.Timestamp(start,tz='UTC').isoformat()))
        if end is not None:condition.append('listened_at_utc < TIMESTAMPTZ '+literal((pd.Timestamp(end,tz='UTC')+pd.Timedelta(days=1)).isoformat()))
        if users is not None:condition.append('username IN ('+','.join(map(literal,users))+')' if users else 'false')
        con.execute('CREATE VIEW selected AS SELECT * FROM read_parquet('+literal(path)+') WHERE '+' AND '.join(condition))
        con.execute('CREATE VIEW rows AS SELECT * FROM selected WHERE is_countable AND artist_key IS NOT NULL')
        try:yield con
        finally:con.close()

def users_and_dates():
    with connection() as c:
        users=c.execute('SELECT DISTINCT username FROM selected ORDER BY username').df().username.tolist()
        dates=c.execute('SELECT min(listen_day),max(listen_day) FROM selected').fetchone()
    return users,dates[0].date(),dates[1].date()

def selection(start,end,users=None,path=PATH,use_precomputed=True):
    if use_precomputed and Path(path)==PATH and users is None:
        cached = read_default(start,end)
        if cached is not None: return cached
    with connection(start,end,users,path) as c:
        total,countable,nusers=c.execute('SELECT count(*),count(*) FILTER (WHERE is_countable),count(DISTINCT username) FROM selected').fetchone()
        if not total:return {'empty':True}
        c.execute('''CREATE TEMP TABLE windows AS SELECT username,max(listened_at_utc) last_time FROM selected WHERE is_countable GROUP BY username''')
        c.execute('''CREATE TEMP TABLE bases AS SELECT artist_id,username,count(*) countable_listens,count(DISTINCT recording_msid) distinct_tracks,count(DISTINCT listen_day) active_days,min(listened_at_utc) first_listen_utc,max(listened_at_utc) last_listen_utc,min(listen_day) first_day FROM rows GROUP BY artist_id,username''')
        c.execute('''CREATE TEMP TABLE bounds AS SELECT b.*,first_day+INTERVAL 1 DAY return_start,w.last_time return_end,(first_day+INTERVAL 1 DAY)+(w.last_time-(first_day+INTERVAL 1 DAY))/2 return_mid FROM bases b JOIN windows w USING(username)''')
        pairs=c.execute('''SELECT b.*,min(r.listen_day) FILTER(WHERE r.listen_day>b.first_day) second_day,count(*) FILTER(WHERE r.listened_at_utc>=b.return_start) return_listens,count(*) FILTER(WHERE r.listened_at_utc>=b.return_start AND r.listened_at_utc>=b.return_mid) late_return_listens FROM bounds b JOIN rows r USING(artist_id,username) GROUP BY ALL''').df()
        pairs['returned']=pairs.active_days>=2
        pairs['multi_track']=pairs.distinct_tracks>=2
        pairs['days_to_return']=(pairs.second_day-pairs.first_day).dt.days
        pairs['expected_late_share']=np.nan
        groups=pairs.groupby('username',observed=True).groups
        for user,times in c.execute('SELECT username,list(epoch_us(listened_at_utc) ORDER BY listened_at_utc) FROM selected WHERE is_countable GROUP BY username').fetchall():
            if user not in groups:continue
            idx=groups[user]; t=np.asarray(times,dtype='int64')
            start_us=pairs.loc[idx,'return_start'].astype('int64').to_numpy() # DuckDB timestamps are microseconds
            mid_us=pairs.loc[idx,'return_mid'].astype('int64').to_numpy()
            if str(pairs.return_start.dtype).startswith('datetime64[ns'):start_us//=1000;mid_us//=1000
            denominator=len(t)-np.searchsorted(t,start_us)
            late=len(t)-np.searchsorted(t,mid_us)
            with np.errstate(divide='ignore',invalid='ignore'):pairs.loc[idx,'expected_late_share']=np.where(denominator>0,late/denominator,np.nan)
        valid=(pairs.return_listens>=3)&((pairs.return_end-pairs.return_start)>=pd.Timedelta(days=2))
        pairs['return_momentum']=(pairs.late_return_listens/pairs.return_listens-pairs.expected_late_share).where(valid)
        pairs['expected_late']=pairs.expected_late_share*pairs.return_listens
        c.register('py_pairs',pairs)
        artists=c.execute('''WITH a AS (SELECT artist_id,count(*) countable_listens,count(DISTINCT recording_msid) distinct_tracks,min(listened_at_utc) first_listen_utc,max(listened_at_utc) last_listen_utc FROM rows GROUP BY artist_id),p AS (SELECT artist_id,count(*) unique_listeners,sum(returned::INT) returning_listeners,avg(active_days) avg_active_days,avg(multi_track::INT) multi_track_rate,median(days_to_return) median_days_to_return,count(return_momentum) momentum_pairs,(sum(late_return_listens) FILTER(WHERE return_momentum IS NOT NULL)-sum(expected_late) FILTER(WHERE return_momentum IS NOT NULL))/nullif(sum(return_listens) FILTER(WHERE return_momentum IS NOT NULL),0) return_momentum FROM py_pairs GROUP BY artist_id) SELECT a.*,p.* EXCLUDE(artist_id) FROM a JOIN p USING(artist_id)''').df()
        names=c.execute('''WITH flagged AS (SELECT artist_id,artist_name_clean,n_credited_artists,max((n_credited_artists=1)::INT) OVER(PARTITION BY artist_id) has_single FROM rows),counts AS (SELECT artist_id,artist_name_clean,count(*) n FROM flagged WHERE has_single=0 OR n_credited_artists=1 GROUP BY ALL) SELECT artist_id,artist_name_clean FROM counts QUALIFY row_number() OVER(PARTITION BY artist_id ORDER BY n DESC,artist_name_clean)=1''').df().set_index('artist_id').artist_name_clean
        artists['display_name']=artists.artist_id.map(names)
        artists['artist_mbid']=artists.artist_id.where(~artists.artist_id.str.startswith('name:'))
        artists['return_rate']=artists.returning_listeners/artists.unique_listeners
        artists['listens_per_listener']=artists.countable_listens/artists.unique_listeners
        artists=kpi.rank_artists(artists).sort_values('rank').reset_index(drop=True)
        pairs['display_name']=pairs.artist_id.map(names)
        listeners=c.execute('''SELECT username,min(listened_at_utc) first_listen,max(listened_at_utc) last_listen,count(*) total_listens,count(DISTINCT listen_day) active_days,count(DISTINCT artist_name) unique_artists,count(DISTINCT track_name) unique_tracks,count(DISTINCT release_name) unique_releases FROM selected GROUP BY username ORDER BY total_listens DESC,username''').df()
        listeners['observation_days']=(listeners.last_listen.dt.normalize()-listeners.first_listen.dt.normalize()).dt.days+1
        listeners['listens_per_active_day']=(listeners.total_listens/listeners.active_days).round(2)
        listeners['repeat_listen_pct']=((listeners.total_listens-listeners.unique_tracks)/listeners.total_listens*100).round(2)
        daily=c.execute('''SELECT username,CAST(listen_day AS TIMESTAMP) date,count(*) total_listens,count(DISTINCT artist_name) unique_artists FROM selected GROUP BY ALL ORDER BY date,username''').df()
        coverage=c.execute("SELECT CAST(date_trunc('month',listen_day) AS TIMESTAMP) AS observation_month,count(DISTINCT username) active_listeners FROM selected GROUP BY 1 ORDER BY 1").df().rename(columns={"observation_month":"month"})
        headline={'listeners':nusers,'artists':len(artists),'countable_listens':countable,'total_listens':total,'listener_artist_pairs':len(pairs),'pair_return_rate':float(pairs.returned.mean()),'pct_artists_with_return':float((artists.returning_listeners>0).mean()),'artists_with_momentum':int(artists.return_momentum.notna().sum())}
        return {'empty':False,'artists':artists,'pairs':pairs,'headline':headline,'listeners':listeners,'daily':daily,'coverage':coverage,'scope':(start,end,users)}

def artist_rows(scope,artist_id,path=PATH):
    with connection(*scope,path=path) as c:
        return c.execute('SELECT * FROM selected WHERE artist_id=? ORDER BY listened_at_utc',[artist_id]).df()

def detail(data,artist_id,path=PATH):
    rows=artist_rows(data['scope'],artist_id,path)
    valid=rows.loc[rows.is_countable & rows.artist_key.notna()]
    tracks=(valid.groupby('recording_msid').agg(track_name=('track_name_clean',lambda x:x.mode().iloc[0]),countable_listens=('listen_id','size'),listeners=('username','nunique'),first_listen_utc=('listened_at_utc','min'),last_listen_utc=('listened_at_utc','max')).reset_index().sort_values(['countable_listens','track_name'],ascending=[False,True]))
    result=kpi.ArtistDetail(data['artists'].set_index('artist_id',drop=False).loc[artist_id],data['pairs'].loc[data['pairs'].artist_id==artist_id].reset_index(drop=True),tracks)
    return result,rows

def mbid_rows(scope,artist_id,path=PATH):
    """M5 uses every event's own MBID credits, including secondary credits.
    This differs intentionally from M4's first-credit/name-fallback identity.
    """
    with connection(*scope,path=path) as c:
        return c.execute('SELECT * FROM selected WHERE json_contains(artist_mbids_parsed,to_json(?::VARCHAR)) ORDER BY listened_at_utc',[artist_id]).df()


def read_default(start,end):
    folder=PATH.parent/'default'
    try:
        meta=json.loads((folder/'manifest.json').read_text())
        source=json.loads((PATH.parent/'manifest.json').read_text())
        if [str(start),str(end)]!=meta['dates'] or meta['analysis_sha256']!=source['derived_sha256']:return None
        if meta.get('calculation_sha256')!=calculation_fingerprint():return None
        if hashlib.sha256(PATH.read_bytes()).hexdigest()!=meta['analysis_sha256']:return None
        result={'empty':False,'headline':meta['headline'],'scope':(start,end,None)}
        for key,digest in meta['files'].items():
            file=folder/(key+'.parquet')
            if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:return None
            result[key]=pd.read_parquet(file)
        return result
    except (FileNotFoundError,KeyError,json.JSONDecodeError):return None


def calculation_fingerprint():
    return hashlib.sha256(Path(__file__).read_bytes()+Path(kpi.__file__).read_bytes()).hexdigest()
