import json,re,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.parent
results=[]
def check(name,condition):
    good=bool(condition);results.append((name,good));print(('PASS' if good else 'FAIL'),name)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    ctx=browser.new_context(accept_downloads=True)
    page=ctx.new_page();errors=[];dialogs=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('dialog',lambda dialog:(dialogs.append(dialog.message),dialog.accept()))
    page.goto('about:blank')
    page.evaluate("""() => {window.__store=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__store.get(k)??null,setItem:(k,v)=>window.__store.set(k,String(v)),removeItem:k=>window.__store.delete(k)}})}""")
    old={'version':1,'accounts':[{'id':'oldacct','name':'Banco anterior','opening':800}], 'categories':['Alimentación','Nómina'], 'transactions':[{'id':'oldtx','type':'income','amount':1400,'date':'2026-10-10','account':'oldacct','category':'Nómina','note':'Sueldo histórico'}],'budgets':[{'id':'oldbudget','category':'Alimentación','limit':200}], 'recurring':[],'goals':[],'settings':{'currency':'EUR','theme':'dark'}}
    page.evaluate('(str)=>{window.__store.set("moneylog_v101",str)}',json.dumps(old))
    html=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>','', (root/'index.html').read_text())
    html=re.sub(r'<script src="./app\.js[^>]*></script>','',html)
    page.set_content(html);page.add_style_tag(content=(root/'styles.css').read_text());page.add_script_tag(content=(root/'app.js').read_text())
    check('legacy_income_preserved',page.evaluate('db.transactions[0].amount')==1400)
    check('legacy_account_preserved',page.evaluate("db.accounts[0].name==='Banco anterior'"))
    check('legacy_storage_key_preserved',page.evaluate("STORAGE_KEY==='moneylog_v101'"))
    check('legacy_categories_migrated',page.evaluate("db.categoryTypes['Nómina']==='income'"))
    check('legacy_no_data_reset',page.evaluate('db.transactions.length===1 && db.accounts.length===1'))
    checks=page.evaluate('''() => {
      const test=(fn)=>{try{fn();return false}catch{return true}};
      const original=structuredClone(db);
      const badDate=structuredClone(original);badDate.transactions[0].date='2026-10-10<img src=x onerror=alert(1)>';
      const badCalendar=structuredClone(original);badCalendar.transactions[0].date='2026-02-30';
      const duplicate=structuredClone(original);duplicate.transactions.push({...duplicate.transactions[0]});
      const accountMissing=structuredClone(original);accountMissing.transactions[0].account='unknown';
      const infinite=structuredClone(original);infinite.transactions[0].amount=Infinity;
      const malformedRule=structuredClone(original);malformedRule.recurring.push({id:'r',type:'expense',amount:3,account:'oldacct',frequency:'monthly',next:'2026-13-01'});
      const badGoal=structuredClone(original);badGoal.goals.push({id:'g',name:'Ahorro',target:100,saved:NaN});
      const missingCategories=structuredClone(original);delete missingCategories.categories;
      const csv=csvEscape(' \t=HYPERLINK("https://example.test")');
      const goodDate=validDate('2024-02-29');
      const blockedDate=validDate('2023-02-29');
      return {badDate:test(()=>validateBackup(badDate)),badCalendar:test(()=>validateBackup(badCalendar)),duplicate:test(()=>validateBackup(duplicate)),accountMissing:test(()=>validateBackup(accountMissing)),infinite:test(()=>validateBackup(infinite)),malformedRule:test(()=>validateBackup(malformedRule)),badGoal:test(()=>validateBackup(badGoal)),missingCategories:test(()=>validateBackup(missingCategories)),csv:csv.charAt(0)==='"' && csv.charAt(1)===String.fromCharCode(39),goodDate,blockedDate:!blockedDate};
    }''')
    for key,value in checks.items():check('validation_'+key,value)
    # verify filters can search earlier months than current
    page.locator('[data-page="Movimientos"]').click()
    check('month_filter_defaults_current',page.locator('#f-month').input_value()!='2026-10')
    page.locator('#f-from').fill('2026-10-01');page.locator('#f-from').dispatch_event('change')
    check('date_range_disables_month',page.locator('#f-month').input_value()=='')
    check('date_range_finds_old_tx',page.get_by_text('Sueldo histórico').count()==1)
    # recurring create should not affect balances until confirmed
    page.locator('[data-page="Más"]').click();page.locator('[data-action="go-Recurrentes"]').click()
    page.locator('[data-action="add-recurring"]').click();page.locator('input[name=amount]').fill('90');page.locator('input[name=note]').fill('Tasa trimestral');page.locator('#editForm [type=submit]').click()
    check('pending_recurrent_visible',page.locator('[data-action^="confirm-recurring:"]').count()==1)
    check('recurrent_not_counted',page.evaluate("db.transactions.some(t=>t.note==='Tasa trimestral')") is False)
    page.locator('[data-action^="skip-recurring:"]').first.click()
    check('skip_recurrent_no_transaction',page.evaluate("db.transactions.some(t=>t.note==='Tasa trimestral')") is False)
    check('skip_advanced_next_date',page.evaluate("db.recurring[0].next>isoDate()"))
    # Add two accounts and goals with linked transfer
    page.locator('[data-page="Más"]').click();page.locator('[data-action="go-Cuentas"]').click()
    page.locator('[data-action="add-account"]').click();page.locator('input[name=name]').fill('Hucha');page.locator('input[name=opening]').fill('100');page.locator('#editForm [type=submit]').click()
    ids=page.evaluate('db.accounts.map(a=>a.id)')
    page.locator('[data-page="Más"]').click();page.locator('[data-action="go-Metas"]').click()
    page.locator('[data-action="add-goal"]').click();page.locator('input[name=name]').fill('Viaje');page.locator('input[name=target]').fill('1500');page.locator('#editForm [type=submit]').click()
    check('goal_created',page.evaluate('db.goals.length===1'))
    oldBalance=page.evaluate('balance(db.accounts[0].id)')
    page.locator('[data-action^="add-contribution:"]').click();page.locator('input[name=amount]').fill('200');page.locator('input[name=linkTransfer]').check();page.locator('select[name=account]').select_option(ids[0]);page.locator('select[name=to]').select_option(ids[1]);page.locator('#editForm [type=submit]').click()
    check('linked_goal_balance_debit',page.evaluate('balance(db.accounts[0].id)')==oldBalance-200)
    check('linked_goal_balance_credit',page.evaluate('balance(db.accounts[1].id)')==300)
    check('linked_goal_progress',page.evaluate('db.goals[0].saved')==200)
    check('linked_goal_history',page.evaluate('db.goals[0].history.length')==1)
    check('linked_transfer_not_income',page.evaluate("db.transactions.filter(t=>t.type==='transfer').length") ==1)
    # Budget history preserve historical original
    page.locator('[data-page="Presupuestos"]').click();page.locator('[data-action^="edit-budget:"]').first.click();page.locator('input[name=limit]').fill('350');page.locator('#editForm [type=submit]').click()
    check('budget_edited',page.evaluate('db.budgets[0].limit')==350)
    check('budget_historical_legacy_preserved',page.evaluate("limitFor(db.budgets[0],'2026-01')") ==200)
    check('budget_current_limit',page.evaluate('limitFor(db.budgets[0],thisMonth())') ==350)
    # undo deletes and protects newer changes
    page.locator('[data-page="Más"]').click();page.locator('[data-action="go-Metas"]').click()
    page.locator('[data-action^="delete-goal:"]').first.click()
    check('goal_deleted',page.evaluate('db.goals.length')==0)
    page.get_by_role('button',name='Deshacer').click()
    check('undo_restores_goal',page.evaluate('db.goals.length')==1)
    # simulate another tab writing different data and prevent loss
    different=page.evaluate('JSON.stringify(db)')
    page.evaluate('''() => {const alt=structuredClone(db);alt.accounts[0].name='Desde segunda pestaña';window.__store.set(STORAGE_KEY,JSON.stringify(alt));}''')
    page.evaluate("db.accounts[0].name='Escritura obsoleta'")
    saved=page.evaluate('persist()')
    check('stale_tab_write_blocked',saved is False)
    check('remote_data_preserved',page.evaluate('JSON.parse(window.__store.get(STORAGE_KEY)).accounts[0].name')=='Desde segunda pestaña')
    check('no_uncaught_js_exceptions',not errors)
    browser.close()
print('ADVANCED',sum(v for _,v in results),'/',len(results),'passed')
(root/'test-regression-results.json').write_text(json.dumps({'total':len(results),'passed':sum(v for _,v in results),'failed':[k for k,v in results if not v]},ensure_ascii=False,indent=2))
