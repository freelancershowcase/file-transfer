from PIL import Image, ImageFilter
import numpy as np
D='/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit03/'
dif=np.asarray(Image.open(D+'male_casualsuit03_diffuse.png').convert('RGB')).astype(np.float32)/255
ao=np.asarray(Image.open(D+'male_casualsuit03_ao.png').convert('L')).astype(np.float32)/255
H,W=ao.shape; rng=np.random.default_rng(7)
blur=lambda a,r: np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
X=np.arange(W)[None,:]/W; Y=np.arange(H)[:,None]/H
r,g,b=dif[...,0],dif[...,1],dif[...,2]
blue=((b>r+0.05)&(b>0.12)).astype(np.float32)
denim=(blur(blue,14)>0.25).astype(np.float32)*((Y<0.62)&(X<0.82))
denim=blur(denim,1.5)
lum=blur(dif.mean(2),2)
noise=lambda s: blur(rng.random((H,W)).astype(np.float32),s)
grain=(noise(1)-0.5)*0.12+(noise(6)-0.5)*0.25
aot=0.55+0.45*ao
ref=np.median(lum[denim>0.5])
def build(shirt_col, trouser_col, stains, path):
    shirt=np.array(shirt_col)[None,None,:]*(aot+grain*0.5)[...,None]
    if stains:
        st=np.clip((noise(14)-0.5)*9,0,1)*np.clip((noise(3)-0.42)*4,0,1)*0.6
        shirt=shirt*(1-st[...,None])+np.array([0.62,0.48,0.33])*st[...,None]*aot[...,None]
    tr=np.array(trouser_col)[None,None,:]*np.clip(0.75+0.6*(lum-ref),0.5,1.2)[...,None]*aot[...,None]*(1+grain*0.6)[...,None]
    out=shirt*(1-denim[...,None])+tr*denim[...,None]
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(path)
build((0.80,0.76,0.67),(0.16,0.155,0.15),True,'/home/claude/rs-chars/textures/hope_suit_diffuse.png')
build((0.82,0.77,0.66),(0.17,0.13,0.10),False,'/home/claude/rs-chars/textures/dani_suit_diffuse.png')
Image.open('/home/claude/rs-chars/textures/hope_suit_diffuse.png').resize((500,500)).save('/tmp/hs.png')
