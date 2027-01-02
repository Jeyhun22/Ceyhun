"""Free editor for an episode: cuts stock clips and Blender frames to edit.json, adds Turkish subtitles and the mix.
python tools/edit.py plan  episodes/X            -> render jobs for GitHub Actions (JSON)
python tools/edit.py make  episodes/X FRAMES OUT -> OUT/X.mp4 and OUT/X-sheet.jpg"""
import sys,json,os,subprocess,glob,math
ep=sys.argv[2].rstrip('/');E=json.load(open(f'{ep}/edit.json'));FPS=E['fps'];name=os.path.basename(ep)
T=[0]+[s['end'] for s in E['shots']];F=[round(t*FPS) for t in T]
def sh(*a):subprocess.run(a,check=True)
if sys.argv[1]=='plan':
    need={}
    for i,s in enumerate(E['shots']):
        if 'bl' in s:k=json.dumps(s['bl'],sort_keys=True);need[k]=max(need.get(k,0),round(s['from']*FPS)+F[i+1]-F[i])
    jobs=[]
    for k,n in need.items():
        b=json.loads(k);c=12
        for a in range(0,n,c):jobs.append({'scene':b['scene'],'env':' '.join(f'{x}={y}' for x,y in b['env'].items()),'a':a,'b':min(n,a+c),'frames':b['frames'],'id':f"{b['frames']}-{a:04d}"})
    print(json.dumps(jobs));sys.exit()
from PIL import Image,ImageDraw,ImageFont
fr,out=sys.argv[3],sys.argv[4];os.makedirs(out,exist_ok=True);W,H=1080,1920;FIT=f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}'
ENC=['-an','-r',str(FPS),'-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p'];lst=[]
for i,s in enumerate(E['shots']):
    n=F[i+1]-F[i];o=f'{out}/s{i:02d}.mp4';lst.append(o)
    if 'bl' in s:
        d=f"{fr}/{s['bl']['frames']}";a=round(s['from']*FPS);miss=[k for k in range(a,a+n) if not os.path.exists(f'{d}/{k:04d}.jpg')];assert not miss,(d,miss)
        sh('ffmpeg','-y','-v','error','-framerate',str(FPS),'-start_number',str(a),'-i',f'{d}/%04d.jpg','-frames:v',str(n),'-vf',FIT+',unsharp=5:5:.7,eq=gamma=1.13:contrast=1.10:saturation=1.16,vignette=PI/8,noise=alls=4:allf=t',*ENC,o)
    else:
        c=f"{out}/src-{abs(hash(s['url']))}.mp4"
        if not os.path.exists(c):sh('curl','-fsSL','--retry','3','-A','Mozilla/5.0','-o',c,s['url'])
        sh('ffmpeg','-y','-v','error','-ss',str(s['from']),'-i',c,'-frames:v',str(n),'-vf',f'fps={FPS},scale={W+34}:{H+60}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},eq=contrast=1.04:saturation=1.08',*ENC,o)
    got=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip().strip(','));assert got==n,(i,got,n)
open(f'{out}/l.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in lst));sh('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{out}/l.txt','-c','copy',f'{out}/cut.mp4')
font=ImageFont.truetype(next(p for p in glob.glob('/usr/share/fonts/**/Inter-ExtraBold.otf',recursive=True)+glob.glob('/usr/share/fonts/**/Inter-Bold*',recursive=True)),60)
inp=[];flt='';last='0:v'
for i,c in enumerate(E['subs']):
    im=Image.new('RGBA',(W,260));d=ImageDraw.Draw(im);ws=c['t'].split();best=[c['t']]
    if d.textlength(c['t'],font=font)>880:best=min(([' '.join(ws[:k]),' '.join(ws[k:])] for k in range(1,len(ws))),key=lambda q:max(d.textlength(x,font=font) for x in q))
    size=60
    while max(d.textlength(x,font=font) for x in best)>900:size-=2;font=font.font_variant(size=size)
    for k,x in enumerate(best):d.text(((W-d.textlength(x,font=font))/2,20+k*(size+16)),x,font=font,fill='white',stroke_width=6,stroke_fill=(15,12,10))
    font=font.font_variant(size=60);p=f'{out}/t{i:02d}.png';im.save(p);inp+=['-loop','1','-framerate',str(FPS),'-t',str(F[-1]/FPS),'-i',p];flt+=f"[{last}][{i+1}:v]overlay=0:{int(H*.685)}:enable='between(t,{c['s']},{c['e']})'[v{i}];";last=f'v{i}'
mp4=f'{out}/{name}.mp4'
sh('ffmpeg','-y','-v','error','-i',f'{out}/cut.mp4',*inp,'-i',f'{ep}/mix.mp3','-filter_complex',flt[:-1],'-map',f'[{last}]','-map',f'{len(E["subs"])+1}:a','-c:v','libx264','-crf','19','-preset','medium','-maxrate','16M','-bufsize','32M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-t',str(F[-1]/FPS),'-movflags','+faststart',mp4)
sh('ffmpeg','-y','-v','error','-ss','0','-i',mp4,'-frames:v','1','-q:v','3',f'{out}/{name}-first.jpg');sel='+'.join(f'eq(n,{(F[i]+F[i+1])//2})' for i in range(len(E['shots'])))
sh('ffmpeg','-y','-v','error','-i',mp4,'-vf',f"select='{sel}',scale=270:-1,tile=8x{math.ceil(len(E['shots'])/8)}",'-frames:v','1','-q:v','4',f'{out}/{name}-sheet.jpg')
print(mp4,os.path.getsize(mp4)//1024,'KB')
