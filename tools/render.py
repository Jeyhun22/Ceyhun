"""python render.py EP            full render      python render.py EP sheet 1.2 3.4 ...   test frames"""
import sys,json,subprocess,os,base64,io,time
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ep=os.path.abspath(sys.argv[1]);B=f'{ep}/build'
subprocess.run(['npx','esbuild',f'{ep}/scene.js','--bundle','--format=iife',f'--outfile={B}/bundle.js','--log-level=error'],check=True,cwd=ROOT)
open(f'{B}/film.html','w').write('<!DOCTYPE html><meta charset="utf-8"><body style="margin:0;background:#000"><canvas id="o" width="1080" height="1920"></canvas><script src="bundle.js"></script>')
T=json.load(open(f'{B}/t.json'));A=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
def page(p):
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=A);g=b.new_page(viewport=dict(width=1080,height=1920));g.set_default_timeout(120000);g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' else 0);g.goto(f'file://{B}/film.html');g.evaluate('a=>go(a)',T);return g
shot=lambda g,t,q=.93:base64.b64decode(g.evaluate("([t,q])=>{draw(t);return document.getElementById('o').toDataURL('image/jpeg',q).split(',')[1]}",[t,q]))
if len(sys.argv)>2 and sys.argv[2]=='sheet':
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        g=page(p);I=[];a=time.time()
        for t in sys.argv[3:]:I.append(Image.open(io.BytesIO(shot(g,float(t)))).resize((378,672)))
        print('s/frame',round((time.time()-a)/len(I),2));c=min(5,len(I));S=Image.new('RGB',(378*c,672*((len(I)+c-1)//c)));[S.paste(m,(378*(i%c),672*(i//c))) for i,m in enumerate(I)];S.save(f'{B}/sheet.jpg',quality=85)
elif len(sys.argv)>2 and sys.argv[2]=='part':
    from playwright.sync_api import sync_playwright
    a,b,o=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-threads','1','-g','60','-pix_fmt','yuv420p',f'{B}/tmp_{o}'],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        g=page(p)
        for i in range(a,b):ff.stdin.write(shot(g,i/30))
    ff.stdin.close();assert ff.wait()==0;os.rename(f'{B}/tmp_{o}',f'{B}/{o}')
else:
    n=int(T['dur']*30);k=os.cpu_count() or 2;c=[n*i//k for i in range(k+1)];ps=[subprocess.Popen([sys.executable,__file__,ep,'part',str(c[i]),str(c[i+1]),f'p{i}.mp4']) for i in range(k)];assert all(q.wait()==0 for q in ps)
    open(f'{B}/l.txt','w').write(''.join(f'file p{i}.mp4\n' for i in range(k)));out=f'{B}/{os.path.basename(ep)}.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{B}/l.txt','-i',f'{B}/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-preset','medium','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],check=True);print(out,os.path.getsize(out))
