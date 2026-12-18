using System.Collections.Generic;
using UnityEngine;

// Coordinates in portrait design pixels. Sprites are shared across spins.
public sealed class RicoSlot : MonoBehaviour {
    const int Width = 390, Height = 844;
    readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
    readonly List<SpriteRenderer> pool = new List<SpriteRenderer>();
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
        var t=key=="solid"?Texture2D.whiteTexture:Resources.Load<Texture2D>(key);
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
        r.enabled=true;
        r.maskInteraction=SpriteMaskInteraction.None;
        var s=Art(key);
        r.sprite=s;
        r.color=tint??Color.white;
        r.transform.position=new Vector3(x,-y,key.StartsWith("d")?-195:0);
        r.transform.localScale=new Vector3(w/s.rect.width,h/s.rect.height,1);
    }
    void Num(int number,float x,float y,float h,Color color){
        string str=(number/100m).ToString(number%100==0?"#,0":"#,0.00",System.Globalization.CultureInfo.InvariantCulture).Replace(',','_').Replace('.',',').Replace('_','.');
        Label(str,x,y,h,color);
    }
    void Label(string str,float x,float y,float h,Color color){
        float width=0;
        foreach(char c in str)width+=char.IsDigit(c)?.62f:.33f;
        x-=width*h/2;
        foreach(char c in str){
            float w=(char.IsDigit(c)?.62f:.33f)*h;
            Draw(c=='.'?"ddot":c==','?"dcomma":c=='/'?"dslash":"d"+c,x+w/2,y,w,h,color);
            x+=w;
        }
    }
    void Tone(int n){if(audioOut)audioOut.PlayOneShot(tones[n]);}
    public void Tap(float x,float y,float now){
        if(Rolling||now-finished<.32f)return;
        if(y<80&&x>195+halfWidth-65){turbo=!turbo;Tone(2);return;}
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
        fast=turbo;started=now;Rolling=true;Tone(0);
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
        cursor=0;halfWidth=422*cam.aspect;
        float width=halfWidth*2, colWidth=width/3, ui=Mathf.Min(1,width/390);
        controlScale=Mathf.Min(width/390,1.08f);
        controlY=673;
        float elapsed=now-started;
        float first=fast?1.19f:1.81f;
        while(Rolling&&stops<3&&elapsed>=first+stops*.305f)Tone(++stops);
        if(Rolling&&stops==3)Pay(now);
        float age=now-finished;
        Color cocoa=new Color(.36f,.14f,.105f), gold=new Color(1,.69f,.13f);
        float backdrop=Mathf.Max(475,width);
        Draw("garden",195,422,backdrop,backdrop*1672/941);
        float cycle=now%10.2f;
        string pose=Rolling?"look":age<1.3f?(win>0?"happy":win<0?"surprised":"sad"):cycle<.14f?"wink":cycle%3.4f<.13f?"blink":"master";
        float jump=win>0&&age<.55f?Mathf.Sin(age/.55f*Mathf.PI)*14:0;
        Draw(pose,193,148-jump+2*Mathf.Sin(now*2),203,203);
        float left=195-halfWidth,right=195+halfWidth;
        Draw("prize",left+78*ui,43,146*ui,40*ui);
        Draw("t6",left+25*ui,43,30*ui,30*ui);
        Num(coins,left+90*ui,43,(coins>=10000000?15:21)*ui,cocoa);
        Draw("prize",right-36*ui,43,57*ui,37*ui);
        Label(turbo?"2":"1",right-36*ui,43,21*ui,cocoa);
        if(win!=0&&age<2){
            Draw("prize",195,162,206*ui,46);
            Num(win,195,162,29,cocoa);
        }
        Draw("solid",195,375,width+2,384,new Color(1,.976f,.928f));
        for(int col=0;col<3;col++){
            float x=195+(col-1)*colWidth;
            float duration=first+col*.305f;
            float u=Mathf.Clamp01((elapsed-col*.085f)/(duration-col*.085f));
            int count=(fast?32:39)+col*(fast?7:6);
            float p=count*(1-Mathf.Pow(1-u,1.55f))+.10f*Mathf.Sin(Mathf.PI*Mathf.Clamp01((u-.85f)/.15f));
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
                if(hit)Draw("solid",x,247+128*row,colWidth,128,new Color(1,.74f,.18f,.32f));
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
        float pulse=Rolling?Mathf.Max(0,1-elapsed*2):0;
        float down=Rolling?Mathf.Clamp01(elapsed*17)*Mathf.Clamp01((.25f-elapsed)*7):0;
        ui=controlScale;
        keys.Pose(controlY,ui,down,Mathf.Clamp01(1-(now-minus)*6),Mathf.Clamp01(1-(now-plus)*6),pulse);
        float labelY=controlY+(-22+13*down)*ui;
        float font=(stakes[stake]>=100000?35:46)*ui;
        Num(stakes[stake],195,labelY+3*ui,font,new Color(.28f,.055f,.44f));
        Num(stakes[stake],195,labelY,font,free?gold:Color.white);
        for(int d=-1;d<=1;d+=2){
            float x=195+d*149*ui;
            Draw("prize",x,controlY+88*ui,67*ui,48*ui);
            Draw(d<0?"t5":"t11",x,controlY+80*ui,20*ui,20*ui);
            Label((d<0?shields:wheels)+"/5",x,controlY+97*ui,13*ui,cocoa);
        }
        if(meter>0)Draw("solid",195+(meter-10)*8*ui,controlY+72*ui,meter*16*ui,4*ui,new Color(.4f,.23f,1));
        for(int i=cursor;i<pool.Count;i++)pool[i].enabled=false;
    }
    SpriteMask mask;
}
