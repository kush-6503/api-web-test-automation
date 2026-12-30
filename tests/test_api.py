import uuid
import pytest
from fastapi.testclient import TestClient
from demo_app import app

@pytest.fixture
def client():
    return TestClient(app)
@pytest.fixture
def headers(client):
    r=client.post('/api/login',json={'username':'admin','password':'demo-password'})
    assert r.status_code==200
    return {'Authorization':'Bearer '+r.json()['token']}

def test_login_positive(client,headers): assert headers['Authorization'].startswith('Bearer ')
def test_login_negative(client): assert client.post('/api/login',json={'username':'admin','password':'wrong'}).status_code==401
def test_unauthorized(client):
    assert client.get('/api/vendors').status_code==401
    assert client.post('/api/vendors',json={'name':'Valid','email':'valid@example.com','tax_id':'123456789'}).status_code==401

def test_register_positive_and_duplicate(client,headers):
    data={'name':'Acme Supply','email':f'{uuid.uuid4().hex}@example.com','tax_id':'123456789'}
    r=client.post('/api/vendors',json=data,headers=headers)
    assert r.status_code==201 and r.json()==data
    assert client.post('/api/vendors',json=data,headers=headers).status_code==409

def test_register_validation(client,headers):
    for data in [ {'name':'A','email':'invalid','tax_id':'xx'},
                  {'name':'Acme','email':'valid@example.com','tax_id':'abc'},
                  {'name':'Acme','tax_id':'123456789'},
                  {'name':'Acme','email':'valid@example.com','tax_id':'12345678'} ]:
        r=client.post('/api/vendors',json=data,headers=headers)
        assert r.status_code==422 and 'detail' in r.json()

def test_list_vendors(client,headers):
    assert client.get('/api/vendors',headers=headers).status_code==200
    assert isinstance(client.get('/api/vendors',headers=headers).json(),list)

def test_contract(client,headers):
    assert app.openapi()['paths']['/api/vendors']['post']['responses']['201']
    assert client.get('/api/vendors',headers=headers).headers['content-type'].startswith('application/json')
