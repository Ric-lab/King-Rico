using TMPro;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.UI;
using static RicoLayout;

// The big win flight (ui/park/bigwin-flight.js and .css, king-boarding.js): a prize of twenty bets or more
// leaves the slot in King Rico's plane instead of the prize modal. The plane comes in from the bottom left
// while the King (a copy of the drawing he shows) dances on his spot, he jumps into the cockpit, and the
// plane climbs through the sky, the clouds and into space while the prize counts up under the tier
// (GRANDE / MEGA / SUPER PRÊMIO, cloud/prize-tier.cjs). At the top the amount slams and pulses, and the
// plane leaves to the upper right as the scene fades. Over the whole view, it takes every touch.
// Timeline (ms): approach 0-1500, boarding 1500-2600, climb 2600 + 4400..6200 (higher prizes climb
// longer), result 2100, return 800.
public sealed class RicoFlight : RicoPart {
    [SerializeField] GameObject scene;
    [SerializeField] CanvasGroup fade,sky,high,space,clouds,near,score;
    [SerializeField] RawImage skyBack,highBack,spaceBack;
    [SerializeField] Image highTint;
    [SerializeField] RawImage[] lawn;
    [SerializeField] RectTransform[] stars;
    [SerializeField] RawImage[] cloudBank,nearBank;
    [SerializeField] RectTransform plane,rotor,ghost,pilotBox,jumper;
    [SerializeField] Material rotorBlur,ghostBlur;
    [SerializeField] Image pilot,pilotOld,jump,jumpOld;
    [SerializeField] TMP_Text tierFace,tierShadow,tierDrop;
    [SerializeField] RawImage tierGlow,tierHalo;
    [SerializeField] RectTransform amount;
    [SerializeField] RawImage amountGlow;
    [SerializeField] TMP_Text amountFace,amountShadow,amountDrop;
    [SerializeField] Material blur;
    [SerializeField] Sprite master,cheerRise,cheer,cheerFall,land,happy,pilotSide;

    const float Approach=1500,Board=2600,Result=2100,Return=800;
    float at=-10,last=-1;
    long prize,stake;
    int tierIndex,rank;
    float climb,size,W,H,catchX,catchY,endX,endY,fontSize;
    float jumpX,jumpY,jumpW,jumpH;
    bool jumped,tookOff,slammed;
    float pulseAt=-10,resultAt;
    string finalText;
    Rect source;

    // A dancer of drawings (createBoardingActor): a new drawing shows at once under the old one, which
    // fades out in 110 ms (ease-out); the scale follows its target exponentially (22 / s).
    sealed class Actor {
        readonly Image cur,old;readonly RectTransform body;
        Sprite current;float fadeAt=-10,sx=1,sy=1;
        public Actor(Image cur,Image old){this.cur=cur;this.old=old;body=(RectTransform)cur.transform.parent;}
        public void Reset(Sprite f){current=f;cur.sprite=f;fadeAt=-10;sx=sy=1;}
        public void Pose(Sprite f,float x,float y,float dt,float now){
            if(f!=current){old.sprite=current;fadeAt=now;current=f;cur.sprite=f;}
            float k=1-Mathf.Exp(-Mathf.Min(.05f,dt)*22);sx+=(x-sx)*k;sy+=(y-sy)*k;
            body.localScale=new Vector3(sx,sy,1);
            float u=(now-fadeAt)/.11f;
            RicoUI.Show(old,u<1);
            if(u<1)old.color=new Color(1,1,1,1-Bezier(0,0,.58f,1,u));
        }
    }
    Actor dancer,pilotActor;

    // cloud/prize-tier.cjs labels, by tier.
    static readonly string[] Labels={"GRANDE PRÊMIO","MEGA PRÊMIO","SUPER PRÊMIO"};
    Halo amountHalo,labelGlow,labelHalo;
    float blurFor;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        dancer=new Actor(jump,jumpOld);pilotActor=new Actor(pilot,pilotOld);
        // The rotors' blur follows the plane's size (CSS px of its box): each set gets its own material.
        rotorBlur=Own(rotor,rotorBlur);ghostBlur=Own(ghost,ghostBlur);
        amountHalo=new Halo(amountGlow,256,128,"Flight Glow");
        labelGlow=new Halo(tierGlow,256,64,"Tier Glow");labelHalo=new Halo(tierHalo,256,64,"Tier Halo");
        RicoUI.Show(scene,false);
    }
    static Material Own(RectTransform parts,Material shared){
        var m=new Material(shared);
        foreach(var raw in parts.GetComponentsInChildren<RawImage>(true))raw.material=m;
        return m;
    }

    public bool Active=>at>=0;
    public float Started=>at;

    // prize-tier.cjs: the share of the bet picks the title (20, 35 and 50 bets); below 20 there is no flight.
    public static int Tier(long amount,long bet){double r=bet>0?(double)amount/bet:0;return r>=50?2:r>=35?1:r>=20?0:-1;}
    // flightAltitude(amount / bet, 1): log2 of the multiple over 5, reaching 1 at 100 bets.
    static float Altitude(float multiple,float p)=>Mathf.Clamp01(Mathf.Log(Mathf.Max(5,multiple)/5,2)/Mathf.Log(20,2))*Mathf.Clamp01(p);
    // The climb's length for a prize (ms), and when the scene closes after the start.
    public static float ClimbFor(long amount,long bet)=>4400+Altitude((float)amount/Mathf.Max(1,bet),1)*1800;
    public static float LengthFor(long amount,long bet)=>Board+ClimbFor(amount,bet)+Result+Return;

    // showPrize for a tiered prize: the scene opens over the view; the King leaves his spot for the dancer.
    public void Begin(float now,long amount,long bet,Sprite departure){
        at=now;last=-1;prize=amount;stake=Mathf.Max(1,(int)bet);
        tierIndex=Mathf.Max(0,Tier(amount,bet));
        climb=ClimbFor(amount,bet);resultAt=Board+climb;
        jumped=tookOff=slammed=false;rank=-1;pulseAt=-10;
        // The mascot's drawing box (RicoKing at rest): 203.48 x 204.34 from (91.97, 44.76).
        source=new Rect(91.97f,44.76f,203.48f,204.34f);
        dancer.Reset(departure);pilotActor.Reset(master);
        RicoUI.Show(pilot.gameObject,false);RicoUI.Show(jumper.gameObject,true);
        finalText="+"+Money((int)amount,true);
        amountFace.text=amountShadow.text=amountDrop.text="";
        RicoUI.Show(scene,true);
        game.King.Hidden=true;
    }
    public void End(){at=-10;RicoUI.Show(scene,false);game.King.Hidden=false;}
    public bool Done(float now)=>at>=0&&(now-at)*1000>=Board+climb+Result+Return;

    // flightCurve: one quadratic from the lawn (4%, 84%) through the catch point (at 60% of the curve) to
    // the top (76%, max(210, 25%)); the climb runs its last 40%, easing out.
    Vector3 Curve(float progress){
        float p=Mathf.Clamp01(progress),ox=W*.04f,oy=H*.84f,ex=W*.76f,ey=Mathf.Max(210,H*.25f),join=.6f;
        float cx=(catchX-(1-join)*(1-join)*ox-join*join*ex)/(2*(1-join)*join),cy=(catchY-(1-join)*(1-join)*oy-join*join*ey)/(2*(1-join)*join);
        float t=join+(1-join)*(1-(1-p)*(1-p)),u=1-t;
        float x=u*u*ox+2*u*t*cx+t*t*ex,y=u*u*oy+2*u*t*cy+t*t*ey;
        float angle=Mathf.Atan2(u*(cy-oy)+t*(ey-cy),u*(cx-ox)+t*(ex-cx))*Mathf.Rad2Deg;
        return new Vector3(x,y,angle);
    }
    // celebrationPose (1250 ms): land, the rise, cheer and fall of a hop, land again, then the smile.
    void Celebrate(float ms,out Sprite f,out float lift,out float sx,out float sy){
        float p=ms%1250/1250;lift=0;sx=sy=1;
        if(p<.15f){f=land;sx=1.015f;sy=.98f;}
        else if(p<.64f){float a=(p-.15f)/.49f;f=a<.22f?cheerRise:a<.7f?cheer:cheerFall;lift=.14f*Mathf.Sin(a*Mathf.PI);}
        else if(p<.78f){float q=Mathf.Sin((p-.64f)/.14f*Mathf.PI);f=land;sx=1+.02f*q;sy=1-.03f*q;}
        else{f=happy;lift=.025f*Mathf.Sin((p-.78f)/.22f*Mathf.PI);}
    }
    // boardingPose: rise, cheer, fall, then the seated pilot with a small squash.
    void Boarding(float p,out Sprite f,out float sx,out float sy){
        sx=sy=1;
        if(p<.2f){f=cheerRise;sx=.96f+.04f*p/.2f;sy=1.04f-.04f*p/.2f;}
        else if(p<.56f)f=cheer;
        else if(p<.84f)f=cheerFall;
        else{float q=Mathf.Sin((p-.84f)/.16f*Mathf.PI);f=pilotSide;sx=1+.02f*q;sy=1-.03f*q;}
    }

    public void Paint(float now,float viewW,float viewH){
        if(at<0)return;
        float t=(now-at)*1000,dt=last<0?.016f:Mathf.Min(.1f,Mathf.Max(0,now-last));last=now;
        W=viewW;H=viewH;float left=195-W/2,top=422-H/2;
        size=Mathf.Min(260,W*.62f,H*.33f);
        var src=new Rect(source.x-left,source.y-top,source.width,source.height);
        catchX=src.center.x;catchY=Mathf.Min(H*.53f,src.yMax+65);endX=W*.76f;endY=Mathf.Max(210,H*.25f);
        float returnAt=resultAt+Result;
        float x,y,angle=-12,scale=1;
        if(t<Approach){
            float p=Smooth(t/Approach);x=Mathf.Lerp(-size*.6f,catchX,p);y=Mathf.Lerp(H*.89f,catchY,p);
            Celebrate(t,out var f,out float lift,out float sx,out float sy);
            float s=Mathf.Lerp(1,1.12f,Smooth(t/450));
            jumpW=src.width*s;jumpH=src.height*s;jumpX=src.x-(jumpW-src.width)/2;jumpY=src.yMax-jumpH-lift*jumpH;
            dancer.Pose(f,sx,sy,dt,now);
            RicoUI.Place(jumper,left+jumpX+jumpW/2,top+jumpY+jumpH/2,jumpW,jumpH);
        }else if(t<Board){
            x=catchX;y=catchY;angle=-8;
            float p=Mathf.Clamp01((t-Approach)/(Board-Approach)),pw=size*.43f,a=-8*Mathf.Deg2Rad;
            float dx=catchX+Mathf.Cos(a)*size*.01f-Mathf.Sin(a)*size*-.075f-pw/2,dy=catchY+Mathf.Sin(a)*size*.01f+Mathf.Cos(a)*size*-.075f-pw/2;
            if(!jumped){jumped=true;game.Sound.Jump();game.Sound.Buzz(40,30,60);}
            Boarding(p,out var f,out float sx,out float sy);dancer.Pose(f,sx,sy,dt,now);
            float w=Mathf.Lerp(jumpW,pw,p),h=Mathf.Lerp(jumpH,pw,p),jx=Mathf.Lerp(jumpX,dx,p),jy=Mathf.Lerp(jumpY,dy,p)-Mathf.Sin(p*Mathf.PI)*72;
            RicoUI.Place(jumper,left+jx+w/2,top+jy+h/2,w,h,-8*p+Mathf.Sin(p*Mathf.PI)*-14);
        }else{
            if(!tookOff){
                tookOff=true;game.Sound.Takeoff();game.Sound.Buzz(120,40,170);game.Sound.Hap(RicoSound.WinMid);
                RicoUI.Show(jumper.gameObject,false);RicoUI.Show(pilot.gameObject,true);
            }
            float c=Mathf.Sin(Mathf.Clamp01((t-Board)/300)*Mathf.PI),breath=Mathf.Sin(t*.0022f);
            pilotActor.Pose(pilotSide,1+.02f*c-.008f*breath,1-.03f*c+.012f*breath,dt,now);
            float p=Mathf.Clamp01((t-Board)/climb),altitude=Altitude((float)prize/stake,p);
            var pose=Curve(p);
            scale=Mathf.Lerp(1,.42f,Smooth(p));x=pose.x;y=pose.y;
            angle=Mathf.Min(-14,Mathf.Lerp(-8,pose.z,Smooth((t-Board)/650)));if(p>=1)angle=-16;
            float live=Mathf.Clamp01((t-Board)/400);
            y+=Mathf.Sin(t*.0055f)*7*live;x+=Mathf.Sin(t*.0031f)*4*live;
            angle+=Mathf.Sin(t*.0047f)*2.6f*live+((float)game.Looks()-.5f)*.8f*live*(1-p);
            Climb(t,p,altitude,left,top);
            if(p>=1&&!slammed){slammed=true;game.Sound.Buzz(80,40,160);}
            // flightValue: the multiple grows as multiple^q, q easing out over the climb.
            float q=1-Mathf.Pow(1-p,1.8f),multiple=Mathf.Max(1,(float)prize/stake);
            long value=p>=1?prize:(long)Mathf.Round(Mathf.Min(prize,stake*Mathf.Pow(multiple,q)));
            int n=Mathf.FloorToInt(p*16);
            if(n!=rank&&n<16){rank=n;pulseAt=now;}
            Score(t,value,left,top,p);
            if(t>returnAt){
                float r=Smooth((t-returnAt)/Return);
                x=Mathf.Lerp(endX,W+size,r);y=Mathf.Lerp(endY,-size*.5f,r);
                angle=Mathf.Atan2(-size*.5f-endY,W+size-endX)*Mathf.Rad2Deg;
                fade.alpha=1-r;
            }else fade.alpha=1;
        }
        if(t<Board){sky.alpha=0;score.alpha=0;fade.alpha=1;}
        // The plane: translate(x - .515 S, y - .42 S) rotate scale around 51.5% 42%.
        plane.sizeDelta=new Vector2(size,size);
        // filter: blur(1.4px) and blur(1px) in the box's CSS px, over the image's width (uv).
        if(size!=blurFor){blurFor=size;rotorBlur.SetFloat("_Sigma",1.4f/size);ghostBlur.SetFloat("_Sigma",1f/size);}
        var o=RicoUI.Origin(plane.parent);
        plane.anchoredPosition=new Vector2(left+x-o.x,-(top+y-o.y));
        plane.localRotation=Quaternion.Euler(0,0,-angle);plane.localScale=new Vector3(scale,scale,1);
        // parkPropellerTurn: scaleY 1, .06, -1, .06, 1 every 110 ms (linear), the ghost a quarter ahead.
        rotor.localScale=new Vector3(1,Turn(t/110),1);ghost.localScale=new Vector3(1,Turn(t/110+.25f),1);
    }
    static float Turn(float u){
        u-=Mathf.Floor(u);
        return u<.25f?Mathf.Lerp(1,.06f,u*4):u<.5f?Mathf.Lerp(.06f,-1,u*4-1):u<.75f?Mathf.Lerp(-1,.06f,u*4-2):Mathf.Lerp(.06f,1,u*4-3);
    }

    // The sky layers (park-flight-*): opacity .85 s ease from the takeoff, the lawn sliding back and
    // sinking, the high sky and space fading in with the altitude, the stars and both cloud banks
    // travelling down at their own speeds and fading in space.
    void Climb(float t,float p,float altitude,float left,float top){
        sky.alpha=Bezier(.25f,.1f,.25f,1,Mathf.Clamp01((t-Board)/850));
        RicoUI.Place(skyBack,195,422,W,H);RicoUI.Place(highBack,195,422,W,H);RicoUI.Place(highTint,195,422,W,H);RicoUI.Place(spaceBack,195,422,W,H);
        float hi=Mathf.Clamp01(altitude*2),sp=Smooth((altitude-.45f)/.4f);
        high.alpha=hi;space.alpha=sp;clouds.alpha=near.alpha=1-sp;
        float cloudY=p*H*3.4f,starY=p*H*.45f,nearY=p*H*5.2f,groundX=-(t-Board)*.32f,groundY=(1-Mathf.Pow(1-p,2.2f))*H*1.2f;
        // .park-flight-ground: -6% to 106% wide, the bottom 64%, the lawn repeating across at its own width.
        float gh=.64f*H,gw=gh*lawn[0].texture.width/lawn[0].texture.height,gx=-.06f*W,gy=H-gh+groundY;
        float off=groundX%gw;if(off>0)off-=gw;
        for(int i=0;i<lawn.Length;i++){
            float lx=gx+off+i*gw;bool on=lx<1.06f*W;
            RicoUI.Show(lawn[i],on);
            if(on)RicoUI.Place(lawn[i],left+lx+gw/2,top+gy+gh/2,gw,gh);
        }
        // .park-flight-stars: inset -60% 0 0, the 1000 x 1700 pattern at 100% width, centered, repeating.
        float th=W*1.7f,mid=-.6f*H+.8f*H+starY;
        for(int i=0;i<stars.Length;i++)RicoUI.Place(stars[i],195,top+mid+(i-1)*th,W,th);
        // The banks: clamp(230px, 75vw, 420px) x 210 boxes showing the middle of the image (100% auto).
        float bw=Mathf.Clamp(.75f*W,230,420),bh=210;
        Bank(cloudBank[0],-.35f*W,.35f*H+cloudY,bw,bh,1,0,1,left,top);
        Bank(cloudBank[1],1.38f*W-bw,.04f*H+cloudY,bw,bh,.68f,8,.85f,left,top);
        Bank(cloudBank[2],.27f*W,.72f*H+cloudY,bw,bh,1.1f,-8,1,left,top);
        Bank(cloudBank[3],.48f*W,-.6f*H+cloudY,bw,bh,.55f,0,.7f,left,top);
        Bank(cloudBank[4],-.32f*W,-1.2f*H+cloudY,bw,bh,.8f,6,1,left,top);
        Bank(nearBank[0],-.52f*W,.59f*H+nearY,bw,bh,1.5f,0,.95f,left,top);
        Bank(nearBank[1],.66f*W,-1f*H+nearY,bw,bh,1.7f,-10,.95f,left,top);
    }
    void Bank(RawImage img,float x,float y,float w,float h,float scale,float turn,float alpha,float left,float top){
        float ih=w*img.texture.height/img.texture.width,v=Mathf.Min(1,h/ih);
        img.uvRect=new Rect(0,(1-v)/2,1,v);
        RicoUI.Place(img,left+x+w/2,top+y+h/2,w*scale,h*scale,turn);
        img.color=new Color(1,1,1,alpha);
    }

    // .park-bigwin-score: 4% to 96% from 55% down, the tier over the amount (24 px apart), fading and
    // rising 22 px over .6 s from the takeoff. The amount's size fits its final text (88% of the width at
    // .55 em a character, 32 to 96 px); each rank tick pulses it (1.14, 260 ms ease-out), the result
    // pulses it once (1.035, .62 s) and glows the tier.
    void Score(float t,long value,float left,float top,float p){
        float u=Bezier(.25f,.1f,.25f,1,Mathf.Clamp01((t-Board)/600));
        score.alpha=u;
        float labelSize=Mathf.Clamp(.08f*W,27,38),line=1.602f*labelSize;
        float y0=top+.55f*H+22*(1-u),cx=195;
        // The tier: #fff8cc under a 1.4 px #7d480a stroke (half outside), letter-spacing 1px, text-shadows
        // 0 3px 0 #7a4208, 0 6px 0 rgba(48,20,4,.48) and 0 0 18px rgba(255,220,96,.72); in the result phase
        // the whole span glows (filter: drop-shadow(0 0 9px #ffe38b99)).
        string label=Labels[tierIndex];float ly=y0+line/2;
        Line(tierFace,label,labelSize,1,cx,ly,0,Hex("fff8cc"),Hex("7d480a"),.7f);
        Line(tierShadow,label,labelSize,1,cx,ly,3,Hex("7a4208"),Hex("7a4208"),.7f);
        var deep=new Color(48/255f,20/255f,4/255f,.48f);Line(tierDrop,label,labelSize,1,cx,ly,6,deep,deep,.7f);
        float lc=ly+.0265f*labelSize;
        labelGlow.Draw(label+labelSize,blur,9,(tierFace,0f));
        labelGlow.Place(cx,lc,new Color(1,220/255f,96/255f,.72f));
        bool result=t>=resultAt&&t<=resultAt+Result;
        RicoUI.Show(tierHalo,result);
        if(result){
            labelHalo.Draw(label+labelSize,blur,4.5f,(tierFace,0f),(tierShadow,3f),(tierDrop,6f));
            labelHalo.Place(cx,lc,new Color(1,227/255f,139/255f,.6f));
        }
        fontSize=Mathf.Clamp(Mathf.Min(96,W*.88f/(finalText.Length*.55f)),32,96);
        float cy=y0+line+24+.65f*fontSize;
        RicoUI.Place(amount,cx,cy,100,100);
        float s=1,e=(now()-pulseAt)/.26f;
        if(e>=0&&e<1){float v=Bezier(0,0,.58f,1,e);s=v<.5f?1+.14f*v/.5f:1.14f-.14f*(v-.5f)/.5f;}
        float r=(t-resultAt)/620;
        if(r>=0&&r<1)s=1+.035f*(r<.5f?EaseInOut(r*2):1-EaseInOut(r*2-1));
        amount.localScale=new Vector3(s,s,1);
        string text="+"+Money((int)value,true);
        // text-shadow 0 4px 0 #8a4c0c, 0 8px 0 rgba(42,18,4,.46), 0 0 26px rgba(255,214,72,.82) under a 2 px
        // stroke (#7a4408, half outside) and the #fff7b2 fill, letter-spacing -1px.
        Line(amountFace,text,fontSize,-1,cx,cy,0,Hex("fff7b2"),Hex("7a4408"),1);
        Line(amountShadow,text,fontSize,-1,cx,cy,4,Hex("8a4c0c"),Hex("8a4c0c"),1);
        var drop=new Color(42/255f,18/255f,4/255f,.46f);Line(amountDrop,text,fontSize,-1,cx,cy,8,drop,drop,1);
        // The glow (26 px text-shadow: sigma 13) sits in the amount, which pulses around its center.
        amountHalo.Draw(text+fontSize,blur,13,(amountFace,0f));
        amountHalo.Place(cx,cy+.0265f*fontSize,new Color(1,214/255f,72/255f,.82f));
    }
    float now()=>last;
    // A line of text centered on (cx, cy) (the CSS line box center), dy px lower, at size px with the
    // letter-spacing in px and the stroke's outer half in px.
    void Line(TMP_Text t,string text,float size,float spacing,float cx,float cy,float dy,Color fill,Color stroke,float strokePx){
        t.fontSize=size;t.characterSpacing=spacing*100/size;
        if(t.text!=text)t.text=text;
        t.color=fill;
        RicoUI.Place(t.rectTransform,cx,cy+.0265f*size+dy,600,size*2);
        RicoText.Stroke(t,strokePx,stroke);
    }

    // A text-shadow or drop-shadow glow: the stroked text meshes (each dy px lower) drawn into a texture
    // at half a texel per design px, blurred by sigma px (Hidden/RicoTextGlow, across then down) and shown
    // tinted under the text. Redrawn only when its key (text and size) changes.
    sealed class Halo {
        const float K=.5f;
        readonly RawImage image;readonly int w,h;readonly string name;
        RenderTexture a,b;CommandBuffer draw;string key;
        public Halo(RawImage image,int w,int h,string name){this.image=image;this.w=w;this.h=h;this.name=name;}
        public void Draw(string key,Material blur,float sigma,params (TMP_Text text,float dy)[] parts){
            if(a==null){
                a=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32){name=name};
                b=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32){name=name+" Blur"};
                draw=new CommandBuffer{name=name};image.texture=a;
            }
            if(key==this.key)return;
            this.key=key;
            float W=w/K,H=h/K;
            draw.Clear();
            draw.SetRenderTarget(a);draw.ClearRenderTarget(false,true,Color.clear);
            draw.SetGlobalVector("_ScreenParams",new Vector4(w,h,1+1f/w,1+1f/h));
            draw.SetViewProjectionMatrices(Matrix4x4.identity,Matrix4x4.Ortho(-W/2,W/2,-H/2,H/2,-100,100));
            foreach(var part in parts){
                part.text.ForceMeshUpdate();
                draw.DrawMesh(part.text.mesh,Matrix4x4.Translate(new Vector3(0,-part.dy,0)),part.text.fontMaterial,0,0);
            }
            Graphics.ExecuteCommandBuffer(draw);
            blur.SetFloat("_Sigma",sigma*K);
            Graphics.Blit(a,b,blur,0);Graphics.Blit(b,a,blur,1);
        }
        public void Place(float cx,float cy,Color color){RicoUI.Place(image,cx,cy,w/K,h/K);image.color=color;}
        public void Release(){if(a){a.Release();b.Release();}draw?.Release();}
    }
    void OnDestroy(){amountHalo?.Release();labelGlow?.Release();labelHalo?.Release();}
}
