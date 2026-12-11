from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,time
p=subprocess.Popen(['node','start-server.js'],env={**__import__('os').environ,'PORT':'18765'},stdout=subprocess.DEVNULL)
try:
 time.sleep(.3)
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
  a=b.new_page(); m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); errors=[]
  for q in (a,m):q.on('pageerror',lambda e:errors.append(str(e)))
  base='http://127.0.0.1:18765';a.goto(base);a.locator('[data-mode=lan]').click();a.locator('#start').click();a.locator('#shareRoom').wait_for();code=a.locator('#inviteStatus').inner_text().split()[1];assert len(code)==12
  m.goto(base+'/?join='+code);assert m.locator('#roomCode').input_value()==code;m.locator('#join').tap();m.locator('#menu').wait_for(state='hidden');a.wait_for_function("document.getElementById('inviteStatus').textContent.includes('Opponent connected')");a.locator('[data-tile="35"]').click();a.locator('.tile.target').first.click();a.wait_for_timeout(1000);assert a.locator('#log').inner_text()==m.locator('#log').inner_text();m.reload();m.locator('#menu').wait_for(state='hidden');assert m.locator('#inviteStatus').inner_text().startswith('Room '+code);assert not errors,errors;print('PASS: independent browser sessions, invite link, synchronized move, mobile refresh recovery.')
  b.close()
finally:p.terminate();p.wait()
