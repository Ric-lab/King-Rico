"""Fundo do teste: colunas, palmeiras e piso do royal-egypt (V-109) com o céu de pôr do sol da imagem do dono."""
import sys,numpy as np
from PIL import Image,ImageFilter
egypt,ref,out=sys.argv[1:4]
E=Image.open(egypt).convert('RGB');W,H=E.size;e=np.asarray(E).astype(float)
M=Image.open(ref).convert('RGB');m=np.asarray(M).astype(float);mh,mw=m.shape[:2]
# Céu: cor de cada altura lida na faixa limpa do meio da imagem, acima da roda, e nuvens da mesma faixa.
band=m[:int(.165*mh),int(.40*mw):int(.60*mw)].mean(1)
sky_h=int(H*.62);ys=np.linspace(0,1,sky_h)
t=np.clip(ys/.42,0,1)*(len(band)-1)
sky=np.stack([np.interp(t,np.arange(len(band)),band[:,c]) for c in range(3)],1)[:,None,:].repeat(W,1)
cl=M.crop((int(.36*mw),int(.075*mh),int(.70*mw),int(.168*mh))).resize((W,int(H*.17)),Image.LANCZOS)
c=np.asarray(cl).astype(float);ch=c.shape[0];base=c.mean(1,keepdims=True);d=c-base
fade=np.clip(np.minimum(np.arange(ch)/60,(ch-np.arange(ch))/60),0,1)[:,None,None]
y0=int(H*.10);sky[y0:y0+ch]+=d*fade
sky[y0+ch-40:y0+2*ch-40]+=d[:, ::-1]*fade*.7
r,g,b=e[...,0],e[...,1],e[...,2];X=np.arange(W)[None].repeat(H,0)/W;Y=np.arange(H)[:,None].repeat(W,1)/H
col=np.where(Y<.145,.14,np.where(Y<.17,.13,.0725))
side=(X<col)|(X>1-col)
teal=(b>r+8)&(b>g-14)&(g>70)
palm=(g>b+22)&(g>r-18)&(Y<.13)&((X<.29)|(X>.72))
capital=side&(Y>.092)
keep=(palm|(capital&~(teal&(Y<.62)&(g>95)&(b<g+30)))).astype(np.uint8)*255
k=Image.fromarray(keep).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.9))
a=np.asarray(k).astype(float)[...,None]/255
res=e.copy();top=a[:sky_h]*e[:sky_h]+(1-a[:sky_h])*sky
mix=np.clip((np.arange(sky_h)-int(H*.50))/(H*.10),0,1)[:,None,None]
res[:sky_h]=top*(1-mix)+e[:sky_h]*mix
Image.fromarray(res.clip(0,255).astype(np.uint8)).save(out,quality=86,method=6)
