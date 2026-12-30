"""Real browser against live HTTP server and real database; set RUN_BROWSER=1."""
import os,uuid
import pytest
from playwright.sync_api import sync_playwright
pytestmark=pytest.mark.skipif(os.getenv('RUN_BROWSER')!='1',reason='requires live backend and Chromium')
BASE=os.getenv('BASE_URL','http://127.0.0.1:8001')
@pytest.fixture
def page(request):
    with sync_playwright() as p:
        kw={'executable_path':os.environ['CHROMIUM_EXECUTABLE']} if os.getenv('CHROMIUM_EXECUTABLE') else {}
        browser=p.chromium.launch(headless=True,**kw)
        context=browser.new_context()
        context.tracing.start(screenshots=True,snapshots=True,sources=True)
        page=context.new_page()
        page.goto(BASE,wait_until='domcontentloaded',timeout=12000)
        yield page
        folder=os.getenv('E2E_ARTIFACT_DIR','artifacts');os.makedirs(folder,exist_ok=True)
        name=request.node.name.replace('/','_')
        if getattr(request.node,'rep_call',None) is not None and request.node.rep_call.failed:
            page.screenshot(path=f'{folder}/{name}.png',full_page=True)
            context.tracing.stop(path=f'{folder}/{name}.zip')
        else:context.tracing.stop()
        browser.close()
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    outcome=yield
    setattr(item,'rep_'+outcome.get_result().when,outcome.get_result())
def login(page,password='demo-password'):
    page.get_by_label('Password').fill(password)
    page.get_by_role('button',name='Log in').click()
    page.locator('#auth-status').get_by_text('Logged in' if password=='demo-password' else 'Login failed').wait_for()
def fill(page,email=None,name='Example Vendor',tax_id='123456789'):
    page.get_by_label('Name',exact=True).fill(name)
    page.get_by_label('Email').fill(email or (uuid.uuid4().hex+'@example.com'))
    page.get_by_label('Tax ID').fill(tax_id)
@pytest.mark.parametrize('name',['Acme Supply','Second Vendor','International Supplies'])
def test_real_registration(page,name):
    login(page);fill(page,name=name)
    page.get_by_role('button',name='Register').click()
    page.locator('#result').get_by_text('Registration successful').wait_for()
def test_duplicate_registration(page):
    login(page);email=uuid.uuid4().hex+'@example.com';fill(page,email)
    page.get_by_role('button',name='Register').click();page.locator('#result').get_by_text('Registration successful').wait_for()
    page.get_by_role('button',name='Register').click();page.locator('#result').get_by_text('Vendor already exists').wait_for()
def test_browser_unauthenticated(page):
    fill(page);page.get_by_role('button',name='Register').click()
    page.locator('#result').get_by_text('Please log in first').wait_for()
def test_browser_bad_password(page):login(page,password='bad')
@pytest.mark.parametrize('email',['broken','oops@',''])
def test_browser_invalid_email(page,email):
    login(page);fill(page,email=email or '');page.get_by_label('Email').fill(email)
    page.get_by_role('button',name='Register').click()
    assert not page.locator('#email').evaluate('(el)=>el.validity.valid')
@pytest.mark.parametrize('tax_id',['x','1234','1234567890'])
def test_browser_invalid_taxid(page,tax_id):
    login(page);fill(page,tax_id=tax_id);page.get_by_role('button',name='Register').click()
    assert not page.locator('#tax_id').evaluate('(el)=>el.validity.valid')
