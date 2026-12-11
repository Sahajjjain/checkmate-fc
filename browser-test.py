from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess, time, urllib.request, urllib.error, os
p=subprocess.Popen(['node','start-server.js'],env={**os.environ,'PORT':'18765'},stdout=subprocess.DEVNULL)
try:
 time.sleep(.3)
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
  a=b.new_page(viewport={'width':1366,'height':900}); m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); errors=[]
  fixture=Path('/tmp/checkmate-browser-test.html');fixture.write_text(Path('index.html').read_text().replace("const serverPossible=location.protocol==='http:'||location.protocol==='https:';",'const serverPossible=true;'))
  def proxy(source,req):
   target='http://127.0.0.1:18765'+req['path']; headers=req.get('headers',{}); body=req.get('body');data=body.encode() if body else None
   try: response=urllib.request.urlopen(urllib.request.Request(target,data=data,headers=headers,method=req.get('method','GET')))
   except urllib.error.HTTPError as e: response=e
   return {'status':response.status,'body':response.read().decode()}
  for q in (a,m):
   q.on('pageerror',lambda e:errors.append(str(e)));q.expose_binding('testProxy',proxy);q.evaluate("() => {window.fetch=async (path,opts={})=>{const r=await window.testProxy({path,method:opts.method||'GET',headers:opts.headers||{},body:opts.body});return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};}")
  a.set_content(fixture.read_text());a.screenshot(path='../Checkmate-EGO-menu.png');a.locator('[data-mode=quick]').click();a.locator('#start').click();a.locator('#menu').wait_for(state='hidden');assert 'Finding an opponent' in a.locator('#inviteStatus').inner_text()
  m.set_content(fixture.read_text());m.locator('[data-mode=quick]').tap();m.locator('#start').tap();m.locator('#menu').wait_for(state='hidden');a.wait_for_function("document.getElementById('inviteStatus').textContent.includes('Opponent connected')");assert a.evaluate('room.code')==m.evaluate('room.code');active=a if a.evaluate('s.turn===room.side') else m;other=m if active==a else a
  active.evaluate("selected=E.legal(s).find(x=>x.kind==='move').id;render()");active.locator('.tile.target.move').first.click();active.wait_for_function('s.history.length===1');other.wait_for_function('s.history.length===1');assert a.evaluate('JSON.stringify(s)')==m.evaluate('JSON.stringify(s)');a.wait_for_timeout(400);m.wait_for_timeout(400);a.screenshot(path='../Checkmate-EGO-desktop.png');m.screenshot(path='../Checkmate-EGO-mobile.png');assert m.evaluate('document.documentElement.scrollWidth <= innerWidth');
  a.on('dialog',lambda d:d.accept());a.locator('#resign').click();a.wait_for_function('s.done');m.wait_for_function('s.done');assert a.evaluate('s.winner')==1
  # standalone local and AI worker tests
  a=b.new_page(viewport={'width':1366,'height':900});a.on('pageerror',lambda e:errors.append(str(e)));a.set_content(Path('index.html').read_text());a.locator('[data-mode=ai]').click();a.locator('#tutorial').click();a.locator('[data-tile="35"]').click();a.locator('.tile.target.pass').first.click();a.wait_for_function('s.history.length===1 && !animating');a.locator('#end').click();a.wait_for_function('s.turn===0 || s.done',timeout=30000);assert a.evaluate('s.history.length')>=3;assert not errors,errors
  print('PASS: browser UI, routed real API quick pairing, move sync, resignation, mobile viewport, pass animation and AI response.');b.close()
finally:p.terminate();p.wait()
