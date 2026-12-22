import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
im=np.array(Image.open('img/donbosco-mago.png').convert('RGBA')); a=im[...,3]; rgb=im[...,:3].astype(int)
T=float(sys.argv[1])
white=(a>150)&(rgb.min(-1)>195)&((rgb.max(-1)-rgb.min(-1))<35)
blue=(a>150)&(abs(rgb-[52,144,176]).sum(-1)<12)
trans=(a>150)&~white&~blue&(rgb.min(-1)>150)&((rgb.max(-1)-rgb.min(-1))<60)  # antialias blue-white
fig=(a>150)&~white&~blue&~trans
lf,nf=nd.label(fig); sf=nd.sum(fig,lf,range(1,nf+1)); small=np.isin(lf,[i+1 for i,v in enumerate(sf) if v<150]); fig=fig&~small; white=white|small
cw0=white|trans
lab,n=nd.label(cw0); adj=nd.binary_dilation(blue,iterations=2)&cw0
ids=np.unique(lab[adj]); cw=np.isin(lab,ids[ids>0])
db=nd.distance_transform_edt(~blue); df=nd.distance_transform_edt(~fig)
print('band', np.percentile(db[cw],[50,90,99,99.9]))
yy,xx=np.mgrid[:800,:800]; inside=np.hypot(xx-400,yy-380)<366
m=cw&inside&(db>T)&(df>3)
lab2,n2=nd.label(m); s=nd.sum(m,lab2,range(1,n2+1)); print(sorted(s)[-8:])
m=np.isin(lab2,[i+1 for i,v in enumerate(s) if v>500 and np.nonzero(lab2==i+1)[0].mean()>80])
zone=nd.binary_dilation(m,iterations=int(T)+8)&(cw|trans)&inside
zone=nd.binary_closing(zone,iterations=2)&~fig
col=np.array([52,144,176]); wt=np.array([253,253,253])
t=np.clip(df-5,0,1)[...,None]   # 0 -> white rim, 1 -> blue
new=(wt*(1-t)+col*t)
out=im.copy(); z=zone[...,None]
out[...,:3]=np.where(z,new,out[...,:3]).astype(np.uint8)
Image.fromarray(out).save('/tmp/fix.png')
bg=Image.new('RGB',(800,800),(200,200,200)); o=Image.fromarray(out); bg.paste(o,mask=o.split()[3]); bg.save('/tmp/fixv.png')
