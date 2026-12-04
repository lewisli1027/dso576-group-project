from datetime import date
from pathlib import Path
import pandas as pd
import numpy as np
import pytest
import kpi_analysis as k
import final_backend as f

@pytest.fixture(scope='module')
def archive(tmp_path_factory):
    df=k.load_listens(); p=tmp_path_factory.mktemp('sql')/'archive.parquet';df.to_parquet(p,index=False)
    return df,p

@pytest.mark.parametrize('start,end,users',[(date(2019,3,7),date(2026,9,21),None),(date(2019,7,23),date(2019,7,23),None),(date(2019,1,1),date(2026,12,31),['H-music'])])
def test_sql_matches_original_metrics(archive,start,end,users):
    df,p=archive; scope=k.filter_period(df,start,end,users); result=f.selection(start,end,users,p)
    a,pairs,summary=k.compute_kpis(scope)
    for key in ['listeners','artists','countable_listens','listener_artist_pairs','artists_with_momentum']:
        assert result['headline'][key]==summary['kpis'][key]
    cols=['countable_listens','unique_listeners','returning_listeners','return_rate','avg_active_days','distinct_tracks','median_days_to_return','return_momentum']
    actual=result['artists'].set_index('artist_id').sort_index()[cols]
    expected=a.set_index('artist_id').sort_index()[cols]
    pd.testing.assert_frame_equal(actual,expected,check_dtype=False,check_index_type=False,atol=1e-9)

@pytest.mark.parametrize('users',[[],['not-a-real-listener']])
def test_empty_scope(archive,users):
    assert f.selection(date(2012,1,1),date(2026,12,31),users,archive[1])['empty']

def test_inclusive_utc_day_independent_raw_count():
    day=date(2026,12,2)
    raw=pd.read_parquet('data/listens.parquet',columns=['listened_at','username'])
    ts=pd.to_numeric(raw.listened_at)
    begin=pd.Timestamp(day,tz='UTC').timestamp()
    expected=raw.loc[(ts>=begin)&(ts<begin+86400)]
    with f.connection(day,day) as c:
        count,users=c.execute('SELECT count(*),count(DISTINCT username) FROM selected').fetchone()
    assert count==len(expected) and users==expected.username.nunique()

def test_expanded_cohort_and_source_integrity():
    import json,hashlib
    m=json.loads(Path('data/manifest.json').read_text())
    assert m['rows']>=900000 and m['listeners']>=100
    assert hashlib.sha256(Path('data/listens.parquet').read_bytes()).hexdigest()==m['parquet_sha256']
    assert hashlib.sha256(Path('data/analysis.parquet').read_bytes()).hexdigest()==m['derived_sha256']
    users,first,last=f.users_and_dates()
    assert len(users)==m['listeners'] and str(first)==m['start'][:10] and str(last)==m['end'][:10]

def test_m5_includes_secondary_artist_credits(archive):
    import json,sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'member5-aggregations'))
    import aggregation_functions as m5
    df,path=archive
    credits=df.artist_mbids_parsed.map(m5.parse_artist_mbids)
    target=next(v[1] for v in credits if len(v)>1)
    all_events=m5.build_artist_listen_events(df)
    expected=m5.build_artist_engagement(all_events)
    expected=expected.loc[expected.artist_mbid==target].reset_index(drop=True)
    subset=f.mbid_rows((date(2019,1,1),date(2026,12,31),None),target,path)
    actual=m5.build_artist_engagement(m5.build_artist_listen_events(subset))
    actual=actual.loc[actual.artist_mbid==target].reset_index(drop=True)
    pd.testing.assert_frame_equal(actual,expected,check_dtype=False)

def test_precomputed_full_view_matches_live_query():
    users,start,end=f.users_and_dates()
    cached=f.read_default(start,end)
    assert cached is not None
    live=f.selection(start,end,None,use_precomputed=False)
    assert cached['headline']==live['headline']
    for key,sort in {'artists':['artist_id'],'pairs':['artist_id','username'],'listeners':['username'],'daily':['username','date'],'coverage':['month']}.items():
        pd.testing.assert_frame_equal(cached[key].sort_values(sort).reset_index(drop=True),live[key].sort_values(sort).reset_index(drop=True),check_dtype=False)

def test_precomputed_cache_rejects_changed_calculation(monkeypatch):
    _,start,end=f.users_and_dates()
    monkeypatch.setattr(f,'calculation_fingerprint',lambda:'different-calculation')
    assert f.read_default(start,end) is None
