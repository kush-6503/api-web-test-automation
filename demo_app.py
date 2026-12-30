"""Local QA system under test; configurable PostgreSQL or SQLite; NEVER deploy with demo credentials."""
import os,secrets
from fastapi import FastAPI,HTTPException,Header
from fastapi.responses import HTMLResponse
from pydantic import BaseModel,EmailStr,Field
from sqlalchemy import create_engine,String,select
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,Session

URL=os.getenv('QA_DATABASE_URL','sqlite:///./qa_local.db')
engine=create_engine(URL,pool_pre_ping=True,connect_args={'check_same_thread':False} if URL.startswith('sqlite') else {})
class Base(DeclarativeBase):pass
class VendorRow(Base):
    __tablename__='qa_vendors'
    email:Mapped[str]=mapped_column(String(254),primary_key=True)
    name:Mapped[str]=mapped_column(String(100))
    tax_id:Mapped[str]=mapped_column(String(9))
Base.metadata.create_all(engine)
TOKEN=os.getenv('QA_DEMO_TOKEN','demo-local-only-token')
USER=os.getenv('QA_DEMO_USERNAME','admin')
PASSWORD=os.getenv('QA_DEMO_PASSWORD','demo-password')
app=FastAPI(title='Local Vendor QA fixture — not production authentication')
class Login(BaseModel):username:str;password:str
class Vendor(BaseModel):
    name:str=Field(min_length=2,max_length=100)
    email:EmailStr
    tax_id:str=Field(pattern=r'^[0-9]{9}$')
def auth(authorization):
    if not secrets.compare_digest(authorization,'Bearer '+TOKEN):raise HTTPException(401,'Missing or invalid token')
@app.get('/health')
def health():return {'status':'ok'}
@app.post('/api/login')
def login(data:Login):
    if not(secrets.compare_digest(data.username,USER) and secrets.compare_digest(data.password,PASSWORD)):raise HTTPException(401,'Invalid credentials')
    return {'token':TOKEN}
@app.post('/api/vendors',status_code=201)
def register(data:Vendor,authorization:str=Header(default='')):
    auth(authorization)
    from sqlalchemy.exc import IntegrityError
    with Session(engine) as db:
        try:
            db.add(VendorRow(**data.model_dump(mode='json')));db.commit()
        except IntegrityError:
            db.rollback();raise HTTPException(409,'Vendor already exists')
    return data.model_dump(mode='json')
@app.get('/api/vendors')
def vendors(authorization:str=Header(default='')):
    auth(authorization)
    with Session(engine) as db:
        return [{'email':r.email,'name':r.name,'tax_id':r.tax_id} for r in db.scalars(select(VendorRow).order_by(VendorRow.email))]
@app.get('/api/vendors/{email}')
def vendor(email:str,authorization:str=Header(default='')):
    auth(authorization)
    with Session(engine) as db:
        r=db.get(VendorRow,email)
        if not r:raise HTTPException(404,'Vendor not found')
        return {'email':r.email,'name':r.name,'tax_id':r.tax_id}
@app.get('/',response_class=HTMLResponse)
def page():return HTML
HTML='''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>QA Vendor Fixture</title></head><body>
<h1>Vendor Registration (Local Test Fixture)</h1><form id="login-form">
<label for="username">Username</label><input id="username" value="admin" required>
<label for="password">Password</label><input id="password" type="password" required>
<button type="submit">Log in</button></form><p id="auth-status" role="status"></p>
<form id="vendor-form"><label for="name">Name</label><input id="name" required minlength="2" maxlength="100">
<label for="email">Email</label><input id="email" type="email" required>
<label for="tax_id">Tax ID</label><input id="tax_id" pattern="[0-9]{9}" required>
<button type="submit">Register</button></form><p id="result" role="status" aria-live="polite"></p>
<script>
let token=null;
document.querySelector('#login-form').addEventListener('submit',async e=>{
 e.preventDefault();let out=document.querySelector('#auth-status');
 try {const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:document.querySelector('#username').value,password:document.querySelector('#password').value})});
 const data=await r.json();token=r.ok?data.token:null;out.textContent=r.ok?'Logged in':'Login failed';}
 catch(e){out.textContent='Login unavailable';}
});
document.querySelector('#vendor-form').addEventListener('submit',async e=>{
 e.preventDefault();const out=document.querySelector('#result');if(!token){out.textContent='Please log in first';return;}
 const data=Object.fromEntries(['name','email','tax_id'].map(k=>[k,document.getElementById(k).value]));
 try{const r=await fetch('/api/vendors',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+token},body:JSON.stringify(data)});
 const body=await r.json();out.textContent=r.ok?'Registration successful':(typeof body.detail==='string'?body.detail:'Registration failed');}
 catch(e){out.textContent='Network error';}
});
</script></body></html>'''
