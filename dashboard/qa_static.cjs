// Headless calculation checks; these do not replace browser rendering QA.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'..'),html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const payload=html.match(/<script id="case-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const js=html.split('<script>')[1].split('</script>')[0];
const nodes=new Map();
function el(id){if(!nodes.has(id))nodes.set(id,{value:id==='from'?'2025-01':id==='to'?'2025-12':'',textContent:id==='case-data'?payload:'',innerHTML:'',insertAdjacentHTML(where,text){this.innerHTML+=text},addEventListener(){},disabled:false});return nodes.get(id)}
const context={document:{getElementById:el},window:{},Intl,Date,Map,Set,Number,String,Array,JSON,Math,console};
vm.createContext(context);vm.runInContext(js,context);
const qa=context.window.dashboardQA,summary=JSON.parse(fs.readFileSync(path.join(root,'outputs/summary.json'),'utf8'));
const a=qa.aggregate(qa.getFiltered());assert.equal(a.lines,1200);assert.ok(Math.abs(a.cost-summary.overall.total_cost)<.00001);assert.ok(Math.abs(a.otif-summary.overall.otif_rate)<1e-10);assert.ok(Math.abs(a.rejection-summary.overall.rejection_rate)<1e-10);
el('supplier').value='S01';vm.runInContext('render()',context);assert.equal(qa.getGroups().length,1);assert.ok(qa.getFiltered().every(r=>r.supplier_id==='S01'));
el('from').value='2025-03';el('to').value='2025-06';vm.runInContext('render()',context);assert.ok(qa.getFiltered().every(r=>r.month>='2025-03'&&r.month<='2025-06'));
el('category').value='Lighting';vm.runInContext('render()',context);assert.equal(qa.getFiltered().length,0);assert.equal(qa.aggregate([]).otif,null);assert.equal(qa.aggregate([]).rejection,null);assert.ok(el('bars').innerHTML.includes('No suppliers'));
el('supplier').value='';el('category').value='';el('from').value='2025-01';el('to').value='2025-12';el('search').value='Desk lamp';vm.runInContext('render()',context);assert.ok(qa.getDetail().length>0);assert.ok(qa.getDetail().every(r=>r.product_name==='Desk lamp'));
assert.ok(el('scenario-content').innerHTML.includes('20,311'));assert.ok(el('scenario-content').innerHTML.includes('Fixed annual')===false);assert.ok(el('scenario-content').innerHTML.includes('not observed unit lateness'));
assert.equal(qa.aggregate([{rejected_qty:1,received_qty:2},{rejected_qty:0,received_qty:98}]).rejection,.01);
console.log('PASS: JavaScript syntax/execution, full population KPI reconciliation, supplier/date/category filter intersection, empty-state nulls, detail search, scenario output and weighted rejection rate. Rendering is not validated by this script.');
