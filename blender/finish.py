"""frames -> graded 1080x1920 clip, last frame held to the asked length, optional depth counter"""
import sys,glob,subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
n,dur,cnt=sys.argv[1],float(sys.argv[2]),len(sys.argv)>3;f=sorted(glob.glob(f'/tmp/bl/{n}/0*.jpg'));N=math.ceil(dur*24);FT=subprocess.run(['fc-match','-f','%{file}','Archivo Black'],capture_output=True,text=True).stdout
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-vf','eq=gamma=1.22:contrast=1.05:saturation=1.1,vignette=PI/7,noise=alls=3:allf=t','-c:v','libx264','-crf','20','-maxrate','14M','-bufsize','28M','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',f'/tmp/bl/{n}.mp4'],stdin=subprocess.PIPE)
for i in range(N):
    k=min(i,len(f)-1);im=Image.open(f[k]).convert('RGB')
    if i>=len(f):z=1+.0006*(i-len(f)+1);w,h=im.size;im=im.crop((w*(1-1/z)/2,h*(1-1/z)/2,w*(1+1/z)/2,h*(1+1/z)/2))
    im=im.resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
    if cnt:
        t=i/24;u=max(0,min(1,(t-.18)/2.17));e=u*u*u*(u*(6*u-15)+10);s=f'{round(85*e)} m';d=ImageDraw.Draw(im);F=ImageFont.truetype(FT,150);w=d.textlength(s,font=F);d.text((540-w/2,300),s,font=F,fill='#FFD23F',stroke_width=10,stroke_fill='#120A06')
    p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0;print(n,N/24)
