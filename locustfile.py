"""Run: locust -f locustfile.py --headless -u 5 -r 1 --run-time 30s --host http://127.0.0.1:8001"""
import uuid
from locust import HttpUser,task,between
class VendorUser(HttpUser):
    wait_time=between(0.2,1)
    def on_start(self):
        r=self.client.post('/api/login',json={'username':'admin','password':'demo-password'})
        self.headers={'Authorization':'Bearer '+r.json()['token']}
    @task(4)
    def listing(self):self.client.get('/api/vendors',headers=self.headers)
    @task(1)
    def register(self):
        self.client.post('/api/vendors',json={'name':'Load User','email':uuid.uuid4().hex+'@example.com','tax_id':'123456789'},headers=self.headers)
