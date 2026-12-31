import cv2,sys
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'bola')
from borda import cabeca,patas
from prova import vidro
v=vidro('cristal-2.png')
for nome,rg,n in (('b1',203,'parado'),('b2',188,'parado'),('b3',156,'parado'),('s',188,'suspense'),('p',188,'premio')):
    o=cabeca(rg,n,v);cv2.imwrite(S+f'bola/{nome}-corpo.png',o);cv2.imwrite(S+f'bola/{nome}-patas.png',patas(o))
