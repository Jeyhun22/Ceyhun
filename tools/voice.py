"""script.json -> build/vo.wav + build/t.json (voice: Kokoro, word times: Parakeet). Models are free and run locally."""
import json,sys,os,glob,difflib,re
import numpy as np,soundfile as sf
ep=sys.argv[1];M=os.environ.get('MODELS','/tmp/tts');S=json.load(open(f'{ep}/script.json'));os.makedirs(f'{ep}/build',exist_ok=True)
from kokoro_onnx import Kokoro
k=Kokoro(f'{M}/kokoro-v1.0.int8.onnx',f'{M}/voices-v1.0.bin');R=24000;v=S.get('voice','bm_george')
buf=np.zeros(int(R*.05),np.float32);T=[]
for l in S['lines']:
    a,_=k.create(l['say'],voice=v,speed=S.get('speed',1.16),lang='en-gb' if v[0]=='b' else 'en-us');nz=np.where(np.abs(a)>.012)[0];a=a[max(0,nz[0]-400):nz[-1]+900]
    s=len(buf)/R;buf=np.concatenate([buf,a,np.zeros(int(l.get('gap',.25)*R),np.float32)]);T.append(dict(id=l['id'],cap=l.get('cap',l['say']),tr=l.get('tr',''),s=s,e=s+len(a)/R))
sf.write(f'{ep}/build/vo.wav',buf,R)
import sherpa_onnx
d=glob.glob(f'{M}/asr/*')[0];r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'/encoder.int8.onnx',decoder=d+'/decoder.int8.onnx',joiner=d+'/joiner.int8.onnx',tokens=d+'/tokens.txt',model_type='nemo_transducer',num_threads=2)
s=r.create_stream();s.accept_waveform(R,buf);r.decode_stream(s);W=[]
for tk,ts in zip(s.result.tokens,s.result.timestamps):
    if tk[0] in ' \u2581' or not W:W.append([tk.strip(' \u2581'),ts])
    else:W[-1][0]+=tk
n=lambda w:re.sub(r'\W','',w.lower());A=[n(w[0]) for w in W];B=[n(w) for l in T for w in l['cap'].split()];tm=[None]*len(B)
for i,j,c in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
    for q in range(c):tm[j+q]=float(W[i+q][1])
i=0
for l in T:
    c=l['cap'].split();w=tm[i:i+len(c)];i+=len(c);w[0]=l['s'] if w[0] is None else max(l['s'],w[0])
    for q in range(1,len(w)):
        if w[q] is None or w[q]<=w[q-1] or w[q]>l['e']:
            nx=next((w[z] for z in range(q+1,len(w)) if w[z] and w[z]>w[q-1]),l['e']);z=next((z for z in range(q+1,len(w)) if w[z]==nx),len(w));w[q]=w[q-1]+(nx-w[q-1])/(z-q+1)
    l['w']=[round(x,3) for x in w]
json.dump(dict(dur=len(buf)/R,lines=T),open(f'{ep}/build/t.json','w'));print('duration',round(len(buf)/R,2));print('heard:',s.result.text);print('unmatched words:',tm.count(None))
