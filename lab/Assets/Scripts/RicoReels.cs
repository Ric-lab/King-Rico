using UnityEngine;
using static RicoLayout;

// The three reels: paper, symbols with motion blur, prize halos and paylines, the lilac velvet
// that lifts on touch, spin and prize, the drum shade, the dividers and the gold bars.
public sealed class RicoReels : RicoPart {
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
        // Reels: paper, symbols, velvet shade with the light sweep, drum shade, rods, gold seals.
        var window=new Vector4(-1000,ReelTop,1000,ReelBottom);
        paint.Draw("solid",195,ReelTop+(ReelBottom-ReelTop)/2,Mathf.Max(394,viewW+4),ReelBottom-ReelTop,Hex("fff9ec"));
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
                int offset=row-whole;
                int index=offset>=0?board[offset*3+col]:offset>=-count&&offset<3-count?next[(offset+count)*3+col]:tape[(-offset+col*3)%tape.Length];
                float y=CellY0+CellH/2+RowPitch*(row+p-whole);
                if(y+CellH/2<ReelTop||y-CellH/2>ReelBottom)continue;
                bool hit=lit&&row>=0&&(lines&(1<<(row*3+col)))!=0;
                if(hit){
                    // .park-win-fx: scale .96 -> 1, opacity .75 -> 1, between the two baked shadow keyframes.
                    var fx=paint.Spot("winfx0");float fs=.96f+.04f*beat,fo=.75f+.25f*beat;
                    float hy=CellY0+CellH/2+RowPitch*row-(row==2?.25f:2);
                    // Five baked frames of the shadow keyframes; the next frame fades in over the current one.
                    int f0=Mathf.Min(3,Mathf.FloorToInt(beat*4));float ff=beat*4-f0;
                    paint.Draw("winfx"+f0,x,hy,fx.width*fs,fx.height*fs,new Color(1,1,1,fo));
                    paint.Draw("winfx"+(f0+1),x,hy,fx.width*fs,fx.height*fs,new Color(1,1,1,fo*ff));
                }
                var sp=paint.Spot("sym"+index);
                float zoom=hit?1+.09f*beat:1;
                float cx=(sp.x+sp.width/2-CellW/2)*zoom,cy=(sp.y+sp.height/2-CellH/2)*zoom;
                float sw=sp.width*zoom,sh=sp.height*zoom;
                if(blur>0){
                    // Baked copies at blur 4 (n) and 8 (m): the lower level opaque, the next one faded in.
                    string lo=blur<4?"s":"n",hi=blur<4?"n":"m";
                    float wt=blur<4?blur/4:Mathf.Min(1,(blur-4)/4);
                    float pw=lo=="s"?0:BlurPadX*2,ph=lo=="s"?0:BlurPadY*2;
                    paint.Draw(lo+index,x+cx,y+cy,sw+pw,sh+ph,Color.white,window);
                    paint.Draw(hi+index,x+cx,y+cy,sw+BlurPadX*2,sh+BlurPadY*2,new Color(1,1,1,wt),window);
                    continue;
                }
                // .park-reel-cell[data-dimmed] > [data-sym]: brightness(.64) saturate(.78) while the prize shows.
                paint.Draw("s"+index,x+cx,y+cy,sw,sh,Color.white,window,0,false,false,null,lit&&!hit?new Vector2(.64f,.78f):(Vector2?)null);
            }
        }
        // Paylines (data-payline 0..7) fade in over .4 s above the symbols.
        if(lit){
            var path=RicoRules.Paths;
            float la=1-Mathf.Pow(1-Mathf.Clamp01(age/.4f),2);
            for(int i=0;i<8;i++){
                int k=board[path[i,0]];
                if(k!=board[path[i,1]]||k!=board[path[i,2]]||(lines&(1<<path[i,0]))==0)continue;
                string key=i<3?"line_h":i<5?"line_d":"line_v";var ls=paint.Spot(key);
                float lx=i<3||i==3||i==4?194.9f:LineX[i-5],ly=i<3?LineY[i]:i<5?373.98f:374.23f;
                paint.Draw(key,lx,ly,ls.width,ls.height,new Color(1,1,1,la),null,i<3?0:i==3?44.05f:i==4?-44.05f:90);
            }
        }
        // Light mask: idle reels sit under lilac velvet; touch, spin and prizes sweep it off upward in 0.2 s.
        bool on=rolling||prize||game.HudHeld==1;
        if(!on)lightOn=-10;else if(lightOn<0)lightOn=now;
        float light=on?1-Mathf.Pow(1-Mathf.Clamp01((now-lightOn)/.2f),3):0;
        if(light<1)for(int col=0;col<3;col++){
            float left=-4.05f+col*ColPitch;
            paint.Draw("velvet",left+132.69f/2,ReelTop-2*383.84f*light+383.84f*1.5f,132.69f,383.84f*3,null,window);
        }
        paint.Put("reel_shade");
        foreach(float dx in new[]{128.65f,261.35f})paint.Draw("divider",dx,ReelTop+383.84f/2,5.1f,383.84f);
        var bt=paint.Spot("bar_top");var bb=paint.Spot("bar_bot");
        float barW=Mathf.Max(bt.width,viewW+8);
        paint.Draw("bar_top",195,bt.y+bt.height/2,barW,bt.height);
        paint.Draw("bar_bot",195,bb.y+bb.height/2,barW,bb.height);
    }
}
