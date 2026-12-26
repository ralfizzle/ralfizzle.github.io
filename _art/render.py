"""Screenshot pages with headless Chrome, all at once.
render.py [--clear] URL OUT.png WxH [URL OUT.png WxH ...]"""
import subprocess,sys,tempfile,time,os
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
a=sys.argv[1:]; extra=[]
if a[0]=='--clear': extra=['--default-background-color=00000000']; a=a[1:]
jobs=[]
for url,out,size in zip(a[::3],a[1::3],a[2::3]):
    if url.startswith('/'): url='file://'+url
    d=tempfile.mkdtemp(prefix='shot.',dir=os.path.dirname(out)); tmp=d+'/o.png'
    p=subprocess.Popen([C,'--headless=new','--user-data-dir='+d+'/p','--allow-file-access-from-files','--hide-scrollbars',
        '--virtual-time-budget=6000','--window-size='+size.replace('x',','),'--screenshot='+tmp,*extra,url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    jobs.append((p,tmp,out))
end=time.time()+50
for p,tmp,out in jobs:
    while time.time()<end and not (os.path.exists(tmp) and os.path.getsize(tmp)): time.sleep(.3)
    time.sleep(.5); p.terminate()
    if os.path.exists(tmp): os.replace(tmp,out); print('ok',out)
    else: print('FAILED',out)
