from datetime import date
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

@pytest.fixture(autouse=True)
def expanded(monkeypatch):
    monkeypatch.delenv('ATLAS_ARCHIVE',raising=False)

def app():
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=90).run()
    assert not at.exception
    return at

def field(elements,label):return next(x for x in elements if x.label==label)

def test_expanded_default_and_audience_evidence():
    at=app()
    import json
    m=json.loads((Path(__file__).resolve().parents[1]/"data/manifest.json").read_text())
    assert at.tabs[0].metric[0].value==f"{m['listeners']:,}"
    assert at.tabs[0].metric[2].value==f"{m['countable_listens']:,}"
    assert at.tabs[0].dataframe[0].value.unique_listeners.min()>=5

def test_reversed_dates_are_not_silently_swapped():
    at=app()
    field(at.date_input,'Start date (UTC)').set_value(date(2026,12,3))
    field(at.date_input,'End date (UTC)').set_value(date(2026,12,2)).run()
    assert not at.exception
    assert any('Start date must be on or before' in x.value for x in at.error)
    assert not at.dataframe

def test_empty_dates_and_reset_recover():
    at=app()
    field(at.date_input,'Start date (UTC)').set_value(date(2030,1,1))
    field(at.date_input,'End date (UTC)').set_value(date(2030,1,2)).run()
    assert not at.exception and len(at.info)==4 and not at.dataframe
    field(at.button,'Reset dates and listeners').click().run()
    assert not at.exception and at.tabs[0].metric[0].value==app().tabs[0].metric[0].value

def test_no_listeners_clear_stale_results_and_reset():
    at=app();field(at.checkbox,'All listeners').uncheck().run()
    assert not at.exception and not at.dataframe
    assert sum('No listens in this period' in x.value for x in at.info)==3
    field(at.button,'Reset dates and listeners').click().run()
    assert at.tabs[0].metric[2].value==app().tabs[0].metric[2].value

def test_same_day_and_inclusive_end_update_every_view():
    at=app()
    field(at.date_input,'Start date (UTC)').set_value(date(2026,12,2))
    field(at.date_input,'End date (UTC)').set_value(date(2026,12,2)).run()
    assert not at.exception
    # This expected raw count is calculated without using the analytical backend.
    import pandas as pd
    raw=pd.read_parquet('data/listens.parquet',columns=['listened_at','username'])
    day=pd.to_numeric(raw.listened_at).floordiv(86400)
    expected=raw.loc[day==int(pd.Timestamp('2026-12-02',tz='UTC').timestamp())//86400]
    assert int(at.tabs[2].dataframe[0].value.total_listens.sum())==len(expected)
    assert at.tabs[0].metric[0].value==f'{expected.username.nunique():,}'

def test_single_listener_threshold_explains_and_recovers():
    at=app()
    field(at.checkbox,'All listeners').uncheck().run()
    import pandas as pd
    username=pd.read_parquet('data/default/listeners.parquet').iloc[10].username
    field(at.multiselect,'Listeners').set_value([username]).run()
    assert not at.exception
    assert at.tabs[0].metric[0].value=='1'
    assert any('exceeds your selected cohort (1)' in x.value for x in at.warning)
    assert any('No artists match these filters' in x.value for x in at.info)
    field(at.button,'Use a threshold for this listener selection').click().run()
    assert not at.exception and field(at.number_input,'Min listeners').value==1
    assert len(at.tabs[0].dataframe[0].value)>0
    assert not at.warning
