using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The three reels: paper, symbols with motion blur, prize halos and paylines, the lilac velvet
// that lifts on touch, spin and prize, the third reel anticipation, the drum shade, the dividers
// and the gold bars. The group is the web .park-cabinet-body: the reel camera scales it.
// Each cell slot (3 columns x 4 rows, the top one entering) has two halo frames and two symbol
// images (the lower and upper blur levels), in the Window mask of the Slot prefab.
public sealed class RicoReels : RicoPart {
    [SerializeField] Image paper,barTop,barBot;
    [SerializeField] Rect barTopSpot,barBotSpot;
    [SerializeField] Image[] haloA=new Image[12],haloB=new Image[12],symA=new Image[12],symB=new Image[12];
    // By symbol id: sharp art (s), blur 4 (n) and blur 8 (m) copies, and the symbol rectangle in its cell.
    [SerializeField] Sprite[] sharp=new Sprite[16],soft=new Sprite[16],softer=new Sprite[16];
    [SerializeField] Rect[] symbolSpots=new Rect[16];
    [SerializeField] Sprite[] haloFrames=new Sprite[5];
    [SerializeField] Vector2 haloSize;
    [SerializeField] Image[] paylines=new Image[8];
    [SerializeField] Image[] velvets=new Image[3];
    [SerializeField] Material dim;
    [Header("Third reel anticipation (park-antic-fx)")]
    [SerializeField] RectTransform antic;
    [SerializeField] Image anticGlow;
    [SerializeField] Image[] signs=new Image[10];
    [SerializeField] Sprite goldStar,amberStar,redCross;
    float lightOn=-10;
    Material glow;bool glowRed=true;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        anticGlow.material=glow=new Material(anticGlow.material);
        Glow(false);
    }

    // A spin lifts the velvet from now on.
    public void Lift(float now){lightOn=now;}

    // ---- Fortune Circus reelStop / reelsFrame, one plan per column ----
    // A tape runs up to v0 px/ms in A ms, then brakes onto the target 128 px symbol step.
    // Quick stop (the base game): linear brake 10 px past the target and a 135 ms smoothstep back.
    // Soft suspense (third reel, manual spin): long gentle approach, one more symbol in 950 ms, bounce.
    // Big suspense (third reel, auto spin): ease-out-back brake, 420 ms creep, one more symbol in 700 ms.
    public const int Quick=0,Soft=1,Big=2;
    struct Course{public int mode,count;public float delay,s,D,ps,pe,pf,impact,land;}
    readonly Course[] plans=new Course[3];
    float v0,A,spT;

    // Plans the three columns of a spin; `suspense` applies to the last one. Times in ms from the spin.
    public void Plan(bool fast,int suspense){
        spT=fast?.6f:1;v0=3.35f*(fast?1.35f:1);A=fast?115:155;
        const float K=4.2f;float P0=-v0*A/2,Dmin=900*spT;
        for(int col=0;col<3;col++){
            int mode=col==2?suspense:Quick;
            float delay=col*85,T=(fast?1190:1810)+col*305-delay;
            float s0=Mathf.Max(A,T-Dmin),pe=Mathf.Floor((PAt(s0)+v0*(T-s0)/K)/128)*128;
            float s=(pe-P0-v0*T/K)/(v0*(1-1/K)),D=T-s;
            if(s<A){s=A;pe=Mathf.Max(128,Mathf.Ceil(PAt(A)/128)*128+128);D=K*(pe-PAt(A))/v0;}
            if(mode==Soft){
                const float r=.42f;float D1=1500*spT;
                pe=Mathf.Floor((PAt(T-D1)+r*v0*D1)/128)*128;
                s=Mathf.Max(A,(pe-P0-r*v0*T)/((1-r)*v0));D=T-s;
            }
            if(mode==Quick){
                float end=T-135;
                pe=Mathf.Floor((PAt(end-85)-10)/128)*128;D=2*(PAt(end)-pe-10)/v0;s=end-D;
            }
            var pl=new Course{mode=mode,delay=delay,s=s,D=D,ps=PAt(s),pe=pe,pf=pe+(mode==Quick?0:128),impact=-1,land=-1};
            pl.count=Mathf.RoundToInt(pl.pf/128);
            plans[col]=pl;
            // The web checks contact and rest once per frame; at 1 ms the events land on the same frame.
            for(float t=0;t<12000&&plans[col].land<0;t++){
                Motion(col,t,out _,out _,out bool hit,out bool rest);
                if(hit&&plans[col].impact<0)plans[col].impact=t+delay;
                if(rest)plans[col].land=t+delay;
            }
        }
    }
    public float ImpactAt(int col)=>plans[col].impact;
    public float LandAt(int col)=>plans[col].land;

    static float PAt(float t,float v0,float A)=>t<A?v0*t*t/(2*A):-v0*A/2+v0*t;
    float PAt(float t)=>PAt(t,v0,A);
    static float Herm(float u,float p0,float p1,float m0,float m1){float u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*p0+(u3-2*u2+u)*m0+(-2*u3+3*u2)*p1+(u3-u2)*m1;}
    static float DHerm(float u,float p0,float p1,float m0,float m1){float u2=u*u;return (6*u2-6*u)*p0+(3*u2-4*u+1)*m0+(-6*u2+6*u)*p1+(3*u2-2*u)*m1;}
    static float Eob(float u){float x=u-1;return 1+2.2f*x*x*x+1.2f*x*x;}
    static float DEob(float u){float x=u-1;return 6.6f*x*x+2.4f*x;}

    // Travel p (px), speed v (px/ms), contact and rest of a column `t` ms after its own start.
    void Motion(int col,float t,out float p,out float v,out bool hit,out bool rest){
        var c=plans[col];hit=rest=false;
        if(t<c.s){p=PAt(t);v=t<A?v0*t/A:v0;return;}
        float e1=c.s+c.D;
        if(c.mode==Quick){
            if(t<e1){float u=(t-c.s)/c.D;p=c.ps+v0*c.D*u*(1-u/2);v=v0*(1-u);}
            else{float u=Mathf.Min(1,(t-e1)/135);p=c.pf+10*(1-u*u*(3-2*u));v=0;rest=u>=1;}
            hit=p>=c.pf;return;
        }
        if(c.mode==Soft){
            float m0=v0*c.D,m1=.25f*c.D,S2=950*spT,e2=e1+S2,B=240*spT;
            if(t<e1){float u=(t-c.s)/c.D;p=Herm(u,c.ps,c.pe,m0,m1);v=Mathf.Abs(DHerm(u,c.ps,c.pe,m0,m1)/c.D);}
            else if(t<e2){float u=(t-e1)/S2,n0=.25f*S2;p=Herm(u,c.pe,c.pf,n0,0);v=Mathf.Abs(DHerm(u,c.pe,c.pf,n0,0)/S2);hit=u>.985f;}
            else if(t<e2+B){float u=(t-e2)/B;p=c.pf+4*Mathf.Sin(Mathf.PI*u)*(1-u);v=0;hit=true;}
            else{p=c.pf;v=0;hit=rest=true;}
            return;
        }
        float H=420*spT,L=700*spT,d=c.pe-c.ps;
        if(t<e1){float u=(t-c.s)/c.D;p=c.ps+d*Eob(u);v=Mathf.Abs(d*DEob(u)/c.D);}
        else if(t<e1+H){float u=(t-e1)/H;p=c.pe+10*u*u;v=20*u/H;}
        else if(t<e1+H+L){float u=(t-e1-H)/L,w=u*u*(3-2*u);p=c.pe+10+118*Eob(w);v=Mathf.Abs(118*DEob(w)*6*u*(1-u)/L);hit=Eob(w)>=1;}
        else{p=c.pf;v=0;hit=rest=true;}
    }

    // ---- reel camera: .park-cabinet-body scale and translate (spin-v7.css) ----
    // Pushes by zoom level (still, small, medium, large, max): scale and lift in stage px.
    static readonly float[] Push={1,1.007f,1.023f,1.035f,1.052f},Rise={0,-1.2f,-4,-6,-9};
    // Scale origin in design px, measured on the web preview (390 x 844): the reel window grows around it.
    const float CamX=195,CamY=237.5f,StagePx=390f/453;
    float camFrom=1,camLiftFrom,camTo=1,camLiftTo,camAt=-10,camDur=.29f;bool camRoll;
    float camS=1,camL;

    // 0 rest, 1 roll, 2 prize; level 0..4 (Push). Each change retargets like a CSS transition:
    // .83 s ease-in-out into the roll, .29 s cubic-bezier(.2,.65,.35,1) otherwise.
    void Camera(float now,int mode,int level){
        float to=mode==0?1:Push[level],lift=mode==0?0:Rise[level]*StagePx;
        if(to!=camTo||lift!=camLiftTo){
            camFrom=camS;camLiftFrom=camL;camTo=to;camLiftTo=lift;camAt=now;
            camRoll=mode==1;camDur=camRoll?.83f:.29f;
        }
        float u=Mathf.Clamp01((now-camAt)/camDur),e=camRoll?EaseInOut(u):Bezier(.2f,.65f,.35f,1,u);
        camS=camFrom+(camTo-camFrom)*e;camL=camLiftFrom+(camLiftTo-camLiftFrom)*e;
        // y' = c + s (y - c) + lift is a scale around c + lift / (1 - s): the pivot of this group.
        var rt=(RectTransform)transform;
        float cy=Mathf.Abs(1-camS)<1e-5f?CamY:CamY+camL/(1-camS);
        rt.pivot=new Vector2(CamX/Width,1-cy/Height);
        rt.anchoredPosition=new Vector2(CamX,-cy);
        rt.localScale=new Vector3(camS,camS,1);
    }

    // ---- anticipation layer on the third reel (circus-aaa-fx.js paintCue) ----
    // The layer spans the third reel shell (126 x 384 canvas units at 263.38, 183.31, 128.62 x 383.84).
    const float AnticX=263.38f,AnticY=183.31f,AnticW=128.62f,AnticH=383.84f;
    void Glow(bool red){
        if(red==glowRed)return;glowRed=red;
        // Gold: linear-gradient(#ffec8466, #ffae2614 30% 70%, #ffec8466), inset 0 0 23px 4px #ffcc4099.
        // Villain: linear-gradient(#ff405080, #be0e2226 30% 70%, #ff405080), inset 0 0 26px 5px #f21c30aa.
        glow.SetColor("_Edge",red?Hex("ff4050",128/255f):Hex("ffec84",102/255f));
        glow.SetColor("_Mid",red?Hex("be0e22",34/255f):Hex("ffae26",20/255f));
        glow.SetColor("_Glow",red?Hex("f21c30",170/255f):Hex("ffcc40",153/255f));
        glow.SetVector("_Shadow",new Vector4(126,384,red?26:23,red?5:4));
    }
    void PaintAntic(float now){
        bool on=game.antic;
        RicoUI.Show(antic.gameObject,on);
        if(!on)return;
        bool red=game.villain;Glow(red);
        RicoUI.Frame(antic,AnticX,AnticY,AnticW,AnticH);
        RicoUI.Place(anticGlow,AnticX+AnticW/2,AnticY+AnticH/2,AnticW,AnticH);
        float kx=AnticW/126,ky=AnticH/384,ms=now*1000;
        for(int i=0;i<10;i++){
            float t=(ms/720+i*.382f)%1;
            float x=(i%2==1?108:18)+2*Mathf.Sin(i*5+t*2),y=40+i*33+(.5f-t)*46,r=10+(i*3%5);
            float alpha=Mathf.Min(1,Mathf.Min(t*5,(1-t)*3));
            var img=signs[i];
            img.sprite=red?redCross:i%3==0?goldStar:amberStar;
            // Sign sprites span 2.32 r (the aura of 1.15 r and the cross glow of 1.15 r).
            float turn=(t-.5f)*(red?.45f:.75f)*Mathf.Rad2Deg;
            RicoUI.Place(img,AnticX+x*kx,AnticY+y*ky,2.32f*r*kx,2.32f*r*ky,turn);
            img.color=new Color(1,1,1,alpha);
        }
    }

    public void Paint(float now,float elapsed,float age,bool prize,float viewW,int camera,int level){
        Camera(now,camera,level);
        bool rolling=game.Rolling;int lines=game.lines;
        int[] board=game.board,next=game.next,tape=RicoRules.Tape;
        RicoUI.Place(paper,195,ReelTop+(ReelBottom-ReelTop)/2,Mathf.Max(394,viewW+4),ReelBottom-ReelTop);
        bool lit=!rolling&&age<1.87f&&lines!=0;
        // parkReelWin / fcBeat: .58 s ease-in-out between the 0% and 50% keyframes.
        float beatT=(age%.58f)/.58f,beatTri=beatT<.5f?beatT*2:2-beatT*2,beat=beatTri*beatTri*(3-2*beatTri);
        for(int col=0;col<3;col++){
            float x=CellX[col]+CellW/2;
            Motion(col,Mathf.Max(0,elapsed*1000-plans[col].delay),out float travel,out float speed,out _,out _);
            int count=plans[col].count;
            float p=rolling?travel/128:0;
            if(!rolling)speed=0;
            // reel-tape.js motionBlur: (|v| px/ms - .25) * 2.55, capped at 9, in steps of .5.
            float blur=Mathf.Round(Mathf.Min(9,Mathf.Max(0,(speed-.25f)*2.55f))*2)/2;
            int whole=Mathf.FloorToInt(p);
            for(int row=-1;row<3;row++){
                int slot=col*4+row+1;
                Image ha=haloA[slot],hb=haloB[slot],a=symA[slot],b=symB[slot];
                int offset=row-whole;
                int index=offset>=0?board[offset*3+col]:offset>=-count&&offset<3-count?next[(offset+count)*3+col]:tape[(-offset+col*3)%tape.Length];
                float y=CellY0+CellH/2+RowPitch*(row+p-whole);
                bool visible=!(y+CellH/2<ReelTop||y-CellH/2>ReelBottom);
                bool hit=visible&&lit&&row>=0&&(lines&(1<<(row*3+col)))!=0;
                RicoUI.Show(ha,hit);RicoUI.Show(hb,hit);RicoUI.Show(a,visible);RicoUI.Show(b,visible&&blur>0);
                if(!visible)continue;
                if(hit){
                    // .park-win-fx: scale .96 -> 1, opacity .75 -> 1, between the two baked shadow keyframes.
                    float fs=.96f+.04f*beat,fo=.75f+.25f*beat;
                    float hy=CellY0+CellH/2+RowPitch*row-(row==2?.25f:2);
                    // Five baked frames of the shadow keyframes; the next frame fades in over the current one.
                    int f0=Mathf.Min(3,Mathf.FloorToInt(beat*4));float ff=beat*4-f0;
                    ha.sprite=haloFrames[f0];hb.sprite=haloFrames[f0+1];
                    RicoUI.Place(ha,x,hy,haloSize.x*fs,haloSize.y*fs);ha.color=new Color(1,1,1,fo);
                    RicoUI.Place(hb,x,hy,haloSize.x*fs,haloSize.y*fs);hb.color=new Color(1,1,1,fo*ff);
                }
                var sp=symbolSpots[index];
                float zoom=hit?1+.09f*beat:1;
                float cx=(sp.x+sp.width/2-CellW/2)*zoom,cy=(sp.y+sp.height/2-CellH/2)*zoom;
                float sw=sp.width*zoom,sh=sp.height*zoom;
                if(blur>0){
                    // Baked copies at blur 4 (n) and 8 (m): the lower level opaque, the next one faded in.
                    bool low=blur<4;
                    float wt=low?blur/4:Mathf.Min(1,(blur-4)/4);
                    float pw=low?0:BlurPadX*2,ph=low?0:BlurPadY*2;
                    a.sprite=low?sharp[index]:soft[index];b.sprite=low?soft[index]:softer[index];
                    RicoUI.Place(a,x+cx,y+cy,sw+pw,sh+ph);a.color=Color.white;Material(a,null);
                    RicoUI.Place(b,x+cx,y+cy,sw+BlurPadX*2,sh+BlurPadY*2);b.color=new Color(1,1,1,wt);
                    continue;
                }
                // .park-reel-cell[data-dimmed] > [data-sym]: brightness(.64) saturate(.78) while the prize shows.
                a.sprite=sharp[index];RicoUI.Place(a,x+cx,y+cy,sw,sh);a.color=Color.white;
                Material(a,lit&&!hit?dim:null);
            }
        }
        // Paylines (data-payline 0..7) fade in over .4 s above the symbols.
        float la=1-Mathf.Pow(1-Mathf.Clamp01(age/.4f),2);
        var path=RicoRules.Paths;
        for(int i=0;i<8;i++){
            int k=board[path[i,0]];
            bool on=lit&&k==board[path[i,1]]&&k==board[path[i,2]]&&(lines&(1<<path[i,0]))!=0;
            RicoUI.Show(paylines[i],on);
            if(on)paylines[i].color=new Color(1,1,1,la);
        }
        // Light mask: idle reels sit under lilac velvet; touch, spin and prizes sweep it off upward in 0.2 s.
        bool lifted=rolling||prize||game.Queued||game.HudHeld==1;
        if(!lifted)lightOn=-10;else if(lightOn<0)lightOn=now;
        float light=lifted?1-Mathf.Pow(1-Mathf.Clamp01((now-lightOn)/.2f),3):0;
        for(int col=0;col<3;col++){
            RicoUI.Show(velvets[col],light<1);
            float left=-4.05f+col*ColPitch;
            if(light<1)RicoUI.Place(velvets[col],left+132.69f/2,ReelTop-2*383.84f*light+383.84f*1.5f,132.69f,383.84f*3);
        }
        float barW=Mathf.Max(barTopSpot.width,viewW+8);
        RicoUI.Place(barTop,195,barTopSpot.y+barTopSpot.height/2,barW,barTopSpot.height);
        RicoUI.Place(barBot,195,barBotSpot.y+barBotSpot.height/2,barW,barBotSpot.height);
        PaintAntic(now);
    }
    static void Material(Image img,Material m){if(img.material!=(m??img.defaultMaterial))img.material=m;}
}
