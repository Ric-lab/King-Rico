# Peças de partida, a 1280 px: o King sem o cajado, o cajado sozinho, os dedos, para cada pose aprovada.
import sys, types
from pathlib import Path
import numpy as np, cv2
from PIL import Image
S=Path(__file__).resolve().parents[3]/'work/king-em-camadas'; SRC=S/'src'
fonte=(SRC/'scripts/characters/king-rico-cajado.py').read_text()
# mesma conta do script aprovado; só devolve as partes antes de juntar
fonte=fonte.replace("    out, oa = over(body, ba, st.clip(0, 255), sa)\n","    if PARTES is not None: PARTES[name]=dict(corpo=body.copy(),corpo_a=ba.copy(),cajado=st.clip(0,255).copy(),cajado_a=sa.copy(),dedos=rgb.copy(),dedos_a=hand.copy())\n    out, oa = over(body, ba, st.clip(0, 255), sa)\n")
fonte=fonte.replace('    cast = np.roll(','    corpo0 = body.copy(); cast = np.roll(').replace('corpo=body.copy(),','corpo=corpo0,sombra=(.36*cast*(1-sa)),')
m=types.ModuleType('cajado'); m.__file__=str(SRC/'scripts/characters/king-rico-cajado.py'); m.PARTES={}
exec(compile(fonte,m.__file__,'exec'),m.__dict__)
def roda(n):
    cv2.setNumThreads(1); twin={k:m.clean(m.cell(k)) for k in ('master','cheerRise')}
    im=m.king(n,twin); p=m.PARTES[n]; np.savez(S/f'p-{n}.npz',**{k:(v.clip(0,255).astype(np.uint8) if v.ndim==3 else (v*255).clip(0,255).astype(np.uint8)) for k,v in p.items()})
    ref=np.asarray(Image.open(SRC/f'assets/king-rico/violet-v4/{n}.webp').convert('RGBA')).astype(int); a=np.asarray(im).astype(int)
    d=np.abs(a[...,:3]*(a[...,3:]/255)-ref[...,:3]*(ref[...,3:]/255)).max(-1); return n,float(d.mean()),float(np.percentile(d,99.9))
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for r in p.imap_unordered(roda,['master','happy','cheerRise','cheer','look','sad','blink','wink','surprised','land']): print(r)
