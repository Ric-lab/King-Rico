# A luz de cada cidade para o Rico Robot (dono, 01/01/2027: a imagem dele "tem luz aplicada e isso precisa ser ajustado em cada cidade do jogo").
# Uso: python luz.py <pasta assets/scenes do jogo montado> <saída .mjs>. A cor do céu, do chão e dos dois lados sai da própria pintura, na altura em que ele fica; a direção e a cor do sol, da lua ou das lâmpadas é escolhida olhando a pintura.
import sys,json,os,numpy as np
from PIL import Image
P,SAI=sys.argv[1],sys.argv[2]
# de onde vem a luz principal [direita, cima, frente], cor dela, força; céu, chão e contorno: quanto pesa cada um; contorno em par é [esquerda, direita]; bola: quanto o cristal ilumina o pelo em volta
SOL,OURO,LUA,FRIO,POENTE=(1,.96,.86),(1,.78,.42),(.72,.82,1),(.80,.88,1),(1,.56,.26)
L={
'circus':{'sol':((-.55,.45,.70),(1,.84,.70),.50,.58,.50,(.62,.40),.16)},
'egypt':{'sol':((-.20,.55,.80),(1,.90,.70),.52,.60,.56,(.55,.55),.10),'noon':((-.50,.80,.50),SOL,.72,.58,.58,(.35,.25),.05),'dusk':((-.15,.10,.60),(1,.56,.44),.26,.50,.44,(.95,.80),.26),'night':((-.45,.70,.55),LUA,.26,.48,.34,(.45,.85),.42),'dawn':((-.25,.45,.80),(1,.84,.80),.44,.60,.56,(.55,.45),.14)},
'paris':{'sol':((.05,.50,.85),(1,.90,.72),.50,.60,.58,(.55,.55),.10),'noon':((-.35,.85,.50),SOL,.70,.58,.60,(.32,.30),.05),'dusk':((0,.15,.60),(1,.60,.52),.28,.50,.46,(.85,.85),.26),'night':((.60,.25,.60),OURO,.30,.44,.36,(.45,.85),.42),'storm':((.55,.30,.60),OURO,.24,.48,.38,(.42,.70),.38),'dawn':((.05,.45,.80),(1,.86,.84),.44,.60,.58,(.48,.48),.14)},
'new-york':{'sol':((0,.50,.85),(1,.90,.72),.50,.60,.52,(.58,.52),.10),'noon':((-.40,.80,.50),SOL,.68,.60,.58,(.35,.28),.05),'dusk':((.02,.12,.60),(1,.58,.42),.28,.50,.46,(.90,.85),.26),'night':((-.55,.40,.60),(1,.88,.66),.24,.48,.36,(.66,.58),.44),'storm':((-.45,.60,.60),FRIO,.22,.52,.40,(.45,.42),.38),'dawn':((.05,.45,.80),(1,.86,.84),.44,.60,.58,(.48,.48),.14)},
'fuji':{'sol':((-.45,.75,.60),(1,.95,.92),.58,.60,.60,(.35,.38),.07)},
'great-wall':{'sol':((-.65,.65,.50),(1,.93,.76),.66,.55,.58,(.40,.22),.06)},
'taj-mahal':{'sol':((.15,.85,.35),(1,.90,.62),.34,.54,.62,(.60,.80),.34)},
'london':{'sol':((-.10,.50,.85),(1,.90,.74),.50,.60,.58,(.58,.48),.10),'noon':((-.50,.75,.55),SOL,.68,.58,.60,(.35,.28),.05),'dusk':((-.05,.15,.60),(1,.60,.44),.28,.50,.46,(.92,.80),.26),'night':((.60,.25,.60),OURO,.28,.48,.36,(.42,.82),.42),'storm':((.55,.30,.60),OURO,.22,.48,.38,(.40,.68),.38),'dawn':((-.05,.45,.80),(1,.88,.84),.44,.60,.58,(.48,.45),.14)},
'moscow':{'sol':((-.30,.55,.75),(.96,.90,1),.36,.54,.64,(.50,.50),.24)},
'rio':{'sol':((-.40,.80,.55),SOL,.66,.58,.60,(.32,.34),.05)},
'mediterranean':{'sol':((-.45,.78,.55),SOL,.66,.60,.66,(.35,.32),.06)},
'dubai':{'sol':((-.70,.15,.55),(1,.72,.36),.38,.46,.36,(.95,.55),.44)},
'sydney':{'sol':((.50,.75,.55),SOL,.66,.58,.60,(.28,.38),.06)},
'moon':{'sol':((-.75,.50,.45),(1,.99,.96),.90,.26,.44,(.30,.58),.34)},
'space':{'sol':((-.55,.25,.60),(1,.80,.52),.38,.46,.50,(.85,.65),.44)}}
def tinge(c,q):c=np.float32(c)/max(max(c),1e-3);return 1-q+q*c
def zona(a,x0,y0,x1,y1,claro=0): # média de um pedaço da pintura, em pontos do quadro de 863 de largura; claro: só a parte mais clara dele
 k=a.shape[1]/863;z=a[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].reshape(-1,3).astype(np.float32)
 if claro:l=z.mean(1);z=z[l>=np.quantile(l,1-claro)]
 return z.mean(0)
R={}
for id,horas in L.items():
 R[id]={}
 for h,(dir,cor,K,A,B,(E,F),bola) in horas.items():
  f=f'{P}/roda-{id}{"" if h=="sol" else "-"+h}.webp';a=np.asarray(Image.open(f).convert('RGB'));c=f'{P}/roda-chao-{id}-{h}.webp';ch=np.asarray(Image.open(c).convert('RGB')) if os.path.exists(c) else None
  ceu,esq,dr=zona(a,170,40,690,260),zona(a,120,120,330,470,.3),zona(a,540,120,750,470,.3);chao=zona(ch,170,40,690,500) if ch is not None else zona(a,170,640,690,1150)
  # Contorno forte vem de uma luz que se vê na pintura: o sol se pondo ou as lâmpadas dos monumentos. O fraco fica com a cor do fundo daquele lado.
  forte=POENTE if h=='dusk' else OURO if h in('night','storm') or id in('dubai','space','taj-mahal') else None;lados=[np.float32(tinge(c,.85))*(1-k)+np.float32(forte or (1,1,1))*k for c,k in ((esq,.72 if forte and E>=.6 else 0),(dr,.72 if forte and F>=.6 else 0))]
  n=np.float32(dir)/np.linalg.norm(dir);r=lambda v:[round(float(q),3) for q in v]
  R[id][h]={'dir':r(n),'luz':r(np.float32(cor)*K),'ceu':r(tinge(ceu,.48)*A),'chao':r(tinge(chao,.46)*B),'esq':r(lados[0]*E*(1.55 if forte and E>=.6 else 1)),'dir2':r(lados[1]*F*(1.55 if forte and F>=.6 else 1)),'bola':bola}
open(SAI,'w').write('// Gerado por arte/rico/luz.py: a luz de cada cidade, e de cada hora dela, para o Rico Robot.\n// dir: de onde vem a luz principal (direita, cima, frente); luz, ceu, chao: as três cores que iluminam o pelo; esq, dir2: o contorno de cada lado; bola: quanto o cristal ilumina o pelo em volta.\nexport const LUZ='+json.dumps(R,separators=(',',':')).replace('"','')
 .replace('great-wall','"great-wall"').replace('new-york','"new-york"').replace('taj-mahal','"taj-mahal"')+';\n')
print(len(R),'lugares,',sum(len(v) for v in R.values()),'luzes');[print(k,h,v['ceu'],v['chao'],v['esq'],v['dir2']) for k,q in R.items() for h,v in q.items()]
