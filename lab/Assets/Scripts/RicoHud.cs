using UnityEngine;
using static RicoLayout;

// King Rico and the HUD row above the reels; SPIN, the bet keys and the counters below them.
// Keys press in and out like the CSS transitions of the web preview.
public sealed class RicoHud : RicoPart {
    // Keys: 1 spin, 2 minus, 3 plus.
    int held,releasedKey;float pressAt=-10,releaseAt=-10,releaseFrom;
    float activeAt=-10,idleAt=-10,idleFrom;

    public int Held=>held;
    public void Press(int key,float now){held=key;pressAt=now;}
    // Releases the held key once the pointer is up.
    public void ReleaseIfUp(float now){
        if(held!=0&&!Input.GetMouseButton(0)){releaseFrom=Pushed(held,now,held==1?.065f:.045f,1);releasedKey=held;releaseAt=now;held=0;}
    }
    // How far key k is pushed: in over `fall` seconds while held, out over `rise` seconds (ease-out).
    float Pushed(int k,float now,float fall,float rise){
        if(held==k)return Mathf.Clamp01((now-pressAt)/fall);
        if(releasedKey!=k)return 0;
        float t=Mathf.Clamp01((now-releaseAt)/rise);
        return releaseFrom*Mathf.Pow(1-t,3);
    }
    // Circle reveal of the lit SPIN layers, 0..1 of its 190 px radius (cubic-bezier(.25,.4,.3,1) in, 40 ms out).
    float Reveal(float now){
        if(activeAt>=0){float t=Mathf.Clamp01((now-activeAt)/.42f);return 1-Mathf.Pow(1-t,2.2f);}
        if(idleAt<0)return 0;
        return idleFrom*(1-Mathf.Clamp01((now-idleAt)/.04f));
    }

    public void PaintTop(float now,float age,bool showWin){
        // King Rico: breathing 3.4 s loop from the top edge, mood poses, jump on wins.
        float cycle=now%10.2f;
        string pose=game.Rolling?"look":age<1.3f?(game.win>0?"happy":"sad"):cycle<.14f?"wink":cycle%3.4f<.13f?"blink":"master";
        float breathe=.5f-.5f*Mathf.Cos(now*2*Mathf.PI/3.4f);
        float jump=showWin&&age<.55f?Mathf.Sin(age/.55f*Mathf.PI)*14:0;
        float kw=203.48f*(1+.0087f*breathe),kh=204.34f*(1+.013f*breathe);
        paint.Draw(pose,193.71f,44.76f-2.15f*breathe-jump+kh/2,kw,kh);

        // HUD row: wallet grows with its value (min 130 CSS px), gear, Park and reward buttons.
        string wallet=Money(game.coins,false);
        const float hud=1.25f*.8609f;
        float textW=paint.TextWidth(wallet,19*hud);
        float plateW=Mathf.Max(130*hud,(2+33+8+2)*hud+textW);
        var wp=paint.Spot("wallet");float pad=(wp.width-130*hud)/2;
        paint.Draw("wallet",6.89f-pad+(plateW+2*pad)/2,wp.y+wp.height/2,plateW+2*pad,wp.height);
        paint.Draw("coin",6.89f+3*hud+14.25f*hud,25.78f+2*hud+14.25f*hud,28.5f*hud,28.5f*hud);
        paint.Text(wallet,6.89f+(2+33)*hud+(plateW-(2+33+8+2)*hud)/2,25.78f+16.25f*hud,19*hud,Hex("662c2c"));
        paint.Put("menu");paint.Put("park");paint.Put("ad");
        if(game.turbo){paint.Plate(PillLook,367,68,24,15);paint.Styled("x2",367,68,12,Hex("fff9e4"),Color.clear,0,Hex("340a63"),1.2f);}
    }

    public void PaintKeys(float now){
        bool rolling=game.Rolling;int stake=game.stake;
        // Spin key: gold base, purple side clipped as the cap sinks 33 px, cap with its value, Good Luck bar.
        float spin=Pushed(1,now,.065f,.16f);
        float face=33*SpinK*spin,edgeTop=SpinY-6*SpinK;
        // Active (held or running): lit value, cap light and side veil open as a circle up to 190 px in 420 ms.
        bool active=rolling||held==1;
        if(active&&activeAt<0){activeAt=now;}
        if(!active&&activeAt>=0){idleFrom=Reveal(now);idleAt=now;activeAt=-10;}
        float reveal=Reveal(now)*190*SpinK;
        float cx0=SpinX+138.5f*SpinK;
        paint.Put("spin_base");
        paint.Put("spin_edge",0,0,1,new Vector4(-1000,edgeTop+125*SpinK*spin,1000,2000));
        if(reveal>0)paint.Put("side_wash",0,0,1,new Vector4(-1000,edgeTop+125*SpinK*spin,1000,2000),new Vector3(cx0,edgeTop+71.5f*SpinK,reveal));
        paint.Put("spin_face",0,face);
        if(reveal>0)paint.Put("spin_wash",0,face,1,null,new Vector3(cx0,edgeTop+face+53.5f*SpinK,reveal));
        paint.Put("label"+stake,0,face,rolling?.6f:1);
        if(reveal>0)paint.Put("lit"+stake,0,face,rolling?.6f:1,null,new Vector3(cx0,edgeTop+face+49.5f*SpinK,reveal));
        // Rim flash when a spin starts: full for 48 ms, gone at 100 ms.
        float flash=(now-game.started)/.1f;
        if(flash>=0&&flash<1)paint.Put("spin_rim",0,face,flash<.48f?1:1-(flash-.48f)/.52f);
        paint.Put("luck_track");
        float fill=Mathf.Clamp01(game.meter/20f);
        if(fill>0)paint.Put("luck_fill",0,0,1,new Vector4(-1000,-1000,SpinX+(28+221*fill+4)*SpinK,2000));
        paint.Put("luck_bolt");
        // Bet keys: base, side, cap; the cap sinks 12 px and the side keeps only its last 13 px.
        for(int s=0;s<2;s++){
            string side=s==0?"left":"right";
            float push=Pushed(s==0?2:3,now,.045f,.13f);
            paint.Put("bet_"+side+"_base");
            paint.Put("bet_"+side+"_edge",0,0,1,new Vector4(-1000,631.1f+88*BetK*push,1000,2000));
            paint.Put("bet_"+side+"_face",0,12*BetK*push,game.free?.45f:1);
        }
        // Shield and wheel medallions with their counts.
        var cnt=paint.Spot("counter");
        for(int d=0;d<2;d++){
            float left=d==0?16.55f:315f,cx=left+58.48f/2;
            paint.Draw("counter",left+cnt.x+cnt.width/2,737.74f+cnt.y+cnt.height/2,cnt.width,cnt.height);
            paint.Draw(d==0?"t5":"wheel",cx,743.8f+10.32f,20.64f,20.64f);
            string n=(d==0?game.shields:game.wheels)+"/5";
            paint.Text(n,cx,764.4f+6.9f+.86f,16*.86f,Color.white);
            paint.Text(n,cx,764.4f+6.9f,16*.86f,Hex("521c28"));
        }
    }
}
