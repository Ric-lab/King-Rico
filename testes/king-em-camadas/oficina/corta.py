# Separa o King aprovado em camadas, a 1280 px. Nada é redesenhado: cada camada leva os pixels da pose aprovada
# e só ganha pintura onde outra peça a escondia.
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
S=Path(__file__).resolve().parents[3]/'work/king-em-camadas'; N=1280
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)

def pose(n):
    p=np.load(S/f'p-{n}.npz'); return {k:(p[k].astype(np.float32) if p[k].ndim==3 else p[k].astype(np.float32)/255) for k in p.files}

def curva(pts,passo=12):
    """Catmull-Rom fechada pelos pontos."""
    p=np.float32(pts); n=len(p); out=[]
    for i in range(n):
        a,b,c,d=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        for t in np.linspace(0,1,passo,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.float32(out)

def forma(pts,macio=1.2,liso=True):
    im=np.zeros((N*2,N*2),np.uint8); q=curva(pts) if liso else np.float32(pts)
    cv2.fillPoly(im,[np.round(q*2*16).astype(np.int32)],255,cv2.LINE_AA,4)
    im=cv2.resize(im,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return cv2.GaussianBlur(im,(0,0),macio) if macio else im

def pinta(rgb,sei,alvo):
    """Continua a cor de `sei` por dentro de `alvo`, sem quina (superfície lisa)."""
    alvo=alvo&~sei; l,k=nd.label(alvo)      # ilha sem vizinho pintado não tem de onde tirar cor: fica como está
    if k:
        toca=np.unique(l[cv2.dilate(sei.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0]); alvo=np.isin(l,toca[toca>0])
    idx=-np.ones((N,N),np.int64); ys,xs=np.where(alvo); n=len(ys)
    if not n: return rgb
    idx[ys,xs]=np.arange(n); L=[];C=[];V=[]; B=np.zeros((n,3)); diag=np.zeros(n)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        y2,x2=ys+dy,xs+dx; ok=(y2>=0)&(y2<N)&(x2>=0)&(x2<N); y3,x3=y2.clip(0,N-1),x2.clip(0,N-1)
        a=ok&(idx[y3,x3]>=0); L.append(np.arange(n)[a]); C.append(idx[y3,x3][a]); V.append(-np.ones(a.sum())); diag+=a
        s=ok&sei[y3,x3]; B[s]+=rgb[y3[s],x3[s]]; diag+=s
    M=coo_matrix((np.concatenate(V+[np.maximum(diag,1e-6)]),(np.concatenate(L+[np.arange(n)]),np.concatenate(C+[np.arange(n)]))),(n,n)).tocsc()
    out=rgb.copy(); out[ys,xs]=splu(M).solve(B); return out

cresce=lambda m,r: cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
encolhe=lambda m,r: cv2.erode(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
macia=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
maior=lambda m: (lambda l,n: l==1+np.argmax(nd.sum(m,l,range(1,n+1))) if n else m)(*nd.label(m))

CABECA=[(522,262),(509,282),(497,304),(487,326),(481,351),(478,376),(475,398),(472,414),(461,422),(450,435),(442,451),(438,470),(438,486),(442,507),(452,527),(466,545),(481,558),(498,570),(520,582),(545,594),(570,604),(595,610),(622,614),(650,615),(680,613),(706,609),(732,602),(757,593),(782,580),(800,567),(817,557),(832,540),(845,521),(852,501),(854,479),(849,457),(840,439),(827,424),(813,415),(809,398),(804,376),(800,351),(793,326),(784,304),(771,283),(759,265),(748,245),(725,226),(690,214),(645,210),(600,213),(562,224),(538,242)]
TROMBA=[(612,424),(600,437),(593,452),(589,470),(589,489),(594,507),(602,529),(613,551),(622,570),(635,592),(647,611),(662,628),(678,641),(697,650),(717,654),(739,653),(757,647),(770,639),(782,628),(789,615),(791,603),(788,590),(780,578),(768,571),(755,569),(742,571),(731,579),(724,588),(718,579),(714,568),(712,556),(711,542),(713,526),(716,507),(717,489),(714,470),(707,452),(698,437),(686,424),(668,416),(650,413),(630,416)]

def cores(rgb,a):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    ouro=(r-b>45)&(g>b*1.05)&(r>g)&(r>95); verm=(r>g*2.1)&(r>b*1.7)&(r>48); azul=(b>r+22)&(b>g+8)&(b>60)
    return ouro&(a>.4),verm&(a>.4),azul&(a>.4)


OLHO_E=[(529,392),(532,376),(539,364),(550,354),(570,348.5),(588,352),(600,361),(607,374),(610.5,390),(608.5,405),(602,418),(591,427.5),(574,433),(556,430),(541,423),(532.5,412)]
OLHO_D=[(681.5,391),(685,371),(695,357),(717,348.5),(738,353.5),(752,365),(760,383),(760.5,400),(756.5,413),(746,423),(730,430),(714,432),(699,426.5),(688,415.5),(682.5,404)]
IRIS=((580,391),(709.8,391)); R_IRIS=29.3
B_CAI=[(814,690),(818,714),(838,745),(855,775),(863,798),(882,825),(899,848),(907,864),(911,887),(916,914),(919,937),(928,951),(942,958),(955,953),(963,941),(967,946),(978,963),(993,973),(1007,968),(1019,954),(1026,958),(1040,960),(1058,949),(1066,926),(1066,897),(1053,857),(1030,814),(999,764),(969,729),(953,713),(938,694),(915,668),(890,652),(860,648),(828,655)]
B_ABRE=[(810,690),(812,706),(824,730),(840,756),(854,780),(872,797),(902,817),(913,828),(930,842),(958,854),(972,862),(985,861),(1000,854),(1016,848),(1040,841),(1052,833),(1061,817),(1077,806),(1085,784),(1081,768),(1069,757),(1056,750),(1044,742),(1053,734),(1060,717),(1058,703),(1046,690),(1022,687),(1008,691),(997,694),(966,697),(952,697),(934,682),(912,664),(888,652),(860,648),(828,655)]
B_SOBE=[(845,748),(827,717),(812,690),(806,670),(810,647),(823,617),(840,587),(857,563),(871,545),(866,527),(864,510),(866,493),(874,480),(887,473),(896,472),(900,461),(910,447),(927,439),(947,436),(963,438),(977,447),(990,455),(1003,461),(1016,471),(1027,486),(1036,495),(1043,510),(1047,527),(1047,536),(1039,547),(1034,562),(1024,580),(1006,595),(993,603),(986,613),(973,636),(956,660),(940,680),(920,699),(909,709),(900,712),(880,723),(860,736)]
FUNDO=np.float32([120,150,190])

def sobre(base,cam):
    """Junta camadas (rgb, alfa) de trás para a frente, com alfa pré-multiplicado."""
    c,a=base
    for r,k in cam:
        k=k[...,None]; c=r*k+c*(1-k); a=k[...,0]+a*(1-k[...,0])
    return c,a

def espelha(im,eixo):
    M=np.float32([[-1,0,2*eixo],[0,1,0]]); return cv2.warpAffine(im,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)

def rosto(rgb,cab,tro,coroa,extra=None):
    """Rosto sem tromba e sem coroa: a pele continua por trás."""
    fora=(cresce(tro>.02,13)&(yy>452)|cresce(tro>.02,3)&(yy>428))|cresce(coroa,11)|cresce((rgb[...,0]>rgb[...,2]*1.25)&(yy>560),3)
    if extra is not None: fora|=extra
    sei=(cab>.97)&~fora
    return pinta(rgb,sei,cresce(cab>.01,4))

def linha(pontos,larg,macio=1.):
    im=np.zeros((N*4//4,N),np.uint8); q=np.float32(pontos); t=np.linspace(0,1,80)
    from scipy.interpolate import make_interp_spline
    u=np.linspace(0,1,len(q)); c=make_interp_spline(u,q,k=min(3,len(q)-1))(t)
    cv2.polylines(im,[np.round(c*16).astype(np.int32)],False,255,larg,cv2.LINE_AA,4); return cv2.GaussianBlur(im.astype(np.float32)/255,(0,0),macio)

def tudo():
    P={n:pose(n) for n in ('master','land','sad','look','blink','happy','cheerRise','surprised')}
    m=P['master']; rgb,a=m['corpo'],m['corpo_a']; ouro,verm,azul=cores(rgb,a); C={}
    reg=lambda x0,y0,x1,y1:(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)
    coroa=(ouro|(azul&(np.hypot(xx-643,yy-207)<34)))&reg(470,0,800,272); coroa=nd.binary_fill_holes(cv2.morphologyEx(maior(coroa).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))>0)
    gola=((ouro|verm)&reg(340,545,955,742))|(np.hypot(xx-647,yy-667)<50); gola=maior(nd.binary_opening(gola,iterations=2)); gola=nd.binary_fill_holes(cv2.morphologyEx(gola.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))>0)
    cab,tro=forma(CABECA),forma(TROMBA)
    # tromba: nasce aos poucos entre os olhos
    C['tromba']=(rgb,tro*np.clip((yy-416)/44,0,1)*a)
    k=np.clip(macia(coroa,1.1)*1.5-.12,0,1); longe=nd.distance_transform_edt(~coroa); faixa=np.clip(1-(longe-1)/9,0,1)*(cab>.5)*(yy>236); C['coroa']=(rgb,np.maximum(k,faixa)*a)
    # rosto: sem sobrancelha, sem risco da boca, sem tromba, com os olhos vazados
    escuro=rgb.max(-1)<118
    sob=cresce(escuro&reg(515,272,770,328),5); risco=cresce(linha([(556,511),(568,523),(582,533),(598,541),(615,545)],7,.1)>.1,3)|cresce(linha([(748,511),(738,522),(726,532),(711,541)],7,.1)>.1,3)
    olhos=np.maximum(forma(OLHO_E,.9),forma(OLHO_D,.9))
    liso=rosto(rgb,cab,tro,coroa,sob|risco|cresce(olhos>.05,3))
    base=rosto(rgb,cab,tro,coroa,sob|risco)
    C['rosto']=(base,cab*(1-olhos))
    # sobrancelhas e boca fechada: o que o desenho tem a mais que a pele lisa
    for lado,x0,x1 in (('E',510,612),('D',672,775)):
        r=reg(x0,266,x1,332)&encolhe(cab>.99,6); al=np.clip((base.sum(-1)-rgb.sum(-1))/np.maximum(base.sum(-1)-190,40),0,1)
        al=np.where(r,np.clip((al-.06)/.80,0,1),0); al=al*cresce(maior(al>.5),4); nucleo=(al>.9)&r; near=nd.distance_transform_edt(~nucleo,return_distances=False,return_indices=True)
        C['sobrancelha'+lado]=(rgb[near[0],near[1]],al)
    C['sorriso']=(np.broadcast_to(np.float32([56,17,74]),rgb.shape).copy(),np.clip(linha([(555,510),(566,522),(581,532),(598,540),(616,545),(660,548),(700,544),(712,541),(726,532),(738,522),(749,510)],3,1.0)*1.12,0,.95))
    # olhos: o branco inteiro (a pose que olha para baixo mostra a parte de cima), a íris solta e as pálpebras
    alvo=cresce(olhos>.02,4); br=P['look']['corpo']; claro=lambda c:(c.min(-1)>112)&(c.max(-1)-c.min(-1)<62)
    iris=np.maximum(*[np.hypot(xx-x,yy-y) for x,y in IRIS]) if 0 else np.minimum(np.hypot(xx-IRIS[0][0],yy-IRIS[0][1]),np.hypot(xx-IRIS[1][0],yy-IRIS[1][1]))
    s1=claro(rgb)&(olhos>.9)&(iris>R_IRIS+4); s2=claro(br)&(olhos>.9)&~s1&encolhe(claro(br),3)
    dif=(rgb[s1&claro(br)]-br[s1&claro(br)]).mean(0); mist=np.where(s2[...,None],br+dif,rgb); mist=cv2.GaussianBlur(mist,(0,0),.8)
    C['branco']=(pinta(mist,s1|s2,alvo),macia(alvo,1.)*(olhos>-1))
    for lado,(cx,cy) in zip('ED',IRIS):
        d=np.hypot(xx-cx,yy-cy); C['iris'+lado]=(pinta(rgb,d<R_IRIS-.4,d<R_IRIS+5),np.clip((R_IRIS+.6-d)/1.6,0,1))
    fe=P['blink']['corpo']; C['palpebra']=(fe,macia(cresce(olhos>.02,3),.8))
    # boca aberta (pose de festa): o lado escondido pela tromba vem do outro lado da própria boca
    la=P['land']['corpo']; cabL=cab.copy(); f=cresce(tro>.02,3)&(yy>428); EIXO=652.5
    esp=espelha(la,EIXO); fesp=espelha(f.astype(np.float32),EIXO)>.01
    queixo=forma([(545,500),(552,520),(562,548),(574,575),(590,596),(612,611),(640,618),(670,618),(700,610),(722,596),(736,575),(748,548),(757,520),(762,500),(740,498),(700,500),(652,502),(605,500),(570,498)],1.5)
    dentro=(queixo>.5)|(cab>.97)
    cheio=np.where((f&~fesp)[...,None],esp,la); sei=dentro&~(f&fesp)&~cresce(coroa,5)
    borda=nd.distance_transform_edt(~f); mis=np.clip(1-(borda-1)/22,0,1)*(xx>EIXO)*(yy>500)*dentro; cheio=cheio*(1-mis[...,None])+esp*mis[...,None]
    for y in range(480,622):   # o meio: liga um lado ao outro acompanhando a curva do lábio
        xs=np.where(f[y]&fesp[y])[0]
        if len(xs)<3: continue
        x0,x1=xs[0]-1,xs[-1]+1; t=(xs-x0)/(x1-x0); b=5.5*4*t*(1-t)*np.clip((y-505)/20,0,1); yy2=np.clip(y-b,0,N-1); y0=yy2.astype(int); fr=(yy2-y0)[:,None]
        L=la[y0,x0]*(1-fr)+la[np.minimum(y0+1,N-1),x0]*fr; R=cheio[y0,x1]*(1-fr)+cheio[np.minimum(y0+1,N-1),x1]*fr; cheio[y,xs]=L*(1-t[:,None])+R*t[:,None]
    difm=np.abs(cv2.GaussianBlur(cheio,(0,0),1.2)-cv2.GaussianBlur(base,(0,0),1.2)).max(-1)
    zona=maior(nd.binary_opening((difm>13)&reg(530,492,772,622)&dentro,iterations=1)); zona=nd.binary_fill_holes(cresce(zona,5))&dentro
    C['aberta']=(cheio,macia(encolhe(zona,2),3.)*np.maximum(cab,np.clip(queixo*1.3,0,1)))
    # boca triste: só o risco, tirado da pose triste e fechado por trás da tromba
    C['triste']=(C['sorriso'][0],np.clip(linha([(556,551),(563,544),(574,538),(588,537),(603,540),(630,545),(660,547),(690,544),(714,540),(727,537),(739,543),(746,551)],3,1.0)*1.12,0,.95))
    # susto: a boca em "o", encaixada pela posição das presas
    su=P['surprised']['corpo']; e=(776-520)/(771-523.); M=np.float32([[1/e,0,523-520/e],[0,1/e,474-478/e]]); su=cv2.warpAffine(su,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    fo=cresce(tro>.02,4)&(yy>428); eo=617.; so=espelha(su,eo); feo=espelha(fo.astype(np.float32),eo)>.01
    oval=np.hypot((xx-eo)/37,(yy-566)/40); chO=np.where((fo&~feo)[...,None],so,su); m2=fo&feo
    chO=pinta(chO,(oval<1.25)&~m2,cresce(m2&(oval<1.2),1)); C['susto']=(chO,np.clip((1-oval)/.16,0,1))
    # gola: o lado que a tromba cobre é o espelho do outro
    g=np.clip(macia(gola,1.1)*1.5-.12,0,1); fg=cresce(tro>.02,10); eg=espelha(rgb,647); egm=espelha(gola.astype(np.float32),647)>.5
    wg=(np.clip(macia(cresce(tro>.02,14),5)*1.9-.45,0,1)*egm)[...,None]; corg=eg*wg+rgb*(1-wg); cheia=gola|(egm&fg)|(espelha(gola.astype(np.float32),647)>.5)&cresce(tro>.02,14)
    pesc=forma([(478,552),(520,586),(560,606),(592,632),(647,650),(702,632),(734,606),(774,586),(816,552),(770,540),(647,545),(524,540)],0)>.5; seig=encolhe(cheia,2)&~((cab>.02)&~fg)&~(fg&~egm)
    seig&=~((corg[...,2]>corg[...,1]*1.35)&(corg[...,2]>corg[...,0]*.62)&(np.hypot(xx-647,yy-667)>50))
    corg=pinta(corg*1.,seig,cresce(cheia|pesc,3)); corg=np.where((pesc&~seig)[...,None],corg*np.clip(.35+(yy-548)/130,.3,1)[...,None],corg)
    C['gola']=(corg,np.maximum(np.clip(macia(cheia,1.1)*1.5-.12,0,1),macia(pesc&cresce(cheia,40),1.2)))
    # orelhas: seguem por trás da cabeça, da coroa e da gola
    pele=(rgb[...,2]>rgb[...,1]+18)&(rgb[...,0]<rgb[...,2]*1.35); limpa=~cresce(cab>.02,3)&~cresce(coroa,4)&~cresce(cheia,4)
    for lado,sinal in (('E',-1),('D',1)):
        lado_ok=((xx-646)*sinal>0); vista=lado_ok&(yy>150)&(yy<634)&(a>.5)&limpa&pele
        if lado=='E': vista&=~((xx>330)&(yy>616))
        vista=maior(vista); ponta=np.abs(xx-646)
        tras=forma([(646+sinal*q[0],q[1]) for q in ((150,214),(118,236),(96,262),(110,330),(120,420),(120,520),(130,590),(190,606),(236,612),(262,600),(230,540),(240,430),(220,320),(190,240))],0)>.5
        cheiaO=vista|(tras&lado_ok); C['orelha'+lado]=(pinta(rgb,encolhe(vista,2),cresce(cheiaO,4)),np.where(cresce(vista,3)&~cresce(tras,1),a*macia(cresce(vista,2),1.),macia(cheiaO,1.1))*np.where(cresce(tras,3),1,np.clip(a*1.,0,1)))
    # corpo: sem o braço solto (a pose de braço erguido mostra o que há atrás dele) e completo por baixo da gola
    cr=P['cheerRise']; bc=forma(B_CAI); fb=macia(cresce(bc>.02,6),1.6); corpo=rgb.copy(); ca=a.copy()
    t=np.where((fb>.02)&(yy>=742),np.clip(fb*3,0,1),0); corpo=corpo*(1-t[...,None])+cr['corpo']*t[...,None]; ca=ca*(1-t)+cr['corpo_a']*t
    tampa=cresce(cheia,5)|(cab>.02)|(tro>.02)|cresce(coroa,5)|((fb>.02)&(yy<750)); acima=(yy<634)&(xx>352)|(yy<640)
    ombro=forma([(352,712),(372,676),(420,650),(520,640),(647,640),(774,640),(850,648),(872,690),(866,760),(850,800),(700,800),(430,800),(380,760)],0)>.5
    seic=(ca>.97)&~tampa&~acima; alvoC=(ombro|cresce(seic,1))&~seic
    peleC=(corpo[...,2]>corpo[...,1]+18)&(corpo[...,0]<corpo[...,2]*1.35); corpo=pinta(corpo,seic&(peleC|(yy>760)),alvoC&(yy<810)); ca=np.where(acima&~ombro,0,np.maximum(ca*~((fb>.3)&(yy<742)&~ombro)*~(cresce(cheia,5)&~ombro&(yy<742)),macia(ombro&(yy<790),1.)))
    ca=ca*~((xx>330)&(xx<470)&(yy<664)&~ombro)
    # capa continua para cima, por trás do braço, até a gola
    topo=forma([(846,700),(880,672),(915,672),(934,700),(929,752),(922,770),(850,770)],.8); seiK=(ca>.97)&(yy>752)&(yy<800)&(xx>845)&(xx<940)&~peleC
    cz=pinta(corpo,seiK,(topo>.01)&(yy<=752)); w=topo*np.clip((756-yy)/6,0,1)*np.clip((xx-846)/10,0,1); corpo=corpo*(1-w[...,None])+cz*np.clip(.5+(yy-690)/140,.45,1)[...,None]*w[...,None]; ca=np.maximum(ca*np.where((yy<752)&(xx>930),0,1),w)
    C['corpo']=(corpo,np.clip(ca,0,1))
    # braço solto: caído, aberto e erguido, com o ombro por baixo da gola
    for nome,q,pts in (('caido',m,B_CAI),('aberto',P['happy'],B_ABRE),('erguido',cr,B_SOBE)):
        fm=forma(pts); co=cores(q['corpo'],q['corpo_a']); cob=cresce((co[0]&(q['corpo'][...,2]<110)|co[1])&(yy<745),4) if nome!='erguido' else np.zeros((N,N),bool)
        dedao=(nome=='aberto')&(xx>995)&(yy<760); cob&=~dedao   # a ponta do polegar é creme: fica como no desenho
        capa_=(nome!='erguido')&co[1]&(yy>745)&(nd.distance_transform_edt(fm>.5)<14); capa_=cresce(capa_,2)   # lasca da capa vermelha encostada nos dedos sai do braço
        sei=(q['corpo_a']>.9)&~cob&~capa_&cresce(fm>.02,1)&((yy>745)|dedao|(q['corpo'][...,2]>q['corpo'][...,0]*.9)&(q['corpo'].max(-1)>70)|(nome=='erguido')); C[nome]=(pinta(q['corpo'],sei,cresce(fm>.02,2)),fm*np.where(dedao,q['corpo_a'],np.where(cob|(yy<700)&(nome!='erguido'),1,q['corpo_a']))*(1-macia(capa_,1.)))
    # cajado inteiro, com a sombra dele no corpo e os dedos na frente
    sm=m['sombra']*(a>.5); ca_,al_=sobre((np.zeros((N,N,3),np.float32),np.zeros((N,N),np.float32)),[(np.zeros((N,N,3),np.float32),sm),(m['cajado'],m['cajado_a']),(m['dedos'],m['dedos_a'])])
    C['cajado']=(ca_/np.maximum(al_[...,None],1e-3),al_)
    fundo=(np.zeros((N,N,3),np.float32),np.zeros((N,N),np.float32)); lum=lambda c:c@np.float32([.3,.55,.15])
    RF=sobre(fundo,[(rgb,a),(np.zeros_like(rgb),sm),(m['cajado'],m['cajado_a']),(m['dedos'],m['dedos_a'])])[0]
    def sombra(nome,antes,raio,teto=.8):
        b,ba=sobre(fundo,[C[k] for k in antes]); al=C[nome][1]; d=nd.distance_transform_edt(al<.5); k=np.clip(1-lum(RF)/np.maximum(lum(b),1),0,teto)*(ba>.97)*(a>.97)
        val=(d>1)&(ba>.97)&(a>.97)&(d<raio+4); num=cv2.GaussianBlur((k*val).astype(np.float32),(0,0),2.2); den=cv2.GaussianBlur(val.astype(np.float32),(0,0),2.2); k=num/np.maximum(den,1e-3)*(den>.02)
        near=nd.distance_transform_edt(~((d>1)&(d<4)&(ba>.97)),return_distances=False,return_indices=True); dentro=cv2.GaussianBlur(k[near[0],near[1]],(0,0),5)*macia(ba>.97,1.5)
        k=np.where(d<2,dentro,k)*np.clip(1-(d-raio*.35)/(raio*.65),0,1)*(nd.distance_transform_edt(al>.5)<26); return np.broadcast_to(np.float32([26,4,30]),rgb.shape).copy(),np.clip(k,0,teto).astype(np.float32)
    ros=['branco','irisE','irisD','rosto','sorriso']; fdo=['orelhaE','orelhaD','corpo','cajado']
    C['sCaido']=sombra('caido',fdo,26); C['sGola']=sombra('gola',fdo+['sCaido','caido'],26); C['sRosto']=sombra('rosto',fdo+['caido','sGola','gola'],24); C['sTromba']=sombra('tromba',fdo+['caido','sGola','gola','sRosto']+ros,30)
    C['sTromba']=(C['sTromba'][0],C['sTromba'][1]*np.clip((yy-440)/40,0,1))
    # pálpebra: a de cima leva os cílios; a de baixo só aparece com o olho fechado
    X=np.float32([521,545,570,595,613]); base_c=lambda x,x0,x1,yb,f: yb+f*(1-np.clip((x-(x0+x1)/2)/((x1-x0)/2),-1,1)**2)
    lin=np.where(xx<646,base_c(xx,521,613,403,19),base_c(xx,674,765,403,19)); fe,pa=C.pop('palpebra')
    C['palpebra']=(fe,pa*np.clip((lin+2.5-yy)/2.5,0,1)); C['palpebraBaixo']=(fe,pa*np.clip((yy-lin+3)/2.5,0,1))
    C['_']=dict(cab=cab,tro=tro,coroa=coroa,gola=gola,cheia=cheia,base=base,olhos=olhos,liso=liso)
    return P,C

ORDEM=('orelhaE','orelhaD','corpo','cajado','sCaido','caido','sGola','gola','sRosto','branco','irisE','irisD','rosto','sorriso','sobrancelhaE','sobrancelhaD','sTromba','tromba','coroa')
if __name__=='__main__':
    import pickle; P,C=tudo(); aux=C.pop('_'); pickle.dump((C,aux),open(S/'camadas.pkl','wb'))
    im=np.broadcast_to(FUNDO,(N,N,3)).astype(np.float32).copy(); a=np.ones((N,N),np.float32)
    m=P['master']; ref,_=sobre((im,a),[(m['corpo'],m['corpo_a']),(np.zeros((N,N,3),np.float32),m['sombra']),(m['cajado'],m['cajado_a']),(m['dedos'],m['dedos_a'])]); c,_=sobre((im,a),[C[k] for k in ORDEM])
    d=np.abs(cv2.GaussianBlur(c,(0,0),1.)-cv2.GaussianBlur(ref,(0,0),1.)).max(-1); al=m['corpo_a']; print('diferença média no King',d[al>.5].mean(),'acima de 24:',(d>24).mean()*100,'%')
    v=np.concatenate([c,np.dstack([np.clip(d*5,0,255)]*3)],1); Image.fromarray(v.clip(0,255).astype(np.uint8)).crop((140,140,2400,960)).resize((1130,410),Image.LANCZOS).save(S/'v-parado.png')
    cam=lambda ks: sobre((im,a),[C[k] for k in ks])[0]
    ros=['branco','irisE','irisD']; f=['orelhaE','orelhaD','corpo','cajado']; g=['sGola','gola','sRosto']; t=['sobrancelhaE','sobrancelhaD','sTromba','tromba','coroa']
    casos=[f+['aberto']+g+ros+['rosto','aberta']+t, f+g+ros+['rosto','aberta']+t+['erguido'], f+['sCaido','caido']+g+ros+['palpebraBaixo','palpebra','rosto','triste']+t, f+['sCaido','caido']+g+ros+['rosto','susto']+t]
    v=np.concatenate([cam(k)[170:900,300:1110] for k in casos],1); Image.fromarray(v.clip(0,255).astype(np.uint8)).resize((1944,438),Image.LANCZOS).save(S/'v-casos.png')
    z=np.concatenate([x[320:450,500:800] for x in (c,ref)],1); Image.fromarray(z.clip(0,255).astype(np.uint8)).resize((1500,325),Image.LANCZOS).save(S/'v-perto.png')
