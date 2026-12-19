using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// The golden pulse of a spin (Fortune Circus spinFx): a gold wave grows out of the SPIN face, two
// comets run from the button along its rim, up the reel frame sides and across the top, eight
// star sparks burst upward from the button, and a gold halo lights the reel frame. A spin started
// by auto (or the hold that starts it) plays the late version: no wave, no sparks, quicker comets
// from the bottom of the frame. The halo sits in the reels group, so it follows the reel camera.
// Sizes of the web effect layer are stage units (x Sk in design pixels).
public sealed class RicoPulse : RicoPart {
    [SerializeField] Image wave,halo,cometA,cometB;
    [SerializeField] Image[] sparks=new Image[8];

    // spinFx(false) leads the spin by D = 280 ms (the queued press).
    const float D=.28f;
    // The reel frame and the SPIN face, measured on the web preview (design px).
    const float FrameX=.24f,FrameY=183.31f,FrameW=389.49f,FrameH=383.84f;
    const float FaceX=195f,FaceY=647.44f,FaceW=238.22f;
    // The halo bitmap reaches PAD = 34 units past the frame (RicoBuilder.FrameGlow draws it 9-sliced).
    public const float HaloPad=34*Sk;
    static readonly Color[] SparkTones={Hex("fff6c8"),Hex("ffd257"),Hex("ffb347"),Color.white};

    float at=-10;bool late;
    readonly Vector2[] sparkFrom=new Vector2[8];
    readonly float[] sparkReach=new float[8];
    // Looks only: the sparks never touch the round's random draw.
    readonly System.Random looks=new System.Random(20261219);

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        for(int k=0;k<sparks.Length;k++)sparks[k].color=SparkTones[k%4];
        Hide();
    }
    void Hide(){
        RicoUI.Show(wave,false);RicoUI.Show(halo,false);RicoUI.Show(cometA,false);RicoUI.Show(cometB,false);
        foreach(var s in sparks)RicoUI.Show(s,false);
    }

    // A pressed spin (late = false) or an auto one (late = true), from now.
    public void Fire(float now,bool auto){
        at=now;late=auto;
        for(int k=0;k<sparks.Length;k++){
            sparkReach[k]=(40+(float)looks.NextDouble()*50)*Sk;
            sparkFrom[k]=new Vector2(FaceX+((float)looks.NextDouble()-.5f)*FaceW*.8f,FaceY);
        }
    }
    public bool Active(float now)=>now-at<1.4f;

    public void Paint(float now){
        float t=now-at;
        if(t<0||t>1.4f){if(at>-10)Hide();at=-10;return;}
        float d=late?0:D;
        // Frame halo: opacity 0, 1 at 10%, .95 at 58%, 0 over 950 ms (ease-out), from D + 34 ms.
        float h=(t-d-.034f)/.95f;
        RicoUI.Show(halo,h>=0&&h<1);
        if(h>=0&&h<1){
            float op=Key(Bezier(0,0,.58f,1,h),new[]{0,.1f,.58f,1},new[]{0f,1,.95f,0});
            halo.color=new Color(1,1,1,op);
            RicoUI.Place(halo,FrameX+FrameW/2,FrameY+FrameH/2,FrameW-2*Sk+2*HaloPad,FrameH+2*HaloPad);
        }
        // The wave: 60 units, scale .4 -> 2.4 (op 1 at 18%) -> 9.8 (78%) -> 11.8 (op 0), D + 220 ms.
        float w=t/(D+.22f);
        RicoUI.Show(wave,!late&&w<1);
        if(!late&&w<1){
            float e=Bezier(.25f,.5f,.35f,1,w);
            float s=Key(e,new[]{0,.18f,.78f,1},new[]{.4f,2.4f,9.8f,11.8f}),op=Key(e,new[]{0,.18f,.78f,1},new[]{0f,1,1,0});
            wave.color=new Color(1,1,1,op);
            RicoUI.Place(wave,FaceX,FaceY,60*Sk*s,60*Sk*s);
        }
        Comet(cometA,t,1);Comet(cometB,t,-1);
        // Sparks: from the button face, upward half circle, 650 ms ease-out.
        for(int k=0;k<sparks.Length;k++){
            float l=t/.65f;var img=sparks[k];
            RicoUI.Show(img,!late&&l<1);
            if(late||l>=1)continue;
            float e=Bezier(0,0,.58f,1,l),a=Mathf.PI+k/7f*Mathf.PI,r=sparkReach[k];
            float reach=Key(e,new[]{0,.3f,1},new[]{0,.5f,1}),drop=Key(e,new[]{0,.3f,1},new[]{0,0,8*Sk});
            float sc=Key(e,new[]{0,.3f,1},new[]{.3f,1.1f,0}),rot=Key(e,new[]{0,.3f,1},new[]{0f,0,160}),op=Key(e,new[]{0,.3f,1},new[]{0f,1,0});
            float size=(11+k%3*4)*Sk*sc;
            var c=img.color;c.a=op;img.color=c;
            RicoUI.Place(img,sparkFrom[k].x+Mathf.Cos(a)*r*reach,sparkFrom[k].y+Mathf.Sin(a)*r*reach+drop,size,size,rot);
        }
    }

    // A comet (58 units): from the middle of the button along its rim to its corner, up to the frame
    // corner, up the side and across the top to the center (side -1 mirrors it).
    void Comet(Image img,float t,int side){
        float R=FrameX+FrameW,B=FrameY+FrameH,T=FrameY,CX=FrameX+FrameW/2;
        float s1=R-CX,s2=B-T,tot=s1*2+s2,o1=s1/tot,o2=(s1+s2)/tot;
        float[] at;Vector2[] p;float[] op;float u;
        if(late){
            u=(t-.05f)/.52f;
            if(u<0||u>=1){RicoUI.Show(img,false);return;}
            u=Bezier(.45f,.05f,.55f,.95f,u);
            at=new[]{0,.04f,o1,o2,.97f,1};
            p=new[]{new Vector2(CX,B),new Vector2(CX+30*Sk,B),new Vector2(R,B),new Vector2(R,T),new Vector2(CX+8*Sk,T),new Vector2(CX,T)};
            op=new[]{0f,1,1,1,1,0};
        }else{
            float lead=D+.05f,tt=lead+.52f,fl=lead/tt;
            u=t/tt;
            if(u>=1){RicoUI.Show(img,false);return;}
            float br=FaceX-FaceW/2+FaceW*.96f;
            at=new[]{0,.03f/tt,lead*.7f/tt,fl,fl+(1-fl)*o1*.15f,fl+(1-fl)*o2,.97f,1};
            p=new[]{new Vector2(CX,FaceY),new Vector2(CX+20*Sk,FaceY),new Vector2(br,FaceY),new Vector2(R-6*Sk,B+6*Sk),
                new Vector2(R,B),new Vector2(R,T),new Vector2(CX+8*Sk,T),new Vector2(CX,T)};
            op=new[]{0f,1,1,1,1,1,1,0};
        }
        int i=0;while(i<at.Length-2&&u>at[i+1])i++;
        float k=Mathf.Clamp01((u-at[i])/(at[i+1]-at[i]));
        var q=Vector2.Lerp(p[i],p[i+1],k);
        RicoUI.Show(img,true);
        img.color=new Color(1,1,1,Mathf.Lerp(op[i],op[i+1],k));
        RicoUI.Place(img,CX+(q.x-CX)*side,q.y,58*Sk,58*Sk);
    }

    // Linear keyframes (the web animations ease the whole timeline, not each segment).
    static float Key(float u,float[] at,float[] v){
        if(u<=at[0])return v[0];
        for(int i=1;i<at.Length;i++)if(u<=at[i])return Mathf.Lerp(v[i-1],v[i],(u-at[i-1])/(at[i]-at[i-1]));
        return v[v.Length-1];
    }
}
