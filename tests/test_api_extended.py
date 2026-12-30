import pytest,uuid
@pytest.mark.parametrize('username,password,expected',[('admin','demo-password',200),('admin','wrong',401),('bad','demo-password',401),('','',401),('ADMIN','demo-password',401)])
def test_login_cases(client,username,password,expected):
    assert client.post('/api/login',json={'username':username,'password':password}).status_code==expected
@pytest.mark.parametrize('path,method',[('/api/vendors','get'),('/api/vendors','post'),('/api/vendors/nobody@example.com','get')])
def test_auth_required(client,path,method,valid_vendor):
    fn=getattr(client,method);args={'json':valid_vendor} if method=='post' else {}
    assert fn(path,**args).status_code==401
@pytest.mark.parametrize('token',['bad','','Bearer','bearer wrong','Bearer wrong'])
def test_auth_invalid(client,token):
    assert client.get('/api/vendors',headers={'Authorization':token}).status_code==401
@pytest.mark.parametrize('field,value',[('name',''),('name','X'),('name','A'*101),('email','broken'),('email',''),('tax_id','abc'),('tax_id','12345678'),('tax_id','1234567890'),('tax_id',''),('tax_id','123-45-67')])
def test_vendor_validation(client,headers,valid_vendor,field,value):
    valid_vendor[field]=value
    assert client.post('/api/vendors',json=valid_vendor,headers=headers).status_code==422
@pytest.mark.parametrize('missing',['name','email','tax_id'])
def test_required_fields(client,headers,valid_vendor,missing):
    del valid_vendor[missing]
    assert client.post('/api/vendors',json=valid_vendor,headers=headers).status_code==422
@pytest.mark.parametrize('name',['Acme Corp','Vendor 2026','Niño Supplies','科技 Company'])
def test_unicode_and_names(client,headers,valid_vendor,name):
    valid_vendor['name']=name
    assert client.post('/api/vendors',json=valid_vendor,headers=headers).status_code==201
@pytest.mark.parametrize('bogus',['noone@example.com','missing.123@example.com'])
def test_missing_vendor(client,headers,bogus):assert client.get('/api/vendors/'+bogus,headers=headers).status_code==404
def test_register_get_round_trip(client,headers,valid_vendor):
    assert client.post('/api/vendors',json=valid_vendor,headers=headers).status_code==201
    assert client.get('/api/vendors/'+valid_vendor['email'],headers=headers).json()==valid_vendor
def test_conflicting_duplicate(client,headers,valid_vendor):
    assert client.post('/api/vendors',json=valid_vendor,headers=headers).status_code==201
    assert client.post('/api/vendors',json={**valid_vendor,'name':'Different'},headers=headers).status_code==409
def test_list_reflects_registration(client,headers,valid_vendor):
    client.post('/api/vendors',json=valid_vendor,headers=headers)
    assert valid_vendor['email'] in {v['email'] for v in client.get('/api/vendors',headers=headers).json()}
def test_openapi_documents_auth_and_validation(client):
    doc=client.get('/openapi.json').json()
    assert '/api/vendors' in doc['paths'] and '422' in doc['paths']['/api/vendors']['post']['responses']
