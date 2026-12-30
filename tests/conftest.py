import os,uuid,pytest
from fastapi.testclient import TestClient
from demo_app import app
@pytest.fixture
def client():
    with TestClient(app) as c:yield c
@pytest.fixture
def headers(client):
    r=client.post('/api/login',json={'username':'admin','password':'demo-password'})
    assert r.status_code==200
    return {'Authorization':'Bearer '+r.json()['token']}
@pytest.fixture
def valid_vendor():return {'name':'Vendor '+uuid.uuid4().hex[:8],'email':uuid.uuid4().hex+'@example.com','tax_id':'123456789'}
