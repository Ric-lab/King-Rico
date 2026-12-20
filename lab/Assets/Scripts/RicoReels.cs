using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The three reels: paper, symbols with motion blur, prize halos and paylines, the third reel
// anticipation, the drum shade, the dividers and the gold bars (the idle reels stay fully lit: no
// lilac velvet over them, unlike the web). The group is the web .park-cabinet-body: the reel camera scales it.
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
    [SerializeField] Material dim;
    [Header("Third reel anticipation (park-antic-fx)")]
    [SerializeField] RectTransform antic;
    [SerializeField] Image anticGlow;
    [SerializeField] Image[] signs=new Image[10];
    [SerializeField] Sprite goldStar,amberStar,redCross;
    [Header("Good Luck: locked cells (paper, symbol, .park-lock-fx) and blank cells (fcShimmer)")]
    [SerializeField] Image[] lockPatch=new Image[9],lockSym=new Image[9],lockA=new Image[9],lockB=new Image[9],emptyGlow=new Image[9];
    [SerializeField] Sprite[] lockFrames=new Sprite[5];
    [SerializeField] Vector2 lockSize;
    Material glow;bool glowRed=true;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        anticGlow.material=glow=new Material(anticGlow.material);
        Glow(false);
    }

    // ---- the spin timing (RicoTape): one plan per column ----
    public const int Quick=RicoTape.Quick,Soft=RicoTape.Soft,Big=RicoTape.Big;
    public readonly RicoTape Tape=new RicoTape();
    public void Plan(bool fast,int suspense)=>Tape.Plan(fast,suspense);
    public float ImpactAt(int col)=>Tape.ImpactAt(col);
    public float LandAt(int col)=>Tape.LandAt(col);
    // The resting symbol art and its place in the cell (the specials redraw cells).
    public Sprite Sharp(int i)=>sharp[i];
    public Rect Spot(int i)=>symbolSpots[i];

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
        var jolt=game.ShakeOffset(now);
        rt.anchoredPosition=new Vector2(CamX+jolt.x,-cy-jolt.y);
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
        // A flying prize stays lit until the plane is gone (winCalm comes with dismissWin).
        bool lit=!rolling&&(age<1.87f||game.Flying||game.Flown&&now-game.LandedAt<1.8f)&&lines!=0;
        // parkReelWin / fcBeat: .58 s ease-in-out between the 0% and 50% keyframes.
        float beatT=(age%.58f)/.58f,beatTri=beatT<.5f?beatT*2:2-beatT*2,beat=beatTri*beatTri*(3-2*beatTri);
        for(int col=0;col<3;col++){
            float x=CellX[col]+CellW/2;
            Tape.Motion(col,Mathf.Max(0,elapsed*1000-Tape.Delay(col)),out float travel,out float speed,out _,out _);
            int count=Tape.Count(col);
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
                // A Good Luck blank (-1) shows the paper only.
                bool drawn=visible&&index>=0&&!(row>=0&&!rolling&&(game.hidden&(1<<(row*3+col)))!=0);
                bool hit=visible&&lit&&row>=0&&(lines&(1<<(row*3+col)))!=0;
                RicoUI.Show(ha,hit);RicoUI.Show(hb,hit);RicoUI.Show(a,drawn);RicoUI.Show(b,drawn&&blur>0);
                if(!visible||index<0)continue;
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
        PaintLuck(now);
        // Paylines (data-payline 0..7) fade in over .4 s above the symbols.
        float la=1-Mathf.Pow(1-Mathf.Clamp01(age/.4f),2);
        var path=RicoRules.Paths;
        for(int i=0;i<8;i++){
            int k=board[path[i,0]];
            bool on=lit&&k==board[path[i,1]]&&k==board[path[i,2]]&&(lines&(1<<path[i,0]))!=0;
            RicoUI.Show(paylines[i],on);
            if(on)paylines[i].color=new Color(1,1,1,la);
        }
        float barW=Mathf.Max(barTopSpot.width,viewW+8);
        RicoUI.Place(barTop,195,barTopSpot.y+barTopSpot.height/2,barW,barTopSpot.height);
        RicoUI.Place(barBot,195,barBotSpot.y+barBotSpot.height/2,barW,barBotSpot.height);
        PaintAntic(now);
    }
    // ---- Good Luck cells ----
    // Web cells in stage px (Fortune Circus .park-reel-cell): column widths and row heights.
    static readonly float[] WebCellW={126.5f,122.5f,130},WebCellH={127.5f,126,120};
    // Row borders between the cell centres, and the column dividers.
    static float Border(int row)=>CellY0+CellH/2+RowPitch*(row+.5f);
    static readonly float[] Dividers={-10,128.65f,261.35f,400};
    void PaintLuck(float now){
        var luck=game.Luck;bool on=luck.Showing;
        int locked=on?luck.Locked:0,blank=on?luck.Empty:0;
        for(int i=0;i<9;i++){
            int col=i%3,row=i/3;bool l=(locked&1<<i)!=0,e=(blank&1<<i)!=0;
            RicoUI.Show(lockPatch[i],l);RicoUI.Show(lockSym[i],l);RicoUI.Show(lockA[i],l);RicoUI.Show(lockB[i],l);RicoUI.Show(emptyGlow[i],e);
            float x=CellX[col]+CellW/2,y=CellY0+CellH/2+RowPitch*row,age=now-luck.Since(i);
            if(e){
                // radial-gradient(circle, rgba(255,220,140,.38), transparent 66%) over the cell, fcShimmer 1.8 s.
                float u=age%1.8f/1.8f,tri=u<.5f?u*2:2-u*2,d=2*.66f*Mathf.Sqrt(WebCellW[col]*WebCellW[col]+WebCellH[row]*WebCellH[row])/2*Sk;
                RicoUI.Place(emptyGlow[i],x,y,d,d);emptyGlow[i].color=new Color(1,1,1,.35f+.65f*EaseInOut(tri));
            }
            if(!l)continue;
            // The held cell paints the paper over the moving tape (data-held); the tape stays hidden 4 px
            // into the open neighbours too (reel-tape.js movingWindows).
            float top=row==0?ReelTop:Border(row-1)-4,bottom=row==2?ReelBottom:Border(row)+4;
            RicoUI.Place(lockPatch[i],(Dividers[col]+Dividers[col+1])/2,(top+bottom)/2,Dividers[col+1]-Dividers[col],bottom-top);
            int sym=luck.Shown(i);var sp=symbolSpots[sym];
            lockSym[i].sprite=sharp[sym];
            RicoUI.Place(lockSym[i],x+sp.x+sp.width/2-CellW/2,y+sp.y+sp.height/2-CellH/2,sp.width,sp.height);
            // parkReelLock 1 s ease-in-out: five baked frames between its 0% and 50% shadows, opacity .75 -> 1.
            float v=age%1f,tri2=v<.5f?v*2:2-v*2,beat=EaseInOut(tri2);
            int f0=Mathf.Min(3,Mathf.FloorToInt(beat*4));float ff=beat*4-f0,fo=.75f+.25f*beat;
            float hy=y-(row==2?.25f:2);
            lockA[i].sprite=lockFrames[f0];lockB[i].sprite=lockFrames[f0+1];
            RicoUI.Place(lockA[i],x,hy,lockSize.x,lockSize.y);lockA[i].color=new Color(1,1,1,fo);
            RicoUI.Place(lockB[i],x,hy,lockSize.x,lockSize.y);lockB[i].color=new Color(1,1,1,fo*ff);
        }
    }
    static void Material(Image img,Material m){if(img.material!=(m??img.defaultMaterial))img.material=m;}
}
