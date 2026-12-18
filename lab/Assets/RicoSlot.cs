using System.Collections.Generic;
using UnityEngine;

// Coordinates in portrait design pixels. Sprites are shared across spins.
public sealed partial class RicoSlot : MonoBehaviour {
    const int Width = 390, Height = 844;
    readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
    readonly List<SpriteRenderer> pool = new List<SpriteRenderer>();
    readonly List<MeshRenderer> plates=new List<MeshRenderer>();
    readonly List<TextMesh> texts=new List<TextMesh>();
    int plateCursor,textCursor,order;
    Font font;Material plateMat;Mesh quad;MaterialPropertyBlock block;
    float emScale,inkLift;
    const int FontPx=128;
    static readonly string[] art={"t8",null,"t6",null,null,"t5","t7",null,"t9",null,"t0","t11","t12","t13","t14"};
    static readonly int[] tape={0,10,2,8,12,6,0,11,5,13,14};
    readonly int[] stakes={100,250,500,1000,2500,5000,10000,25000,50000,100000,250000,500000,1000000};
    readonly int[] board={10,2,0,6,8,5,11,12,14};
    readonly int[] next=new int[9];
    int cursor,stake=3,coins=505000,win,lines,shields,wheels,meter;
    int[] receipt;
    bool free,turbo,fast;
    float minus=-1,plus=-1;
    Keys keys;
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern string RicoRound(int stake);
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern void RicoReady();
    int shown;
    float started=-10, finished=-10;
    public bool Rolling {get;private set;}
    public int Credits => coins;
    Camera cam;
    float halfWidth;
    float controlY, controlScale;
    AudioSource audioOut;
    AudioClip[] tones;
    int stops;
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
        cam=camera;keys=new Keys();
        font=Resources.Load<Font>("Baloo");
        if(!font)throw new System.Exception("Missing Baloo");
        plateMat=new Material(Resources.Load<Shader>("Plate"));block=new MaterialPropertyBlock();
        quad=new Mesh{name="Plate quad",vertices=new[]{new Vector3(-.5f,-.5f),new Vector3(.5f,-.5f),new Vector3(.5f,.5f),new Vector3(-.5f,.5f)},
            uv=new[]{new Vector2(0,0),new Vector2(1,0),new Vector2(1,1),new Vector2(0,1)},triangles=new[]{0,2,1,0,3,2}};
        // Calibrate TextMesh so `size` equals the CSS font-size in design pixels and digits sit on y.
        var probe=new GameObject("Font probe").AddComponent<TextMesh>();
        probe.font=font;probe.fontSize=FontPx;probe.anchor=TextAnchor.MiddleCenter;probe.characterSize=1;probe.text="0";
        // TextMesh bounds cover the whole line box: Baloo 2 is 1.602 em tall (hhea 1078/-524 of 1000).
        // Digit ink (-16..623) centers 0.0265 em above the box center.
        var b=probe.GetComponent<MeshRenderer>().bounds;
        float worldPerEm=b.size.y>0?b.size.y/1.602f:FontPx*.1f;
        emScale=1/worldPerEm;inkLift=-.0265f;
        Debug.Log("RICO_FONT line="+b.size.y+" em="+emScale);
        if(Application.isPlaying)Destroy(probe.gameObject);else DestroyImmediate(probe.gameObject);
        cam.orthographic=true;
        cam.orthographicSize=Height/2;
        cam.transform.position=new Vector3(195,-422,-300);
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.08f,.36f,.65f);
        cam.allowHDR=false;
        cam.allowMSAA=false;
    }
    Sprite Art(string key){
        if(sprites.TryGetValue(key,out var s))return s;
        var t=key=="solid"?Texture2D.whiteTexture:(key=="spark"||key=="danger"||key=="glow")?CueTexture(key):Resources.Load<Texture2D>(key);
        if(!t)throw new System.Exception("Missing "+key);
        return sprites[key]=Sprite.Create(t,new Rect(0,0,t.width,t.height),Vector2.one*.5f,1,0,SpriteMeshType.FullRect);
    }
    void Draw(string key,float x,float y,float w,float h,Color? tint=null){
        if(pool.Count==cursor){
            var obj=new GameObject("Layer "+cursor);
            obj.transform.SetParent(transform.parent);
            var sr=obj.AddComponent<SpriteRenderer>();
            sr.sortingOrder=cursor;
            pool.Add(sr);
        }
        var r=pool[cursor++];
        r.enabled=true;r.sortingOrder=order++;
        r.maskInteraction=SpriteMaskInteraction.None;
        var s=Art(key);
        r.sprite=s;
        r.color=tint??Color.white;
        r.transform.position=new Vector3(x,-y,0);
        r.transform.localScale=new Vector3(w/s.rect.width,h/s.rect.height,1);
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
    static Color Hex(string s){
        int v=System.Convert.ToInt32(s,16);
        return new Color((v>>16&255)/255f,(v>>8&255)/255f,(v&255)/255f);
    }
    struct Look{public Color top,mid,bot,edge,lip;public float stop,radius,border,lipH,shine,shade,mode,radial;}
    // Values follow the CSS of the web preview V-19 (ui/header.css, ui/park/*.css).
    static readonly Look BalanceLook=new Look{top=Hex("fffdef"),mid=Hex("fff0c8"),bot=Hex("f7d894"),stop=.65f,edge=Hex("f4bc38"),lip=Hex("9c5b0e"),radius=99,border=2.5f,lipH=3.75f,shine=.85f,shade=.42f};
    static readonly Look CounterLook=new Look{top=Hex("fffef4"),mid=Hex("fff0c8"),bot=Hex("f3d08a"),stop=.6f,edge=Hex("e8a72f"),lip=Hex("b9781c"),border=2,lipH=4,shine=.6f,shade=.3f,mode=1,radial=1};
    static readonly Look CoinLook=new Look{top=Hex("fff1b0"),mid=Hex("f7c64c"),bot=Hex("c98a1c"),stop=.55f,edge=Hex("8a4f0a"),lip=Hex("6b3404"),border=2,lipH=2.5f,shine=.7f,shade=.35f,mode=3,radial=1};
    static readonly Look PillLook=new Look{top=new Color(.29f,.063f,.455f,.96f),mid=new Color(.2f,.04f,.33f,.97f),bot=new Color(.125f,.024f,.22f,.98f),stop=.5f,edge=Hex("ffe074"),lip=Hex("7a3e06"),radius=99,border=2,lipH=4,shine=.48f,shade=.62f};
    static readonly Look HaloLook=new Look{mode=2};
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
    public void Tap(float x,float y,float now){
        if(Rolling||now-finished<.32f)return;
        if(y<80&&x>195+halfWidth-70*Mathf.Min(1,halfWidth/195)){turbo=!turbo;Tone(2);return;}
        if(Mathf.Abs(y-controlY)>68*controlScale)return;
        if(Mathf.Abs(x-195)>111*controlScale){
            if(free||Mathf.Abs(y-controlY)>48*controlScale)return;
            if(x<195)minus=now;else plus=now;
            stake=Mathf.Clamp(stake+(x<195?-1:1),0,stakes.Length-1);
            Tone(1);return;
        }
        if(!free&&coins<stakes[stake])return;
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
        cue=PairCue(next);fast=turbo;started=now;Rolling=true;Tone(0);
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
    public void Frame(float now){
        cursor=plateCursor=textCursor=order=0;halfWidth=422*cam.aspect;
        float width=halfWidth*2, colWidth=width/3, ui=Mathf.Min(1,width/390);
        controlScale=Mathf.Min(width/390,1.08f);
        controlY=673;
        float elapsed=now-started;
        float first=fast?1.19f:1.81f;
        float tail=cue==Cue.None?0f:1.19f*(fast?.6f:1f);
        float finish=first+.61f+tail;
        while(Rolling&&stops<3&&elapsed>=(stops==2?finish:first+stops*.305f))Tone(++stops);
        if(Rolling&&stops==3)Pay(now);
        float age=now-finished;
        Color gold=new Color(1,.69f,.13f);
        float backdrop=Mathf.Max(475,width);
        Draw("garden",195,422,backdrop,backdrop*1672/941);
        // Sky box of the web stage: gradient band, then the horizon art at 520 px wide.
        Plate(new Look{top=Hex("1978e0"),mid=Hex("3b9ef5"),bot=Hex("8ad4ff"),stop=.6f,edge=Hex("1978e0"),lip=Color.clear},195,27.5f,Mathf.Max(630,width+4),315,1,0);
        Draw("sky",195,37.8f,520,520*510f/906);
        Draw("skyline",195,37.8f,520,520*510f/906);
        float cycle=now%10.2f;
        string pose=Rolling?"look":age<1.3f?(win>0?"happy":win<0?"surprised":"sad"):cycle<.14f?"wink":cycle%3.4f<.13f?"blink":"master";
        float jump=win>0&&age<.55f?Mathf.Sin(age/.55f*Mathf.PI)*14:0;
        Draw(pose,193,148-jump+2*Mathf.Sin(now*2),203,203);
        float left=195-halfWidth,right=195+halfWidth;
        // HUD as in the web preview: wallet plate grows with the value; the gear toggles speed.
        string wallet=Money(coins,false);
        float walletSize=23.75f*ui,plateW=Mathf.Max(140*ui,TextWidth(wallet,walletSize)+62*ui);
        Plate(BalanceLook,left+7*ui+plateW/2,43.5f,plateW,35*ui);
        Draw("coin",left+28*ui,45,40*ui,40*ui);
        Text(wallet,left+50*ui+(plateW-62*ui)/2+6*ui,44,walletSize,Hex("662c2c"));
        Plate(CoinLook,right-35*ui,45,41*ui,41*ui,turbo?1:.98f);
        if(turbo){Plate(PillLook,right-22*ui,66,24*ui,15*ui);Styled("x2",right-22*ui,66,12*ui,Hex("fff9e4"),Color.clear,0,Hex("340a63"),1.2f);}
        Draw("solid",195,375,width+2,384,new Color(1,.976f,.928f));
        for(int col=0;col<3;col++){
            float x=195+(col-1)*colWidth;
            float duration=first+col*.305f;
            float u=Mathf.Clamp01((elapsed-col*.085f)/(duration-col*.085f));
            int count=(fast?32:39)+col*(fast?7:6);
            float p=count*(1-Mathf.Pow(1-u,1.55f))+.10f*Mathf.Sin(Mathf.PI*Mathf.Clamp01((u-.85f)/.15f));
            if(col==2&&tail>0){
                p-=u;
                if(elapsed>=duration){
                    float v=Mathf.Clamp01((elapsed-duration)/(tail*95/119));
                    p=count-Mathf.Pow(1-v,2);
                }
            }
            if(!Rolling)p=0;
            int whole=Mathf.FloorToInt(p);
            for(int row=-1;row<3;row++){
                int offset=row-whole;
                int index=offset>=0?board[offset*3+col]:offset>=-count&&offset<3-count?next[(offset+count)*3+col]:tape[(-offset+col*3)%tape.Length];
                string key=art[index];
                float y=247+128*(row+p-whole);
                if(y<115||y>635)continue;
                bool lit=!Rolling&&age<1.6f&&lines!=0;
                bool hit=lit&&row>=0&&(lines&(1<<(row*3+col)))!=0;
                float size=Mathf.Min(103,colWidth*.83f)*(hit?1+.06f*Mathf.Sin(age*12):1);
                var rect=Art(key).rect;
                float k=size/Mathf.Max(rect.width,rect.height);
                float top=Mathf.Max(y-k*rect.height/2,183),bottom=Mathf.Min(y+k*rect.height/2,567);
                if(top>=bottom)continue;
                if(hit){
                    float glow=Mathf.Min(1,colWidth/130)*(1+.04f*Mathf.Sin(age*7));
                    Plate(HaloLook,x,247+128*row,122*glow,124*glow,.86f+.14f*Mathf.Sin(age*7),0);
                }
                if(Rolling&&u>0&&u<.9f&&index!=0){
                    for(int j=-2;j<=2;j++){
                        Draw(key,x,y+j*7,k*rect.width,k*rect.height,new Color(1,1,1,.27f));
                        pool[cursor-1].maskInteraction=SpriteMaskInteraction.VisibleInsideMask;
                    }
                    continue;
                }
                Draw(key,x,y,k*rect.width,k*rect.height,lit&&!hit?new Color(.64f,.6f,.6f):Color.white);
                var r=pool[cursor-1];
                r.maskInteraction=SpriteMaskInteraction.VisibleInsideMask;
            }
            if(col<2)Draw("solid",x+colWidth/2,375,3,384,new Color(.5f,.28f,.13f,.45f));
        }
        if(Rolling&&stops==2&&cue!=Cue.None)DrawCue(elapsed-first-.305f,finish-elapsed,colWidth);
        if(!mask){
            mask=new GameObject("Reels clip").AddComponent<SpriteMask>();
            mask.sprite=Art("solid");
            mask.transform.position=new Vector3(195,-375,0);
        }
        mask.transform.localScale=new Vector3(width/Art("solid").rect.width,384/Art("solid").rect.height,1);
        for(int j=0;j<2;j++){
            float edge=j==0?183:567;
            for(int i=0;i<18;i++)Draw("solid",195,edge+(j==0?1:-1)*(i*2+1),width,2.1f,new Color(.34f,.14f,.06f,.26f*Mathf.Pow(1-i/18f,2)));
            Draw("solid",195,edge,width,7,gold);Draw("solid",195,edge-1,width,2,Color.white);
        }
        if(win>0&&age<2.4f){
            int cell=4;
            for(int i=0;i<8;i++){int k=board[paths[i,0]];if(rates[k]>0&&k==board[paths[i,1]]&&k==board[paths[i,2]]){cell=paths[i,1];break;}}
            float px=195+(cell%3-1)*colWidth,py=247+128*(cell/3);
            string amount="+"+Money(win,true);
            float pop=Mathf.Min(1,age*6)*(1+.08f*Mathf.Max(0,1-age*4));
            Plate(PillLook,px,py,(TextWidth(amount,32)+40)*pop,42*pop);
            Styled(amount,px,py+.5f,32*pop,Hex("fff8c8"),Hex("6b3404"),1.4f*pop,Hex("6b3404"),2.5f*pop);
        }
        float pulse=Rolling?Mathf.Max(0,1-elapsed*2):0;
        float down=Rolling?Mathf.Clamp01(elapsed*17)*Mathf.Clamp01((.25f-elapsed)*7):0;
        ui=controlScale;
        keys.Pose(controlY,ui,down,Mathf.Clamp01(1-(now-minus)*6),Mathf.Clamp01(1-(now-plus)*6),pulse);
        float labelY=controlY+(-22+13*down)*ui;
        float betSize=(stakes[stake]>=100000?40:56)*ui;
        Styled(Money(stakes[stake],false),195,labelY,betSize,free?gold:Hex("fffaf0"),Hex("3b0c70"),2.2f*ui,Hex("1a0436"),-1.8f*ui);
        for(int d=-1;d<=1;d+=2){
            float x=195+d*149*ui;
            float cx=195+d*148.5f*ui;
            Plate(CounterLook,cx,controlY+88.5f*ui,58*ui,47*ui);
            Draw(d<0?"t5":"wheel",cx,controlY+81.5f*ui,21*ui,21*ui);
            Styled((d<0?shields:wheels)+"/5",cx,controlY+98*ui,16*ui,Hex("521c28"),Color.clear,0,Color.white,1);
        }
        if(meter>0)Draw("solid",195+(meter-10)*8*ui,controlY+72*ui,meter*16*ui,4*ui,new Color(.4f,.23f,1));
        for(int i=cursor;i<pool.Count;i++)pool[i].enabled=false;
        for(int i=plateCursor;i<plates.Count;i++)plates[i].enabled=false;
        for(int i=textCursor;i<texts.Count;i++)texts[i].GetComponent<MeshRenderer>().enabled=false;
    }
    SpriteMask mask;
}
