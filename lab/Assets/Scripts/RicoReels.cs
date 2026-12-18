using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The three reels: paper, symbols with motion blur, prize halos and paylines, the lilac velvet
// that lifts on touch, spin and prize, the drum shade, the dividers and the gold bars.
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
    float lightOn=-10;

    // A spin lifts the velvet from now on.
    public void Lift(float now){lightOn=now;}

    // Fortune Circus reelStop (quick stop): 155 ms ramp to v0 px/ms, constant run, linear brake that
    // passes the target by 10 px, then a 135 ms smoothstep back. Tapes start 85 ms apart per column.
    void Reel(int col,float ms,out float p,out float v,out int count){
        bool fast=game.fast;
        float v0=fast?3.35f*1.35f:3.35f,A=fast?115:155,delay=col*85;
        float T=(fast?1190:1810)+col*305-delay,end=T-135;
        float pe=Mathf.Floor((PAt(end-85,v0,A)-10)/128)*128,D=2*(PAt(end,v0,A)-pe-10)/v0,s=end-D;
        count=Mathf.RoundToInt(pe/128);
        float t=Mathf.Max(0,ms-delay);
        if(t<s){p=PAt(t,v0,A);v=t<A?v0*t/A:v0;}
        else if(t<end){float u=(t-s)/D;p=PAt(s,v0,A)+v0*D*u*(1-u/2);v=v0*(1-u);}
        else{float u=Mathf.Min(1,(t-end)/135);p=pe+10*(1-u*u*(3-2*u));v=0;}
    }
    static float PAt(float t,float v0,float A)=>t<A?v0*t*t/(2*A):-v0*A/2+v0*t;

    public void Paint(float now,float elapsed,float age,bool prize,float viewW){
        bool rolling=game.Rolling;int lines=game.lines;
        int[] board=game.board,next=game.next,tape=RicoRules.Tape;
        RicoUI.Place(paper,195,ReelTop+(ReelBottom-ReelTop)/2,Mathf.Max(394,viewW+4),ReelBottom-ReelTop);
        bool lit=!rolling&&age<1.87f&&lines!=0;
        // parkReelWin / fcBeat: .58 s ease-in-out between the 0% and 50% keyframes.
        float beatT=(age%.58f)/.58f,beatTri=beatT<.5f?beatT*2:2-beatT*2,beat=beatTri*beatTri*(3-2*beatTri);
        for(int col=0;col<3;col++){
            float x=CellX[col]+CellW/2;
            Reel(col,elapsed*1000,out float travel,out float speed,out int count);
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
        bool lifted=rolling||prize||game.HudHeld==1;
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
    }
    static void Material(Image img,Material m){if(img.material!=(m??img.defaultMaterial))img.material=m;}
}
