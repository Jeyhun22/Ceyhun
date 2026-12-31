"""python tools/check.py FILE.mp4   refuses a video that is not fit to publish"""
import subprocess,sys,json,re
f=sys.argv[1];p=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout)
v=next(s for s in p['streams'] if s['codec_type']=='video');a=[s for s in p['streams'] if s['codec_type']=='audio'];d=float(p['format']['duration']);mb=int(p['format']['size'])/1e6
e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.0005:d=1.5','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
s=e[e.rfind('Summary:'):];I=float(re.search(r'I:\s+(-?[\d.]+) LUFS',s)[1]);pk=float(re.search(r'Peak:\s+(-?[\d.]+) dBFS',s)[1])
C={'1080x1920':(v['width'],v['height'])==(1080,1920),'20-60 s':20<=d<=60,'has sound':bool(a),'under 100 MB':mb<100,'loudness -17..-12 LUFS':-17<=I<=-12,'peak below 0 dBFS':pk<0,'no black gap':'black_start' not in e,'no frozen picture':'freeze_start' not in e}
print(f'{f}: {d:.1f}s {mb:.1f}MB {I} LUFS peak {pk} dBFS');[print(' ok ' if o else 'FAIL',n) for n,o in C.items()];sys.exit(0 if all(C.values()) else 1)
