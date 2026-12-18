using System.Collections.Generic;
using UnityEngine;

// King Rico V2 in Unity, laid out exactly as the web preview V-23 at 390 x 844 design pixels.
// Every piece of art is baked by lab/Tools/bake.py from repository SVG/webp and the preview CSS;
// Resources/bake.txt holds each texture's design rectangle (x, y down, w, h).
public sealed class RicoSlot : MonoBehaviour {
    const int Width = 390, Height = 844;
    readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
    readonly Dictionary<string, Rect> spots = new Dictionary<string, Rect>();
    readonly List<SpriteRenderer> pool = new List<SpriteRenderer>();
    readonly List<MeshRenderer> plates=new List<MeshRenderer>();
    readonly List<TextMesh> texts=new List<TextMesh>();
    int plateCursor,textCursor,order;
    Font font;Material plateMat,spriteMat;Mesh quad;MaterialPropertyBlock block,clipBlock;
    float emScale,inkLift;
    const int FontPx=128;
    static readonly int[] tape={0,10,2,8,12,6,0,11,5,13,14};
    readonly int[] stakes={100,250,500,1000,2500,5000,10000,25000,50000,100000,250000,500000,1000000};
    readonly int[] board={10,2,0,6,8,5,11,12,14};
    readonly int[] next=new int[9];
    int cursor,stake=3,coins=505000,win,lines,shields,wheels,meter;
    int[] receipt;
    bool free,turbo,fast;
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern string RicoRound(int stake);
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern void RicoReady();
    int shown;
    float started=-10, finished=-10, lightOn=-10, last=-1, activeAt=-10, idleAt=-10, idleFrom;
    public bool Rolling {get;private set;}
    public string Cameo=>cameoKind;public float CameoAge=>cameoAge;
    public int Credits => coins;
    Camera cam;
    AudioSource audioOut;
    AudioClip[] tones;
    int stops;
    // Keys: 1 spin, 2 minus, 3 plus. Press eases in, release eases out like the CSS transitions.
    int held,releasedKey;float pressAt=-10,releaseAt=-10,releaseFrom;

    // ---- web geometry (design pixels, measured on the preview at 390 x 844) ----
    const float CellW=103.01f,CellH=99.16f,RowPitch=127.945f,ColPitch=132.695f;
    const float BlurPadX=6,BlurPadY=26;   // Tools/bake.py BLUR_PAD
    const float ReelTop=183.31f,ReelBottom=567.15f;
    static readonly float[] LineX={62.31f,195f,327.7f},LineY={247.04f,377.73f,504.68f};   // payline centers
    static readonly float[] CellX={10.8f,143.5f,276.19f};
    const float CellY0=197.71f;
    const float SpinX=75.89f,SpinY=606.59f,SpinK=238.22f/277;
    const float BetK=77.4f/90;
    // The sky canvases are 453 x 260 stage units shown at 0.86 from (0.21, 7.73).
    const float Sk=389.58f/453,Sx=.21f,Sy=7.73f;

    void Start(){
        Setup(GetComponent<Camera>());
        audioOut=gameObject.AddComponent<AudioSource>();
        tones=new AudioClip[5];
        for(int i=0;i<5;i++){
            float[] samples=new float[4800];
            float hz=new float[]{196,330,392,494,659}[i];
            for(int j=0;j<samples.Length;j++){
                float t=j/24000f;
                samples[j]=.18f*Mathf.Sin(6.28318f*hz*t)*Mathf.Exp(-23*t)*Mathf.Min(1,t*450);
            }
            tones[i]=AudioClip.Create("Rico",samples.Length,1,24000,false);
            tones[i].SetData(samples,0);
        }
    }
    public void Setup(Camera camera){
        cam=camera;
        font=Resources.Load<Font>("Baloo");
        if(!font)throw new System.Exception("Missing Baloo");
        plateMat=new Material(Resources.Load<Shader>("Plate"));block=new MaterialPropertyBlock();clipBlock=new MaterialPropertyBlock();
        spriteMat=new Material(Resources.Load<Shader>("Sprite"));
        quad=new Mesh{name="Plate quad",vertices=new[]{new Vector3(-.5f,-.5f),new Vector3(.5f,-.5f),new Vector3(.5f,.5f),new Vector3(-.5f,.5f)},
            uv=new[]{new Vector2(0,0),new Vector2(1,0),new Vector2(1,1),new Vector2(0,1)},triangles=new[]{0,2,1,0,3,2}};
        var table=Resources.Load<TextAsset>("bake");
        if(!table)throw new System.Exception("Missing bake table");
        foreach(var line in table.text.Split('\n')){
            var f=line.Trim().Split(' ');if(f.Length!=5)continue;
            spots[f[0]]=new Rect(P(f[1]),P(f[2]),P(f[3]),P(f[4]));
        }
        // Calibrate TextMesh so `size` equals the CSS font-size in design pixels and digits sit on y.
        var probe=new GameObject("Font probe").AddComponent<TextMesh>();
        probe.font=font;probe.fontSize=FontPx;probe.anchor=TextAnchor.MiddleCenter;probe.characterSize=1;probe.text="0";
        // TextMesh bounds cover the whole line box: Baloo 2 is 1.602 em tall (hhea 1078/-524 of 1000).
        var b=probe.GetComponent<MeshRenderer>().bounds;
        float worldPerEm=b.size.y>0?b.size.y/1.602f:FontPx*.1f;
        emScale=1/worldPerEm;inkLift=-.0265f;
        Debug.Log("RICO_FONT line="+b.size.y+" em="+emScale+" spots="+spots.Count);
        if(Application.isPlaying)Destroy(probe.gameObject);else DestroyImmediate(probe.gameObject);
        cam.orthographic=true;
        cam.orthographicSize=Height/2;
        cam.transform.position=new Vector3(195,-422,-300);
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.1f,.47f,.88f);
        cam.allowHDR=false;
        cam.allowMSAA=false;
    }
    static float P(string s)=>float.Parse(s,System.Globalization.CultureInfo.InvariantCulture);
    Sprite Art(string key){
        if(sprites.TryGetValue(key,out var s))return s;
        Texture2D t;
        if(key=="solid")t=Texture2D.whiteTexture;
        else if(key=="dot")t=Dot();
        else if(key.StartsWith("ring"))t=RingTex(int.Parse(key.Substring(4)));
        else t=Resources.Load<Texture2D>(key);
        if(!t)throw new System.Exception("Missing "+key);
        if(key=="wallet"){
            // 9-slice: 12 px padding, 17 px radius and the 2 px border, at 1.076 design px per CSS px, baked at 3x.
            float edge=(12+17+2)*1.25f*.8609f*3;
            return sprites[key]=Sprite.Create(t,new Rect(0,0,t.width,t.height),Vector2.one*.5f,3,0,SpriteMeshType.FullRect,new Vector4(edge,0,edge,0));
        }
        return sprites[key]=Sprite.Create(t,new Rect(0,0,t.width,t.height),Vector2.one*.5f,1,0,SpriteMeshType.FullRect);
    }
    // Ring of outer radius 64 px and `q` px stroke, for canvas arc strokes.
    static Texture2D RingTex(int q){
        var t=new Texture2D(128,128,TextureFormat.RGBA32,true){wrapMode=TextureWrapMode.Clamp};
        var px=new Color[128*128];
        for(int y=0;y<128;y++)for(int x=0;x<128;x++){
            float d=Mathf.Sqrt((x-63.5f)*(x-63.5f)+(y-63.5f)*(y-63.5f));
            px[y*128+x]=new Color(1,1,1,Mathf.Clamp01(64-d)*Mathf.Clamp01(d-(64-q)+1));
        }
        t.SetPixels(px);t.Apply();return t;
    }
    static Texture2D Dot(){
        var t=new Texture2D(64,64,TextureFormat.RGBA32,true){wrapMode=TextureWrapMode.Clamp};
        var px=new Color[64*64];
        for(int y=0;y<64;y++)for(int x=0;x<64;x++){
            float d=Mathf.Sqrt((x-31.5f)*(x-31.5f)+(y-31.5f)*(y-31.5f));
            px[y*64+x]=new Color(1,1,1,Mathf.Clamp01(31.5f-d));
        }
        t.SetPixels(px);t.Apply();return t;
    }
    // Sprite centered at (x, y) design pixels; clip is (left, top, right, bottom) and circle (x, y, radius), in design pixels.
    void Draw(string key,float x,float y,float w,float h,Color? tint=null,Vector4? clip=null,float turn=0,bool flipX=false,bool flipY=false,Vector4? circle=null,Vector2? filter=null){
        if(pool.Count==cursor){
            var obj=new GameObject("Layer "+cursor);
            obj.transform.SetParent(transform.parent);
            var sr=obj.AddComponent<SpriteRenderer>();
            sr.sharedMaterial=spriteMat;
            pool.Add(sr);
        }
        var r=pool[cursor++];
        r.enabled=true;r.sortingOrder=order++;
        var s=Art(key);
        r.sprite=s;
        r.color=tint??Color.white;
        r.flipX=flipX;r.flipY=flipY;
        r.transform.position=new Vector3(x,-y,0);
        r.transform.rotation=turn==0?Quaternion.identity:Quaternion.Euler(0,0,-turn);
        if(key=="wallet"){r.drawMode=SpriteDrawMode.Sliced;r.size=new Vector2(w,h);r.transform.localScale=Vector3.one;}
        else{r.drawMode=SpriteDrawMode.Simple;r.transform.localScale=new Vector3(w/s.rect.width,h/s.rect.height,1);}
        var c=clip??new Vector4(-1e5f,-1e5f,1e5f,1e5f);
        r.GetPropertyBlock(clipBlock);
        clipBlock.SetVector("_Clip",new Vector4(c.x,-c.w,c.z,-c.y));
        var o=circle??new Vector4(0,0,1e6f,0);
        clipBlock.SetVector("_Circle",new Vector4(o.x,-o.y,o.z,o.w));
        var fl=filter??Vector2.one;
        clipBlock.SetVector("_Filter",new Vector4(fl.x,fl.y,0,0));
        r.SetPropertyBlock(clipBlock);
    }
    // A baked piece at its web rectangle, optionally moved, faded and clipped.
    void Put(string key,float dx=0,float dy=0,float alpha=1,Vector4? clip=null,Vector3? circle=null){
        var p=spots[key];
        Draw(key,p.x+p.width/2+dx,p.y+p.height/2+dy,p.width,p.height,new Color(1,1,1,alpha),clip,0,false,false,circle.HasValue?(Vector4?)new Vector4(circle.Value.x,circle.Value.y,circle.Value.z,0):null);
    }
    static string Money(int number,bool cents)=>(number/100m).ToString(cents?"#,0.00":"#,0.##",System.Globalization.CultureInfo.InvariantCulture).Replace(',','_').Replace('.',',').Replace('_','.');
    // Text in Baloo 2 ExtraBold; size is the CSS font-size of the web preview, in design pixels.
    void Text(string str,float x,float y,float size,Color color){
        if(texts.Count==textCursor){
            var go=new GameObject("Text "+textCursor);go.transform.SetParent(transform.parent);
            var tm=go.AddComponent<TextMesh>();tm.font=font;tm.fontSize=FontPx;tm.anchor=TextAnchor.MiddleCenter;tm.alignment=TextAlignment.Center;
            go.GetComponent<MeshRenderer>().sharedMaterial=font.material;texts.Add(tm);
        }
        var t=texts[textCursor++];var mr=t.GetComponent<MeshRenderer>();
        mr.enabled=true;mr.sortingOrder=order++;
        if(t.text!=str)t.text=str;
        t.color=color;t.characterSize=size*emScale;
        t.transform.position=new Vector3(x,-y+size*inkLift,-195);
    }
    float TextWidth(string str,float size){
        font.RequestCharactersInTexture(str,FontPx);float w=0;
        foreach(char c in str)if(font.GetCharacterInfo(c,out var info,FontPx))w+=info.advance;
        return w*size/FontPx;
    }
    // CSS-like text: drop shadow, then an outline ring, then the fill.
    void Styled(string str,float x,float y,float size,Color fill,Color line,float stroke,Color shade,float drop){
        if(drop!=0)Text(str,x,y+drop,size,shade);
        if(stroke>0)for(int k=0;k<8;k++){float a=k*Mathf.PI/4;Text(str,x+Mathf.Cos(a)*stroke,y+Mathf.Sin(a)*stroke,size,line);}
        Text(str,x,y,size,fill);
    }
    static Color Hex(string s,float a=1){
        int v=System.Convert.ToInt32(s,16);
        return new Color((v>>16&255)/255f,(v>>8&255)/255f,(v&255)/255f,a);
    }
    struct Look{public Color top,mid,bot,edge,lip;public float stop,radius,border,lipH,shine,shade,mode,radial;}
    static readonly Look PillLook=new Look{top=new Color(.29f,.063f,.455f,.96f),mid=new Color(.2f,.04f,.33f,.97f),bot=new Color(.125f,.024f,.22f,.98f),stop=.5f,edge=Hex("ffe074"),lip=Hex("7a3e06"),radius=99,border=2,lipH=4,shine=.48f,shade=.62f};
    void Plate(in Look l,float x,float y,float w,float h,float alpha=1,float z=-195){
        if(plates.Count==plateCursor){
            var go=new GameObject("Plate "+plateCursor);go.transform.SetParent(transform.parent);
            go.AddComponent<MeshFilter>().sharedMesh=quad;var mr=go.AddComponent<MeshRenderer>();mr.sharedMaterial=plateMat;plates.Add(mr);
        }
        var r=plates[plateCursor++];r.enabled=true;r.sortingOrder=order++;
        r.transform.position=new Vector3(x,-y,z);r.transform.localScale=new Vector3(w+48,h+48,1);
        block.Clear();
        block.SetVector("_Size",new Vector4(w,h,0,0));block.SetFloat("_Radius",l.radius);block.SetFloat("_Border",l.border);block.SetFloat("_Lip",l.lipH);
        block.SetColor("_Top",l.top);block.SetColor("_Mid",l.mid);block.SetColor("_Bot",l.bot);block.SetFloat("_MidStop",l.stop);
        block.SetColor("_Edge",l.edge);block.SetColor("_LipColor",l.lip);block.SetFloat("_Shine",l.shine);block.SetFloat("_Shade",l.shade);
        block.SetFloat("_Mode",l.mode);block.SetFloat("_Radial",l.radial);block.SetFloat("_Alpha",alpha);
        r.SetPropertyBlock(block);
    }
    void Tone(int n){if(audioOut)audioOut.PlayOneShot(tones[n]);}

    // ---- input ----
    static bool Inside(float x,float y,float l,float t,float w,float h)=>x>=l&&x<=l+w&&y>=t&&y<=t+h;
    public void Tap(float x,float y,float now){
        if(Rolling||now-finished<.32f)return;
        if((x-355)*(x-355)+(y-45.2f)*(y-45.2f)<26*26){turbo=!turbo;Tone(2);return;}
        bool minus=Inside(x,y,12.25f,631.1f,77.4f,93.4f),plus=Inside(x,y,300.35f,631.1f,77.4f,93.4f);
        if(minus||plus){
            if(free)return;
            held=minus?2:3;pressAt=now;
            stake=Mathf.Clamp(stake+(minus?-1:1),0,stakes.Length-1);
            Tone(1);return;
        }
        if(!Inside(x,y,SpinX,601.43f,238.22f,147))return;
        if(!free&&coins<stakes[stake])return;
        held=1;pressAt=now;
#if UNITY_WEBGL && !UNITY_EDITOR
        string data=RicoRound(stakes[stake]);
        if(string.IsNullOrEmpty(data))return;
        receipt=System.Array.ConvertAll<string,int>(data.Split(','),int.Parse);
        Spin(receipt,now);
#else
        var grid=new int[9];for(int i=0;i<9;i++)grid[i]=tape[Random.Range(0,tape.Length)];
        Spin(grid,now);
#endif
    }
    public void Spin(int[] target,float now){
        if(Rolling)return;
        coins-=receipt==null?stakes[stake]:receipt[9];win=lines=stops=0;
        System.Array.Copy(target,next,9);
        fast=turbo;started=now;Rolling=true;lightOn=now;Tone(0);
    }
    static readonly int[,] paths={{0,1,2},{3,4,5},{6,7,8},{0,4,8},{2,4,6},{0,3,6},{1,4,7},{2,5,8}};
    static readonly int[] rates={7,0,5,0,0,0,10,0,15,0,3,0,0,0,0};
    public static int Evaluate(int[] grid,int cost,out int mask){
        mask=0;int total=0,paid=0;
        for(int i=0;i<8;i++){
            int k=grid[paths[i,0]];
            if(k!=grid[paths[i,1]]||k!=grid[paths[i,2]])continue;
            if(rates[k]>0){total+=rates[k]*(i<3?2:i<5?3:1);paid++;}
            for(int j=0;j<3;j++)mask|=1<<paths[i,j];
        }
        return (int)(((long)cost*total*(paid==8?10:1)+5)/10);
    }
    void Pay(float now){
        Rolling=false;finished=now;next.CopyTo(board,0);
        win=Evaluate(board,stakes[stake],out lines);
        if(receipt!=null){
            win=receipt[10];shields=receipt[11];wheels=receipt[12];free=receipt[13]>0;meter=receipt[14];receipt=null;
        }
        coins+=win;if(win>0)Tone(4);
    }
    void Update(){
        if(Input.GetMouseButtonDown(0)){
            var p=cam.ScreenToWorldPoint(Input.mousePosition);
            Tap(p.x,-p.y,Time.time);
        }
        Frame(Time.time);
#if UNITY_WEBGL && !UNITY_EDITOR
        // The second update follows the first rendered frame with input already polled.
        if(shown<2&&++shown==2)RicoReady();
#endif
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

    // ---- living sky, as ui/park/circus-aaa-fx.js draws its canvases ----
    struct Cloud{public float offset,height,w,alpha;public bool flip;public int variant;}
    Cloud[] backClouds,frontClouds;
    const float CloudStep=Mathf.PI*2/12,CloudRadius=453/CloudStep;
    struct Visitor{public int kind,dir;public float x,y,vx,vy,t,puffAcc;}
    struct Puff{public float x,y,r,grow,life,dur,alpha;public Color color;}
    Visitor visitor;bool flying;int visitorIdx;float nextVisitorIn=3.2f;
    readonly List<Puff> puffs=new List<Puff>();
    readonly float[,] motes=new float[8,6];
    void SkySetup(){
        backClouds=new Cloud[12];frontClouds=new Cloud[12];
        for(int i=0;i<12;i++){
            frontClouds[i]=new Cloud{offset=i*CloudStep,height=91-((i%4)-1.5f)*10,w=225+(i%3)*28,alpha=.88f+(i%2)*.08f,flip=i%2==0,variant=i%2};
            backClouds[i]=new Cloud{offset=(i+.5f)*CloudStep,height=53-((i%3)-1)*14,w=155+(i%3)*24,alpha=.68f+(i%3)*.06f,flip=i%2==1,variant=i%2};
        }
        for(int i=0;i<8;i++){motes[i,0]=40+((i*57)%375);motes[i,1]=52+((i*23)%120);motes[i,2]=1.6f+(i%3)*.9f;motes[i,3]=-(5+(i%3)*3.5f);motes[i,4]=(i%2==0?1:-1)*(3+(i%3)*2);motes[i,5]=i*1.1f;}
    }
    static Vector4 SkyClip=>new Vector4(Sx,Sy,Sx+453*Sk,Sy+260*Sk);
    // Canvas drawing in stage units: center (x, y), size, canvas rotation in radians (clockwise).
    void StageSprite(string key,float x,float y,float w,float h,float alpha,float turn=0,bool flipX=false,bool flipY=false){
        Draw(key,Sx+x*Sk,Sy+y*Sk,w*Sk,h*Sk,new Color(1,1,1,alpha),SkyClip,turn*Mathf.Rad2Deg,flipX,flipY);
    }
    void Clouds(Cloud[] layer,float angle){
        foreach(var cl in layer){
            float ang=Mathf.Repeat(angle+cl.offset+Mathf.PI,Mathf.PI*2)-Mathf.PI;
            if(Mathf.Abs(ang)>.56f)continue;
            float x=453/2f+CloudRadius*Mathf.Sin(ang),y=cl.height+CloudRadius*(1-Mathf.Cos(ang));
            float h=cl.w*248/480f,turn=ang*.55f;
            // drawImage(sp,-w/2,-h*.52,w,h) after translate+rotate: the center sits .02h above the pivot.
            StageSprite("cloud"+cl.variant,x+.02f*h*Mathf.Sin(turn),y-.02f*h*Mathf.Cos(turn),cl.w,h,cl.alpha,turn,cl.flip);
        }
    }
    void Sky(float now,float dt){
        float angle=-CloudStep/4+27*now/CloudRadius;
        Clouds(backClouds,angle);
        for(int i=puffs.Count-1;i>=0;i--){
            var pf=puffs[i];pf.life+=dt;
            if(pf.life>=pf.dur){puffs.RemoveAt(i);continue;}
            puffs[i]=pf;
            float p=pf.life/pf.dur,rad=Mathf.Max(.5f,pf.r+p*pf.grow);
            var c=pf.color;c.a=(1-p)*pf.alpha;
            Draw("dot",Sx+pf.x*Sk,Sy+pf.y*Sk,rad*2*Sk,rad*2*Sk,c,SkyClip);
        }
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
            if(v.kind==0)StageSprite("plane",v.x,v.y+bob,78,78,1,Mathf.Sin(v.t*3.1f)*.04f*v.dir,v.dir<0);
            else if(v.kind==1)StageSprite("ufo",v.x,v.y+bob,66,66*191f/256,1,Mathf.Sin(v.t*2.4f)*.07f*v.dir);
            else StageSprite("rocket",v.x,v.y+bob,68,68*126f/256,1,Mathf.Atan2(v.vy,v.vx),false,v.dir<0);
            visitor=v;
            if(v.x<-85||v.x>453+85||v.y<-60){flying=false;nextVisitorIn=7.5f+Random.value*5.5f;}
        }
        Clouds(frontClouds,angle);
        for(int i=0;i<8;i++){
            motes[i,5]+=dt*1.8f;motes[i,1]+=motes[i,3]*dt;motes[i,0]+=(motes[i,4]+Mathf.Sin(motes[i,5])*4)*dt;
            if(motes[i,1]<18){motes[i,1]=185;motes[i,0]=35+Random.value*380;}
            if(motes[i,0]<10)motes[i,0]=453-10;
            if(motes[i,0]>453-10)motes[i,0]=10;
            float a=.28f+.34f*Mathf.Sin(motes[i,5]*1.3f);
            if(a<=.04f)continue;
            Draw("dot",Sx+motes[i,0]*Sk,Sy+motes[i,1]*Sk,motes[i,2]*2*Sk,motes[i,2]*2*Sk,Hex("fffbe0",a),SkyClip);
        }
    }

    // ---- prize pop and spray, as circus-aaa-fx.js (fxHost above the stage) ----
    struct Spark{public float x,y,vx,vy,g,size,rot,vrot,spin,life,dur;public bool coin;public int tone;}
    struct Ring{public float x,y,r,maxR,life,dur;public Color color;}
    readonly List<Spark> sparks=new List<Spark>();readonly List<Ring> rings=new List<Ring>();
    float sprayedFor=-1;
    static Vector2 CellCenter(int c)=>new Vector2(78+(c%3)*148,260+(c/3)*134);
    void Spray(float x,float y,int count,bool big){
        rings.Add(new Ring{x=x,y=y,r=16,maxR=big?175:108,dur=big?.65f:.46f,color=Hex(big?"ffe878":"ffd85e")});
        for(int i=0;i<count;i++){
            float a=Mathf.PI*2*i/count+(Random.value-.5f)*.35f,sp=(big?145:105)+Random.value*(big?215:145);
            bool coin=i%2==0;
            sparks.Add(new Spark{x=x,y=y,vx=Mathf.Cos(a)*sp,vy=Mathf.Sin(a)*sp-(big?95:65),g=coin?420:280,
                size=coin?(big?26:20)+Random.value*8:(big?9.5f:7)+Random.value*5.5f,rot=Random.value*Mathf.PI*2,
                vrot=(Random.value-.5f)*(coin?7:2),spin=9+Random.value*6,dur=coin?.72f+Random.value*.38f:.52f+Random.value*.34f,coin=coin,tone=i%3});
        }
    }
    void WinFx(float now,float age,float dt){
        dt=Mathf.Min(dt,.05f);
        // countUp: 28 steps of 46 ms from 250 ms after the stop; the pop shows with the first step.
        bool big=win>=stakes[stake]*3;
        float shownAt=.25f+.046f;
        if(!Rolling&&win>0&&age>=shownAt&&sprayedFor!=finished){
            sprayedFor=finished;
            Vector2 sum=Vector2.zero;int n=0;var cells=new List<int>();
            for(int c=0;c<9;c++)if((lines&(1<<c))!=0){sum+=CellCenter(c);n++;cells.Add(c);}
            if(n==0){sum=CellCenter(4);n=1;}
            Vector2 mid=sum/n;
            Spray(mid.x,mid.y,big?32:18,big);
            if(big)for(int i=0;i<Mathf.Min(3,cells.Count);i++){var q=CellCenter(cells[i]);Spray(q.x,q.y,8,false);}
        }
        for(int i=rings.Count-1;i>=0;i--){
            var rg=rings[i];rg.life+=dt;rings[i]=rg;
            if(rg.life>=rg.dur){rings.RemoveAt(i);continue;}
            float p=rg.life/rg.dur,ease=1-Mathf.Pow(1-p,3),rad=Mathf.Max(.5f,rg.r+(rg.maxR-rg.r)*ease);
            float lw=Mathf.Max(1.5f,6.5f*(1-p)),outer=rad+lw/2;
            int q=Mathf.Clamp(Mathf.RoundToInt(lw/outer*64),1,64);
            var c=rg.color;c.a=(1-p)*.82f;
            Draw("ring"+q,Sx+rg.x*Sk,Sy+rg.y*Sk,outer*2*Sk,outer*2*Sk,c);
        }
        for(int i=sparks.Count-1;i>=0;i--){
            var pt=sparks[i];pt.life+=dt;
            if(pt.life>=pt.dur){sparks.RemoveAt(i);continue;}
            pt.vy+=pt.g*dt;pt.x+=pt.vx*dt;pt.y+=pt.vy*dt;pt.rot+=pt.vrot*dt;sparks[i]=pt;
            float p=pt.life/pt.dur,alpha=p<.14f?p/.14f:1-(p-.14f)/.86f;
            if(pt.coin){
                float sx=Mathf.Max(.22f,Mathf.Abs(Mathf.Cos(pt.life*pt.spin))),s=Mathf.Max(8,pt.size);
                Draw("coin",Sx+pt.x*Sk,Sy+pt.y*Sk,s*sx*Sk,s*Sk,new Color(1,1,1,alpha),null,pt.rot*.35f*Mathf.Rad2Deg);
            }else{
                float rad=Mathf.Max(1,pt.size*(1-p*.26f));
                Draw("spark"+pt.tone,Sx+pt.x*Sk,Sy+pt.y*Sk,rad*2.4f*Sk,rad*2.4f*Sk,new Color(1,1,1,alpha),null,pt.rot*Mathf.Rad2Deg);
            }
        }
        // .park-aaa-win-pop: fades in 160 ms, holds 1550 ms (big 1800) after the last count, fades 340 ms.
        if(Rolling||win<=0||age<shownAt)return;
        float fadeAt=.25f+28*.046f+(big?1.8f:1.55f);
        if(age>fadeAt+.34f)return;
        float op=1-Mathf.Pow(1-Mathf.Clamp01((age-shownAt)/.16f),2);
        if(age>fadeAt){float f=Mathf.Clamp01((age-fadeAt)/.34f);op*=1-f*f;}
        int step=Mathf.Min(28,Mathf.FloorToInt((age-.25f)/.046f));
        int value=Mathf.RoundToInt(win*(1-Mathf.Pow(1-step/28f,2.2f)));
        Vector2 at=Vector2.zero;int m=0;
        for(int c=0;c<9;c++)if((lines&(1<<c))!=0){at+=CellCenter(c);m++;}
        at=m>0?at/m:CellCenter(4);
        float px=Sx+Mathf.Clamp(at.x,92,453-92)*Sk,py=Sy+Mathf.Clamp(at.y-16,225,555)*Sk;
        string amount="+"+Money(value,true);
        float font=(big?38:32)*Sk,padX=(big?22:18)*Sk,border=(big?2.5f:2)*Sk;
        float pw=TextWidth(amount,font)-.4f*Sk*amount.Length+2*padX+2*border;
        float ph=(big?38:32)*1.05f*Sk+(big?13:11)*Sk+2*border;
        var look=PillLook;look.border=border;look.lipH=4*Sk;
        Plate(look,px,py,pw,ph,op);
        float ty=py+.5f*Sk;
        // text-shadow 0 2.5px #6b3404; -webkit-text-stroke 1.4px painted under the fill (half shows).
        Styled(amount,px,ty,font,Hex(big?"fffbe0":"fff8c8",op),Hex("6b3404",op),.7f*Sk,Hex("6b3404",op),2.5f*Sk);
    }

    // Fortune Circus reelStop (quick stop): 155 ms ramp to v0 px/ms, constant run, linear brake that
    // passes the target by 10 px, then a 135 ms smoothstep back. Tapes start 85 ms apart per column.
    void Reel(int col,float ms,out float p,out float v,out int count){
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

    void Shrubs(){
        float shrubH=82*94f/256;
        StageSprite("shrub",-15+31,206-shrubH*.72f/2,62,shrubH*.72f,1);
        StageSprite("shrub",35+41,206-shrubH/2,82,shrubH,1);
        StageSprite("shrub",411-41,206-shrubH/2,82,shrubH,1,0,true);
    }
    // ---- forest cameos (drawForestCameo): Tony and Ray walk in, Tucker lands on a branch ----
    static readonly string[] CameoKinds={"tony","tucker","ray","tucker"};
    float nextForestIn=-1,cameoAge,cameoReveal;string cameoKind;bool cameoRight,nextTuckerRight=true;int cameoIndex;
    static float Smooth(float t){t=Mathf.Clamp01(t);return t*t*(3-2*t);}
    static Vector2 Rot(Vector2 v,float a){float c=Mathf.Cos(a),s=Mathf.Sin(a);return new Vector2(v.x*c-v.y*s,v.x*s+v.y*c);}
    static Vector4 CameoClip=>new Vector4(Sx,Sy,Sx+453*Sk,Sy+206*Sk);
    // Canvas chain translate(o) scale(f,1) rotate(lean) translate(-anchor), then the part turns by b about its pivot.
    void Part(string key,float w,float h,Vector2 o,float f,float lean,Vector2 anchor,Vector2 pivot,float b){
        Vector2 c=Rot(new Vector2(w/2,h/2)-pivot,b)+pivot-anchor;c=Rot(c,lean);c.x*=f;c+=o;
        Draw(key,Sx+c.x*Sk,Sy+c.y*Sk,w*Sk,h*Sk,Color.white,CameoClip,f*(lean+b)*Mathf.Rad2Deg,f<0);
    }
    // Returns true when a cameo was drawn (the shrubs then go on top again).
    bool Forest(bool busy,float dt){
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
            if(contact>0)Draw("dot",Sx+x*Sk,Sy+perchY*Sk,22*scale*Sk,4.8f*scale*Sk,Hex("183d0e",.38f*contact),CameoClip);
            fly=Mathf.Max(fly,hop*.055f);
            float flap=Mathf.Sin(age*Mathf.PI*7)*(.012f+fly*.30f);
            var o=new Vector2(x,feet);float f=cameoRight?-1:1;var anchor=new Vector2(w/2,h*.985f);
            Part("tucker_lw",w,h,o,f,lean,anchor,new Vector2(.43f*w,.58f*h),-.65f*(1-fly)-flap);
            Part("tucker_rw",w,h,o,f,lean,anchor,new Vector2(.63f*w,.55f*h),(1.35f-.6f*adjust)*(1-fly)+flap);
            Part("tucker_body",w,h,o,f,lean,anchor,Vector2.zero,0);
            if(contact>0){
                // The leaves in front of the feet: the park foreground inside a 14 x 5 ellipse.
                float fh=520*510f/906;
                Draw("skyline",Sx+(-33.5f+260)*Sk,Sy+(-160+(366-fh)*.96f+fh/2)*Sk,520*Sk,fh*Sk,new Color(1,1,1,contact),CameoClip,0,false,false,
                    new Vector4(Sx+perchX*Sk,Sy+(perchY+4)*Sk,14*Sk,5*Sk));
            }
        }else{
            bool tony=cameoKind=="tony";
            float w=tony?64:58,h=w*(tony?512f/365:256f/241);
            float x=tony?-40+(75+40)*reveal:453+40-(453+40-365)*reveal;
            float walking=age<entry?1-Smooth((age-entry+.24f)/.24f):Smooth((age-leave)/.2f),phase=age*Mathf.PI*6.6f;
            float floor=tony?221:202,foot=tony?1:.985f;
            Draw("dot",Sx+x*Sk,Sy+floor*Sk,w*.56f*Sk,3.2f*Sk,Hex("203913",.15f),CameoClip);
            var o=new Vector2(x,floor-Mathf.Abs(Mathf.Sin(phase))*.7f*walking);
            float lean=(tony?.018f:-.02f)*Mathf.Sin(age*2)*(1-walking);var anchor=new Vector2(w/2,h*foot);
            float[] pivots=tony?new[]{.46f,.80f}:new[]{.37f,.63f};
            for(int i=0;i<2;i++)Part(cameoKind+"_leg"+i,w,h,o,1,lean,anchor,new Vector2(pivots[i]*w,.77f*h),Mathf.Sin(phase+i*Mathf.PI)*.34f*walking);
            Part(cameoKind+"_body",w,h,o,1,lean,anchor,Vector2.zero,0);
        }
        return true;
    }

    public void Frame(float now){
        cursor=plateCursor=textCursor=order=0;
        if(backClouds==null)SkySetup();
        float dt=last<0?0:Mathf.Clamp(now-last,0,.08f);last=now;
        // Show at least the 390 design width; extra room goes to the sides or above and below.
        cam.orthographicSize=Mathf.Max(Height/2,Width/2f/cam.aspect);
        float viewW=cam.orthographicSize*cam.aspect*2,viewH=cam.orthographicSize*2;
        if(held!=0&&!Input.GetMouseButton(0)){releaseFrom=Pushed(held,now,held==1?.065f:.045f,1);releasedKey=held;releaseAt=now;held=0;}
        float elapsed=now-started;
        float first=fast?1.19f:1.81f;
        while(Rolling&&stops<3&&elapsed>=first+stops*.305f)Tone(++stops);
        if(Rolling&&stops==3)Pay(now);
        float age=now-finished;
        bool showWin=win>0&&age<2.4f;
        // Web prize state: lines, halos, beat and the lifted velvet last until winCalm (250 + 1620 ms).
        bool prize=!Rolling&&win>0&&age<1.87f;

        // Garden lawn (cover), sky band, horizon art, living sky, park foreground, shrubs.
        float gw=Mathf.Max(475,viewW,viewH*941f/1672),gh=gw*1672/941;
        Draw("garden",195,422,gw,gh);
        var sky=spots["sky_grad"];
        Draw("sky_grad",195,sky.y+sky.height/2,Mathf.Max(sky.width,viewW+4),sky.height);
        Draw("sky",195,37.65f,520,292.7f);
        Sky(now,dt);
        Draw("skyline",195,37.65f,520,292.7f);
        Shrubs();
        if(Forest(Rolling||prize,dt))Shrubs();

        // King Rico: breathing 3.4 s loop from the top edge, mood poses, jump on wins.
        float cycle=now%10.2f;
        string pose=Rolling?"look":age<1.3f?(win>0?"happy":"sad"):cycle<.14f?"wink":cycle%3.4f<.13f?"blink":"master";
        float breathe=.5f-.5f*Mathf.Cos(now*2*Mathf.PI/3.4f);
        float jump=showWin&&age<.55f?Mathf.Sin(age/.55f*Mathf.PI)*14:0;
        float kw=203.48f*(1+.0087f*breathe),kh=204.34f*(1+.013f*breathe);
        Draw(pose,193.71f,44.76f-2.15f*breathe-jump+kh/2,kw,kh);

        // HUD row: wallet grows with its value (min 130 CSS px), gear, Park and reward buttons.
        string wallet=Money(coins,false);
        const float hud=1.25f*.8609f;
        float textW=TextWidth(wallet,19*hud);
        float plateW=Mathf.Max(130*hud,(2+33+8+2)*hud+textW);
        var wp=spots["wallet"];float pad=(wp.width-130*hud)/2;
        Draw("wallet",6.89f-pad+(plateW+2*pad)/2,wp.y+wp.height/2,plateW+2*pad,wp.height);
        Draw("coin",6.89f+3*hud+14.25f*hud,25.78f+2*hud+14.25f*hud,28.5f*hud,28.5f*hud);
        Text(wallet,6.89f+(2+33)*hud+(plateW-(2+33+8+2)*hud)/2,25.78f+16.25f*hud,19*hud,Hex("662c2c"));
        Put("menu");Put("park");Put("ad");
        if(turbo){Plate(PillLook,367,68,24,15);Styled("x2",367,68,12,Hex("fff9e4"),Color.clear,0,Hex("340a63"),1.2f);}

        // Reels: paper, symbols, velvet shade with the light sweep, drum shade, rods, gold seals.
        var window=new Vector4(-1000,ReelTop,1000,ReelBottom);
        Draw("solid",195,ReelTop+(ReelBottom-ReelTop)/2,Mathf.Max(394,viewW+4),ReelBottom-ReelTop,Hex("fff9ec"));
        bool lit=!Rolling&&age<1.87f&&lines!=0;
        // parkReelWin / fcBeat: .58 s ease-in-out between the 0% and 50% keyframes.
        float beatT=(age%.58f)/.58f,beatTri=beatT<.5f?beatT*2:2-beatT*2,beat=beatTri*beatTri*(3-2*beatTri);
        for(int col=0;col<3;col++){
            float x=CellX[col]+CellW/2;
            Reel(col,elapsed*1000,out float travel,out float speed,out int count);
            float p=Rolling?travel/128:0;
            if(!Rolling)speed=0;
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
                    var fx=spots["winfx0"];float fs=.96f+.04f*beat,fo=.75f+.25f*beat;
                    float hy=CellY0+CellH/2+RowPitch*row-(row==2?.25f:2);
                    // Five baked frames of the shadow keyframes; the next frame fades in over the current one.
                    int f0=Mathf.Min(3,Mathf.FloorToInt(beat*4));float ff=beat*4-f0;
                    Draw("winfx"+f0,x,hy,fx.width*fs,fx.height*fs,new Color(1,1,1,fo));
                    Draw("winfx"+(f0+1),x,hy,fx.width*fs,fx.height*fs,new Color(1,1,1,fo*ff));
                }
                var sp=spots["sym"+index];
                float zoom=hit?1+.09f*beat:1;
                float cx=(sp.x+sp.width/2-CellW/2)*zoom,cy=(sp.y+sp.height/2-CellH/2)*zoom;
                float sw=sp.width*zoom,sh=sp.height*zoom;
                if(blur>0){
                    // Baked copies at blur 4 (n) and 8 (m): the lower level opaque, the next one faded in.
                    string lo=blur<4?"s":"n",hi=blur<4?"n":"m";
                    float wt=blur<4?blur/4:Mathf.Min(1,(blur-4)/4);
                    float pw=lo=="s"?0:BlurPadX*2,ph=lo=="s"?0:BlurPadY*2;
                    Draw(lo+index,x+cx,y+cy,sw+pw,sh+ph,Color.white,window);
                    Draw(hi+index,x+cx,y+cy,sw+BlurPadX*2,sh+BlurPadY*2,new Color(1,1,1,wt),window);
                    continue;
                }
                // .park-reel-cell[data-dimmed] > [data-sym]: brightness(.64) saturate(.78) while the prize shows.
                Draw("s"+index,x+cx,y+cy,sw,sh,Color.white,window,0,false,false,null,lit&&!hit?new Vector2(.64f,.78f):(Vector2?)null);
            }
        }
        // Paylines (data-payline 0..7) fade in over .4 s above the symbols.
        if(lit){
            float la=1-Mathf.Pow(1-Mathf.Clamp01(age/.4f),2);
            for(int i=0;i<8;i++){
                int k=board[paths[i,0]];
                if(k!=board[paths[i,1]]||k!=board[paths[i,2]]||(lines&(1<<paths[i,0]))==0)continue;
                string key=i<3?"line_h":i<5?"line_d":"line_v";var ls=spots[key];
                float lx=i<3||i==3||i==4?194.9f:LineX[i-5],ly=i<3?LineY[i]:i<5?373.98f:374.23f;
                Draw(key,lx,ly,ls.width,ls.height,new Color(1,1,1,la),null,i<3?0:i==3?44.05f:i==4?-44.05f:90);
            }
        }
        // Light mask: idle reels sit under lilac velvet; touch, spin and prizes sweep it off upward in 0.2 s.
        bool on=Rolling||prize||held==1;
        if(!on)lightOn=-10;else if(lightOn<0)lightOn=now;
        float light=on?1-Mathf.Pow(1-Mathf.Clamp01((now-lightOn)/.2f),3):0;
        if(light<1)for(int col=0;col<3;col++){
            float left=-4.05f+col*ColPitch;
            Draw("velvet",left+132.69f/2,ReelTop-2*383.84f*light+383.84f*1.5f,132.69f,383.84f*3,null,window);
        }
        Put("reel_shade");
        foreach(float dx in new[]{128.65f,261.35f})Draw("divider",dx,ReelTop+383.84f/2,5.1f,383.84f);
        var bt=spots["bar_top"];var bb=spots["bar_bot"];
        float barW=Mathf.Max(bt.width,viewW+8);
        Draw("bar_top",195,bt.y+bt.height/2,barW,bt.height);
        Draw("bar_bot",195,bb.y+bb.height/2,barW,bb.height);

        // Spin key: gold base, purple side clipped as the cap sinks 33 px, cap with its value, Good Luck bar.
        float spin=Pushed(1,now,.065f,.16f);
        float face=33*SpinK*spin,edgeTop=SpinY-6*SpinK;
        // Active (held or running): lit value, cap light and side veil open as a circle up to 190 px in 420 ms.
        bool active=Rolling||held==1;
        if(active&&activeAt<0){activeAt=now;}
        if(!active&&activeAt>=0){idleFrom=Reveal(now);idleAt=now;activeAt=-10;}
        float reveal=Reveal(now)*190*SpinK;
        float cx0=SpinX+138.5f*SpinK;
        Put("spin_base");
        Put("spin_edge",0,0,1,new Vector4(-1000,edgeTop+125*SpinK*spin,1000,2000));
        if(reveal>0)Put("side_wash",0,0,1,new Vector4(-1000,edgeTop+125*SpinK*spin,1000,2000),new Vector3(cx0,edgeTop+71.5f*SpinK,reveal));
        Put("spin_face",0,face);
        if(reveal>0)Put("spin_wash",0,face,1,null,new Vector3(cx0,edgeTop+face+53.5f*SpinK,reveal));
        Put("label"+stake,0,face,Rolling?.6f:1);
        if(reveal>0)Put("lit"+stake,0,face,Rolling?.6f:1,null,new Vector3(cx0,edgeTop+face+49.5f*SpinK,reveal));
        // Rim flash when a spin starts: full for 48 ms, gone at 100 ms.
        float flash=(now-started)/.1f;
        if(flash>=0&&flash<1)Put("spin_rim",0,face,flash<.48f?1:1-(flash-.48f)/.52f);
        Put("luck_track");
        float fill=Mathf.Clamp01(meter/20f);
        if(fill>0)Put("luck_fill",0,0,1,new Vector4(-1000,-1000,SpinX+(28+221*fill+4)*SpinK,2000));
        Put("luck_bolt");
        // Bet keys: base, side, cap; the cap sinks 12 px and the side keeps only its last 13 px.
        for(int s=0;s<2;s++){
            string side=s==0?"left":"right";
            float push=Pushed(s==0?2:3,now,.045f,.13f);
            Put("bet_"+side+"_base");
            Put("bet_"+side+"_edge",0,0,1,new Vector4(-1000,631.1f+88*BetK*push,1000,2000));
            Put("bet_"+side+"_face",0,12*BetK*push,free?.45f:1);
        }
        // Shield and wheel medallions with their counts.
        var cnt=spots["counter"];
        for(int d=0;d<2;d++){
            float left=d==0?16.55f:315f,cx=left+58.48f/2;
            Draw("counter",left+cnt.x+cnt.width/2,737.74f+cnt.y+cnt.height/2,cnt.width,cnt.height);
            Draw(d==0?"t5":"wheel",cx,743.8f+10.32f,20.64f,20.64f);
            string n=(d==0?shields:wheels)+"/5";
            Text(n,cx,764.4f+6.9f+.86f,16*.86f,Color.white);
            Text(n,cx,764.4f+6.9f,16*.86f,Hex("521c28"));
        }
        WinFx(now,age,dt);
        for(int i=cursor;i<pool.Count;i++)pool[i].enabled=false;
        for(int i=plateCursor;i<plates.Count;i++)plates[i].enabled=false;
        for(int i=textCursor;i<texts.Count;i++)texts[i].GetComponent<MeshRenderer>().enabled=false;
    }
}
