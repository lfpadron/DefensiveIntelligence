import json
import pytest
from defensive_intelligence.catalog import local_path
from defensive_intelligence.tracking_inputs import load_tracking_inputs


def test_metadata_integrity_and_same_revision(catalog_fixture,monkeypatch):
    root,snapshot,_=catalog_fixture
    tree=dict(snapshot['tree'],_source=snapshot['source'])
    path=local_path('11','tracking',snapshot['manifest'],root);path.write_text('{}',encoding='utf-8')
    _,metadata,source,provenance=load_tracking_inputs('11',snapshot['manifest'],tree,root)
    assert metadata['id']==11 and provenance['sha256']
    from defensive_intelligence.tracking_inputs import inspection_source
    def different(mid,kind,*args):
        source=inspection_source(mid,kind,*args)
        if kind=='match': source['revision']='f'*40
        return source
    monkeypatch.setattr('defensive_intelligence.tracking_inputs.inspection_source',different)
    with pytest.raises(ValueError,match='revisions differ'):
        load_tracking_inputs('11',snapshot['manifest'],tree,root)


def test_corrupt_metadata_preserved(catalog_fixture):
    root,snapshot,_=catalog_fixture
    tree=dict(snapshot['tree'],_source=snapshot['source'])
    local_path('11','tracking',snapshot['manifest'],root).write_text('{}',encoding='utf-8')
    metadata=local_path('11','match',snapshot['manifest'],root)
    metadata.write_text('{"id":11}',encoding='utf-8')
    with pytest.raises(ValueError,match='integrity'):
        load_tracking_inputs('11',snapshot['manifest'],tree,root)
    assert json.loads(metadata.read_text(encoding='utf-8'))=={'id':11}
