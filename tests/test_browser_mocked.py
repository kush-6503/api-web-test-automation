"""Isolated UI-only checks; real E2E lives in test_browser.py."""
import os,uuid,pytest
from playwright.sync_api import sync_playwright
from demo_app import HTML
@pytest.fixture
def page():
    with sync_playwright() as p:
        args={'executable_path':os.environ['CHROMIUM_EXECUTABLE']} if os.getenv('CHROMIUM_EXECUTABLE') else {}
        browser=p.chromium.launch(headless=True,**args)
        pg=browser.new_page();pg.set_content(HTML)
        pg.evaluate('''() => {window.fetch = async (u,o)=>u==='/api/login'?{ok:true,json:async()=>({token:'fixture'})}:{ok:true,json:async()=>({})}}''')
        yield pg;browser.close()
def test_mocked_ui(page):
    page.get_by_label('Password').fill('demo-password');page.get_by_role('button',name='Log in').click();page.get_by_text('Logged in').wait_for()
    page.get_by_label('Name',exact=True).fill('Fixture Vendor');page.get_by_label('Email').fill(uuid.uuid4().hex+'@example.com');page.get_by_label('Tax ID').fill('123456789')
    page.get_by_role('button',name='Register').click();page.locator('#result').get_by_text('Registration successful').wait_for()
