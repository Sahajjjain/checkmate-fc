from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from pathlib import Path
import subprocess, os, time
p=subprocess.Popen(['node','start-server.js'],env={**os.environ,'PORT':'18766'},stdout=subprocess.DEVNULL)
try:
 time.sleep(.3)
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); errors=[]
  def proxy(source,req):
   try: resp=urlopen(Request('http://127.0.0.1:18766'+req['path'],data=req['body'].encode() if req.get('body') else None,headers=req.get('headers',{}),method=req['method']))
   except HTTPError as e:resp=e
   return {'status':resp.status,'body':resp.read().decode()}
  def page(mobile=False):
   a=b.new_page(viewport={'width':390 if mobile else 1366,'height':844 if mobile else 900},is_mobile=mobile,has_touch=mobile);a.on('pageerror',lambda e:errors.append(str(e)));a.expose_binding('testProxy',proxy);a.evaluate('''()=>{window.fetch=async(path,opts={})=>{const r=await window.testProxy({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body});return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};Object.defineProperty(navigator,'share',{value:async data=>{window.sharedInvite=data.url;}});const store=new Map();Object.defineProperty(window,'sessionStorage',{value:{setItem:(k,v)=>store.set(k,v),getItem:k=>store.get(k)||null,removeItem:k=>store.delete(k)}});}''');return a
  source=Path('index.html').read_text().replace("const serverPossible=location.protocol==='http:'||location.protocol==='https:';",'const serverPossible=true;').replace('new URL(location.pathname,location.origin)',"new URL('https://checkmate.test/')").replace('new URLSearchParams(location.search)','new URLSearchParams(window.testSearch||\'\')')
  a=page();m=page(True);a.set_content(source);a.locator('#playerName').fill('Isagi');a.locator('[data-mode=lan]').click();a.locator('#start').click();a.locator('#menu').wait_for(state='hidden');a.locator('#shareRoom').click();link=a.evaluate('window.sharedInvite');assert link.startswith('https://checkmate.test/?join=');assert 'token' not in link
  m.evaluate('(search)=>window.testSearch=search','?'+urlsplit(link).query);m.set_content(source);assert m.locator('#start').inner_text()=='Join match →';m.locator('#playerName').fill('Rin <b>⚽</b>');m.locator('#start').tap();m.locator('#menu').wait_for(state='hidden');a.wait_for_function("document.getElementById('name1').textContent==='Rin <b>⚽</b>'");assert m.locator('#name0').inner_text()=='Isagi';assert m.locator('#name1').inner_text()=='Rin <b>⚽</b>';assert m.locator('#name1 b').count()==0;assert a.evaluate('room.code')==m.evaluate('room.code');assert m.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
  a.wait_for_timeout(300);m.wait_for_timeout(300);a.screenshot(path='../Checkmate-EGO-desktop.png');m.screenshot(path='../Checkmate-EGO-mobile.png');print('PASS: browser invite creation and prefilled join screen, custom names, literal markup rendering, mobile join and zero page errors (test URL and HTTP bridge).');b.close()
finally:p.terminate();p.wait()
