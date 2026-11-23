"""Trim edge silence from vo/tight phrases and shift word times. Usage: python trim.py"""
import json,subprocess,numpy as np
V='/home/claude/ep1/vo'; T=json.load(open(f'{V}/tight.json')); SR=48000
for pid,d in T.items():
    p=f'{V}/tight/{pid}.wav'
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.float32).copy()
    hop=240; env=20*np.log10(np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a)-hop,hop)])+1e-9)
    on=np.where(env>env.max()-35)[0]; s=max(0,on[0]*hop/SR-0.05); e=min(len(a)/SR,(on[-1]+1)*hop/SR+0.08)
    b=a[int(s*SR):int(e*SR)].copy(); f=int(0.008*SR); b[:f]*=np.linspace(0,1,f); b[-f:]*=np.linspace(1,0,f)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-c:a','pcm_s24le',p],input=b.tobytes())
    d['dur']=round(len(b)/SR,3); d['words']=[[w,round(max(0,t-s),3)] for w,t in d['words']]
json.dump(T,open(f'{V}/tight.json','w'),indent=1)
