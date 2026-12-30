"""Functional and responsive checks for the supplemental offline dashboard."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]

def main():
    summary = json.loads((ROOT / 'outputs/summary.json').read_text())
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True, args=['--no-sandbox'])
        page = browser.new_page(viewport={'width':1440,'height':1000}, device_scale_factor=1)
        errors=[]
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto((ROOT / 'dashboard/index.html').as_uri())
        page.wait_for_selector('#supplier-body tr')
        a=page.evaluate('dashboardQA.aggregate(dashboardQA.getFiltered())')
        assert a['lines']==1200
        assert abs(a['cost']-summary['overall']['total_cost'])<.001
        assert abs(a['otif']-summary['overall']['otif_rate'])<1e-10
        assert abs(a['rejection']-summary['overall']['rejection_rate'])<1e-10
        assert page.locator('#supplier-body tr').count()==8
        page.screenshot(path=str(ROOT / 'dashboard/preview-desktop.png'), full_page=True)
        page.select_option('#supplier', 'S01')
        selected = page.evaluate('dashboardQA.getFiltered()')
        assert selected and all(r['supplier_id']=='S01' for r in selected)
        assert page.locator('#supplier-body tr').count()==1
        page.select_option('#from', '2025-03')
        page.select_option('#to', '2025-06')
        assert all('2025-03'<=r['month']<='2025-06' for r in page.evaluate('dashboardQA.getFiltered()'))
        page.select_option('#category','Lighting')
        assert len(page.evaluate('dashboardQA.getFiltered()'))==0
        assert 'No suppliers' in page.locator('#bars').inner_text()
        assert 'unavailable' not in page.locator('#kpis').inner_text()
        page.click('#reset')
        assert len(page.evaluate('dashboardQA.getFiltered()'))==1200
        page.fill('#search','Desk lamp')
        detail=page.evaluate('dashboardQA.getDetail()')
        assert detail and all(r['product_name']=='Desk lamp' for r in detail)
        with page.expect_download() as event:
            page.click('#export-lines')
        download=event.value
        path=download.path()
        import csv
        with open(path,encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==len(detail)
        assert all(r['product_name']=='Desk lamp' for r in rows)
        page.fill('#search','no such supplier')
        assert '0 matching lines' in page.locator('#page-info').inner_text()
        page.click('#reset')
        page.select_option('#from','2025-12')
        page.select_option('#to','2025-01')
        assert len(page.evaluate('dashboardQA.getFiltered()'))==0
        assert 'start month' in page.locator('#filter-status').inner_text()
        page.click('#reset')
        page.click('#next')
        assert page.locator('#page-info').inner_text().startswith('26–50')
        page.click('#prev')
        assert page.locator('#page-info').inner_text().startswith('1–25')
        for viewport in [{'width':390,'height':844},{'width':768,'height':1024}]:
            page.set_viewport_size(viewport)
            overflow=page.evaluate('document.documentElement.scrollWidth > window.innerWidth')
            assert not overflow, f'Viewport overflow {viewport}'
        page.set_viewport_size({'width':390,'height':844})
        page.screenshot(path=str(ROOT/'dashboard/preview-mobile.png'),full_page=True)
        assert not errors, errors
        browser.close()
    result={'result':'PASS','checks':['Historical aggregates reconcile with pipeline summary','Supplier/category/date intersection','Empty and reversed-date states','Reset','Search','Filtered CSV content and row count','Pagination','Mobile/tablet horizontal overflow','No JavaScript runtime errors'],'screenshots':['preview-desktop.png','preview-mobile.png']}
    (ROOT/'dashboard/qa_results.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
