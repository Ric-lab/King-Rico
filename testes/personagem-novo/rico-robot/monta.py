import cv2,numpy as np
D='/tmp/claude-0/s/542196066524/scratchpad/rr/';a=cv2.imread(D+'mesa-2.png');h,w=a.shape[:2]
F=[[(64,530),(68,555),(80,580),(93,601),(93,625),(95,650),(103,675),(114,695),(128,706),(145,712),(157,712),(167,717),(180,718),(195,716),(215,707),(235,692),(244,675),(248,655),(248,636),(258,641),(275,643),(290,640),(301,629),(304,616),(298,598),(280,578),(268,558),(250,538),(240,525),(230,500),(66,500)],
[(541,620),(543,635),(555,646),(570,648),(585,645),(600,636),(598,660),(601,680),(609,695),(626,710),(645,719),(662,722),(680,720),(692,714),(705,715),(720,707),(735,692),(745,670),(750,645),(751,615),(750,600),(762,580),(772,550),(772,520),(765,500),(625,500),(612,530),(595,548),(580,570),(570,585),(552,603)]]
m=np.zeros((h*4,w*4),np.uint8)
for f in F:cv2.fillPoly(m,[np.int32(np.array(f)*4)],255)
m=cv2.resize(cv2.GaussianBlur(m,(0,0),5),(w,h),interpolation=cv2.INTER_AREA);c=cv2.imread(D+'mesa-corpo.png',-1)
# os dois vãos brancos entre o braço e a barriga
g=a.astype(int);v=((g.min(2)>205)&(g.max(2)-g.min(2)<40)).astype(np.uint8);z=np.zeros_like(v);z[508:545,236:254]=1;z[508:545,592:614]=1;v=cv2.GaussianBlur(cv2.dilate(v*z,np.ones((3,3),np.uint8))*255,(0,0),.8);c[...,3]=np.minimum(c[...,3],255-v)
m[:610]=np.minimum(m[:610],c[:610,:,3]);cv2.imwrite(D+'patas.png',np.dstack([a,m]))
CX,CY,K=422,203,177/220
def cabeca(n,gira=0,dx=0,dy=0):
    o=cv2.imread(D+(f'oficial-{n}.png' if n!='hoje' else 'hoje.png'),-1).astype(np.float32);Y,X=np.mgrid[0:o.shape[0],0:o.shape[1]];o[...,3]*=np.clip(221.5-np.hypot(X-723.5,Y-247.5),0,1);o[...,:3]*=o[...,3:]/255;M=cv2.getRotationMatrix2D((724,248),gira,K);M[:,2]+=(CX+dx-724,CY+dy-248);return cv2.warpAffine(o,M,(w,h),flags=cv2.INTER_AREA)
def corpo(n,gira=0,dx=0,dy=0):
    b=c.astype(np.float32);b[...,:3]*=b[...,3:]/255;H=cabeca(n,gira,dx,dy);y,x=np.mgrid[0:h,0:w]
    s=np.clip(1-np.hypot(x-CX-dx,y-CY-dy-12)/190,0,1)[...,None]
    r=H+b*(1-H[...,3:]/255);A=r[...,3:];return np.dstack([np.where(A>0,r[...,:3]*255/np.maximum(A,1),0),A]).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    for n,g in (('parado',-7),('suspense',4),('premio',-10)):cv2.imwrite(D+f'p-{n}-corpo.png',corpo(n,g));cv2.imwrite(D+f'p-{n}-patas.png',cv2.imread(D+'patas.png',-1))
