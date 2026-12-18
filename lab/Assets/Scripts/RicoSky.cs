using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using static RicoLayout;

// Garden, sky and forest above the reels, as ui/park/circus-aaa-fx.js draws its canvases:
// clouds turning on a circle, plane, UFO and rocket visitors, motes, and the forest cameos
// (Tony and Ray walk in, Tucker lands on a branch).
// Its images live in the Slot prefab: Living (clipped to the sky canvas) holds the clouds, puffs,
// visitor and motes in painting order; Cameo (clipped to the forest band) holds the cameo parts.
public sealed class RicoSky : RicoPart {
    [SerializeField] Image garden,skyGrad;
    [SerializeField] Rect skyGradSpot;
    [SerializeField] Image[] backClouds,frontClouds,puffImages,moteImages;
    [SerializeField] Image visitorImage;
    [SerializeField] Sprite[] clouds=new Sprite[2];
    [SerializeField] Sprite plane,ufo,rocket;
    [SerializeField] GameObject shrubsFront,cameo;
    [SerializeField] Image cameoShadow,leaves;
    [SerializeField] Image[] cameoParts=new Image[3];
    [SerializeField] RectTransform leavesMask;
    [SerializeField] Sprite[] tony=new Sprite[3],ray=new Sprite[3],tucker=new Sprite[3];
    int puffCursor,partCursor;
    struct Cloud{public float offset,height,w,alpha;public bool flip;public int variant;}
    struct Visitor{public int kind,dir;public float x,y,vx,vy,t,puffAcc;}
    struct Puff{public float x,y,r,grow,life,dur,alpha;public Color color;}
    const float CloudStep=Mathf.PI*2/12,CloudRadius=453/CloudStep;
    Cloud[] back,front;
    Visitor visitor;bool flying;int visitorIdx;float nextVisitorIn=3.2f;
    readonly List<Puff> puffs=new List<Puff>();
    readonly float[,] motes=new float[8,6];

    static readonly string[] CameoKinds={"tony","tucker","ray","tucker"};
    float nextForestIn=-1,cameoAge,cameoReveal;string cameoKind;bool cameoRight,nextTuckerRight=true;int cameoIndex;

    public string Cameo=>cameoKind;
    public float CameoAge=>cameoAge;

    // Background up to the park foreground; `busy` (spin or prize) holds the forest cameos back.
    public void Paint(float now,float dt,bool busy,float viewW,float viewH){
        if(back==null)Setup();
        // Garden lawn (cover) and sky band grow with the screen; horizon, skyline and shrubs are fixed.
        float gw=Mathf.Max(475,viewW,viewH*941f/1672),gh=gw*1672/941;
        RicoUI.Place(garden,195,422,gw,gh);
        RicoUI.Place(skyGrad,195,skyGradSpot.y+skyGradSpot.height/2,Mathf.Max(skyGradSpot.width,viewW+4),skyGradSpot.height);
        Living(now,dt);
        RicoUI.Show(shrubsFront,Forest(busy,dt));
    }

    void Setup(){
        back=new Cloud[12];front=new Cloud[12];
        for(int i=0;i<12;i++){
            front[i]=new Cloud{offset=i*CloudStep,height=91-((i%4)-1.5f)*10,w=225+(i%3)*28,alpha=.88f+(i%2)*.08f,flip=i%2==0,variant=i%2};
            back[i]=new Cloud{offset=(i+.5f)*CloudStep,height=53-((i%3)-1)*14,w=155+(i%3)*24,alpha=.68f+(i%3)*.06f,flip=i%2==1,variant=i%2};
        }
        for(int i=0;i<8;i++){motes[i,0]=40+((i*57)%375);motes[i,1]=52+((i*23)%120);motes[i,2]=1.6f+(i%3)*.9f;motes[i,3]=-(5+(i%3)*3.5f);motes[i,4]=(i%2==0?1:-1)*(3+(i%3)*2);motes[i,5]=i*1.1f;}
    }
    // Canvas drawing in stage units: center (x, y), size, canvas rotation in radians (clockwise).
    static void StageSprite(Image img,float x,float y,float w,float h,float alpha,float turn=0,bool flipX=false,bool flipY=false){
        RicoUI.Place(img,Sx+x*Sk,Sy+y*Sk,w*Sk,h*Sk,turn*Mathf.Rad2Deg,flipX,flipY);
        img.color=new Color(1,1,1,alpha);RicoUI.Show(img,true);
    }
    static void Dot(Image img,float x,float y,float w,float h,Color c){
        RicoUI.Place(img,x,y,w,h);img.color=c;RicoUI.Show(img,true);
    }
    void Clouds(Cloud[] layer,Image[] images,float angle){
        for(int i=0;i<layer.Length;i++){
            var cl=layer[i];var img=images[i];
            float ang=Mathf.Repeat(angle+cl.offset+Mathf.PI,Mathf.PI*2)-Mathf.PI;
            if(Mathf.Abs(ang)>.56f){RicoUI.Show(img,false);continue;}
            float x=453/2f+CloudRadius*Mathf.Sin(ang),y=cl.height+CloudRadius*(1-Mathf.Cos(ang));
            float h=cl.w*248/480f,turn=ang*.55f;
            // drawImage(sp,-w/2,-h*.52,w,h) after translate+rotate: the center sits .02h above the pivot.
            img.sprite=clouds[cl.variant];
            StageSprite(img,x+.02f*h*Mathf.Sin(turn),y-.02f*h*Mathf.Cos(turn),cl.w,h,cl.alpha,turn,cl.flip);
        }
    }
    void Living(float now,float dt){
        float angle=-CloudStep/4+27*now/CloudRadius;
        Clouds(back,backClouds,angle);
        puffCursor=0;
        for(int i=puffs.Count-1;i>=0;i--){
            var pf=puffs[i];pf.life+=dt;
            if(pf.life>=pf.dur){puffs.RemoveAt(i);continue;}
            puffs[i]=pf;
            float p=pf.life/pf.dur,rad=Mathf.Max(.5f,pf.r+p*pf.grow);
            var c=pf.color;c.a=(1-p)*pf.alpha;
            if(puffCursor<puffImages.Length)Dot(puffImages[puffCursor++],Sx+pf.x*Sk,Sy+pf.y*Sk,rad*2*Sk,rad*2*Sk,c);
        }
        for(int i=puffCursor;i<puffImages.Length;i++)RicoUI.Show(puffImages[i],false);
        RicoUI.Show(visitorImage,flying);
        if(!flying){
            nextVisitorIn-=dt;
            if(nextVisitorIn<=0){
                int kind=visitorIdx%3;visitorIdx++;int dir=visitorIdx%2==1?1:-1;
                visitor=kind==0?new Visitor{kind=0,dir=dir,x=dir>0?-56:453+56,y=76+(visitorIdx%3)*16,vx=dir*46}
                    :kind==1?new Visitor{kind=1,dir=dir,x=dir>0?-56:453+56,y=78+(visitorIdx%2)*22,vx=dir*38}
                    :new Visitor{kind=2,dir=dir,x=dir>0?-48:453+48,y=144,vx=dir*64,vy=-20};
                flying=true;
            }
        }else{
            var v=visitor;v.t+=dt;v.x+=v.vx*dt;v.y+=v.vy*dt;v.puffAcc+=dt;
            if(v.kind==0&&v.puffAcc>=.14f){v.puffAcc=0;puffs.Add(new Puff{x=v.x-v.dir*26,y=v.y+4,r=2.5f,grow=5.5f,dur=1.25f,color=Color.white,alpha=.42f});}
            else if(v.kind==2&&v.puffAcc>=.065f){v.puffAcc=0;puffs.Add(new Puff{x=v.x-v.dir*24,y=v.y+6,r=3,grow=7,dur=.85f,color=Hex("fff3c4"),alpha=.52f});}
            float bob=v.kind==1?Mathf.Sin(v.t*4.2f)*4.5f:Mathf.Sin(v.t*3.1f)*2.5f;
            visitorImage.sprite=v.kind==0?plane:v.kind==1?ufo:rocket;
            if(v.kind==0)StageSprite(visitorImage,v.x,v.y+bob,78,78,1,Mathf.Sin(v.t*3.1f)*.04f*v.dir,v.dir<0);
            else if(v.kind==1)StageSprite(visitorImage,v.x,v.y+bob,66,66*191f/256,1,Mathf.Sin(v.t*2.4f)*.07f*v.dir);
            else StageSprite(visitorImage,v.x,v.y+bob,68,68*126f/256,1,Mathf.Atan2(v.vy,v.vx),false,v.dir<0);
            visitor=v;
            if(v.x<-85||v.x>453+85||v.y<-60){flying=false;nextVisitorIn=7.5f+Random.value*5.5f;RicoUI.Show(visitorImage,false);}
        }
        Clouds(front,frontClouds,angle);
        for(int i=0;i<8;i++){
            motes[i,5]+=dt*1.8f;motes[i,1]+=motes[i,3]*dt;motes[i,0]+=(motes[i,4]+Mathf.Sin(motes[i,5])*4)*dt;
            if(motes[i,1]<18){motes[i,1]=185;motes[i,0]=35+Random.value*380;}
            if(motes[i,0]<10)motes[i,0]=453-10;
            if(motes[i,0]>453-10)motes[i,0]=10;
            float a=.28f+.34f*Mathf.Sin(motes[i,5]*1.3f);
            if(a<=.04f){RicoUI.Show(moteImages[i],false);continue;}
            Dot(moteImages[i],Sx+motes[i,0]*Sk,Sy+motes[i,1]*Sk,motes[i,2]*2*Sk,motes[i,2]*2*Sk,Hex("fffbe0",a));
        }
    }

    // Canvas chain translate(o) scale(f,1) rotate(lean) translate(-anchor), then the part turns by b about its pivot.
    void Part(Sprite sprite,float w,float h,Vector2 o,float f,float lean,Vector2 anchor,Vector2 pivot,float b){
        Vector2 c=Rot(new Vector2(w/2,h/2)-pivot,b)+pivot-anchor;c=Rot(c,lean);c.x*=f;c+=o;
        var img=cameoParts[partCursor++];img.sprite=sprite;
        RicoUI.Place(img,Sx+c.x*Sk,Sy+c.y*Sk,w*Sk,h*Sk,f*(lean+b)*Mathf.Rad2Deg,f<0);
    }
    // drawForestCameo. Returns true when a cameo shows (the front shrubs then cover its feet).
    bool Forest(bool busy,float dt){
        bool shown=Visit(busy,dt);
        RicoUI.Show(cameo,shown);
        return shown;
    }
    bool Visit(bool busy,float dt){
        if(nextForestIn<0)nextForestIn=18+Random.value*12;
        if(cameoKind==null){
            if(busy){nextForestIn=Mathf.Max(nextForestIn,18);return false;}
            nextForestIn-=dt;
            if(dt<=0||flying||nextForestIn>0)return false;
            cameoKind=CameoKinds[cameoIndex++%CameoKinds.Length];
            cameoRight=cameoKind=="tucker"&&nextTuckerRight;
            if(cameoKind=="tucker")nextTuckerRight=!cameoRight;
            cameoAge=cameoReveal=0;
        }
        bool bird=cameoKind=="tucker";float entry=bird?1.1f:1.3f,leave=bird?3.7f:3.1f,duration=leave+entry;
        if(busy)cameoReveal=Mathf.Max(0,cameoReveal-dt/.18f);
        else{cameoAge+=dt;cameoReveal=cameoAge<entry?Smooth(cameoAge/entry):1-Smooth((cameoAge-leave)/entry);}
        if((busy&&cameoReveal==0)||cameoAge>=duration){cameoKind=null;nextForestIn=60+Random.value*40;return false;}
        float age=cameoAge,reveal=cameoReveal;
        partCursor=0;
        RicoUI.Show(leavesMask.gameObject,false);
        if(bird){
            float scale=cameoRight?.8f:1,w=45*scale,h=w*234f/256;
            float perchX=cameoRight?331:98,perchY=cameoRight?141:137,perched=age-entry;
            bool departing=busy||age>=leave;
            System.Func<float,float,float> pulse=(start,dur)=>Mathf.Sin(Mathf.PI*Mathf.Clamp01((age-start)/dur));
            float hop=3.5f*pulse(2.05f,.38f);
            float travel=(1-reveal)*((cameoRight?453-perchX:perchX)+30)-2*Smooth((age-2.05f)/.38f)*reveal;
            float x=perchX+(cameoRight?travel:-travel);
            float approach=Smooth((age-.69f)/.41f),press=1.5f*pulse(entry,.26f);
            float feet=departing?perchY-9*Mathf.Sin(Mathf.PI*reveal):perchY-3+3*approach-6*pulse(.24f,.86f)+press-hop;
            float fly=Mathf.Max(1-Smooth((perched-.04f)/.34f),Mathf.Max(Smooth((age-leave+.14f)/.22f),busy?1-reveal:0));
            float adjust=pulse(2.78f,.58f);
            float lean=-.11f*pulse(.76f,.34f)+.085f*pulse(entry,.32f)+.045f*pulse(1.6f,.32f)-.055f*adjust;
            float contact=Smooth((feet-perchY+6)/6)*Smooth((reveal-.93f)/.07f);
            if(contact>0)Dot(cameoShadow,Sx+x*Sk,Sy+perchY*Sk,22*scale*Sk,4.8f*scale*Sk,Hex("183d0e",.38f*contact));
            else RicoUI.Show(cameoShadow,false);
            fly=Mathf.Max(fly,hop*.055f);
            float flap=Mathf.Sin(age*Mathf.PI*7)*(.012f+fly*.30f);
            var o=new Vector2(x,feet);float f=cameoRight?-1:1;var anchor=new Vector2(w/2,h*.985f);
            Part(tucker[0],w,h,o,f,lean,anchor,new Vector2(.43f*w,.58f*h),-.65f*(1-fly)-flap);
            Part(tucker[1],w,h,o,f,lean,anchor,new Vector2(.63f*w,.55f*h),(1.35f-.6f*adjust)*(1-fly)+flap);
            Part(tucker[2],w,h,o,f,lean,anchor,Vector2.zero,0);
            if(contact>0){
                // The leaves in front of the feet: the park foreground inside a 14 x 5 ellipse.
                float fh=520*510f/906,ex=Sx+perchX*Sk,ey=Sy+(perchY+4)*Sk,rx=14*Sk,ry=5*Sk;
                RicoUI.Show(leavesMask.gameObject,true);
                RicoUI.Frame(leavesMask,ex-rx,ey-ry,2*rx,2*ry);
                RicoUI.Place(leaves,Sx+(-33.5f+260)*Sk,Sy+(-160+(366-fh)*.96f+fh/2)*Sk,520*Sk,fh*Sk);
                leaves.color=new Color(1,1,1,contact);
            }
        }else{
            bool tony=cameoKind=="tony";
            float w=tony?64:58,h=w*(tony?512f/365:256f/241);
            float x=tony?-40+(75+40)*reveal:453+40-(453+40-365)*reveal;
            float walking=age<entry?1-Smooth((age-entry+.24f)/.24f):Smooth((age-leave)/.2f),phase=age*Mathf.PI*6.6f;
            float floor=tony?221:202,foot=tony?1:.985f;
            Dot(cameoShadow,Sx+x*Sk,Sy+floor*Sk,w*.56f*Sk,3.2f*Sk,Hex("203913",.15f));
            var o=new Vector2(x,floor-Mathf.Abs(Mathf.Sin(phase))*.7f*walking);
            float lean=(tony?.018f:-.02f)*Mathf.Sin(age*2)*(1-walking);var anchor=new Vector2(w/2,h*foot);
            float[] pivots=tony?new[]{.46f,.80f}:new[]{.37f,.63f};
            var parts=tony?this.tony:ray;
            for(int i=0;i<2;i++)Part(parts[i],w,h,o,1,lean,anchor,new Vector2(pivots[i]*w,.77f*h),Mathf.Sin(phase+i*Mathf.PI)*.34f*walking);
            Part(parts[2],w,h,o,1,lean,anchor,Vector2.zero,0);
        }
        return true;
    }
}
