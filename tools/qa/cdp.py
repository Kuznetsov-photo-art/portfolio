# tiny CDP helper: Chrome headless + cmd/js/shot
import json, subprocess, time, urllib.request, base64, tempfile, io, websocket
from PIL import Image
class C:
    def __init__(s,port=9341,gl=False):
        s.p=subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new',*(['--use-angle=swiftshader','--enable-unsafe-swiftshader'] if gl else ['--disable-gpu']),'--hide-scrollbars',f'--remote-debugging-port={port}',f'--remote-allow-origins=http://127.0.0.1:{port}',f'--user-data-dir={tempfile.mkdtemp()}','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(60):
            try: tabs=json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json')); break
            except Exception: time.sleep(.2)
        s.ws=websocket.create_connection([t for t in tabs if t['type']=='page'][0]['webSocketDebuggerUrl'],timeout=60,origin=f'http://127.0.0.1:{port}'); s.n=0
        s.cmd('Page.enable')
    def cmd(s,m,**pa):
        s.n+=1; s.ws.send(json.dumps({'id':s.n,'method':m,'params':pa}))
        while True:
            r=json.loads(s.ws.recv())
            if r.get('id')==s.n:
                if 'error' in r: raise RuntimeError(r['error'])
                return r.get('result',{})
    def js(s,e):
        r=s.cmd('Runtime.evaluate',expression=e,awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in r: raise RuntimeError(r['exceptionDetails'])
        return r.get('result',{}).get('value')
    def size(s,w,h,dpr=2,mobile=False):
        s.cmd('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=dpr,mobile=mobile); s.w,s.h=w,h
        if mobile: s.cmd('Emulation.setTouchEmulationEnabled',enabled=True)
    def go(s,url,init=''):
        if init: s.cmd('Page.addScriptToEvaluateOnNewDocument',source=init)
        s.cmd('Page.navigate',url=url); time.sleep(2.5)
    def shot(s,path,clip=None):
        sy=s.js('scrollY'); c=clip or {'x':0,'y':0,'width':s.w,'height':s.h}
        r=s.cmd('Page.captureScreenshot',format='png',clip={**c,'y':c['y']+sy,'scale':1})
        Image.open(io.BytesIO(base64.b64decode(r['data']))).save(path); return path
    def close(s): s.p.terminate()
