using System.Collections.Generic;
using UnityEngine;

// Coordinates in portrait design pixels. Sprites are shared across spins.
public sealed class RicoSlot : MonoBehaviour {
    const int Width = 390, Height = 844;
    readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
    readonly List<SpriteRenderer> pool = new List<SpriteRenderer>();
    readonly string[] symbols = {"t0","t6","t8","t7","t9"};
    readonly int[] values = {4,8,12,25,50};
    readonly int[] stakes = {5,10,25,50,100};
    readonly int[] board = {0,2,3,1,4,2,2,0,1};
    readonly int[] next = new int[9];
    int cursor, stake=1, coins=5000, win, lines;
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
        cam=camera;
        cam.orthographic=true;
        cam.orthographicSize=Height/2;
        cam.transform.position=new Vector3(195,-422,-10);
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
        r.transform.position=new Vector3(x,-y,0);
        r.transform.localScale=new Vector3(w/s.rect.width,h/s.rect.height,1);
    }
    void Num(int number,float x,float y,float h,Color color){
        string str=number.ToString("#,0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.');
        float width=0;
        foreach(char c in str) width+=c=='.'?h*.25f:h*.58f;
        x-=width/2;
        foreach(char c in str){
            float w=c=='.'?h*.25f:h*.58f;
            Draw("d"+c,x+w/2,y,w,h,color);
            x+=w;
        }
    }
    void Tone(int n){if(audioOut)audioOut.PlayOneShot(tones[n]);}
    public void Tap(float x,float y,float now){
        if(Rolling||now-finished<.45f||Mathf.Abs(y-controlY)>79*controlScale)return;
        if(Mathf.Abs(x-195)>110*controlScale){
            stake=Mathf.Clamp(stake+(x<195?-1:1),0,stakes.Length-1);
            Tone(1);return;
        }
        if(coins<stakes[stake])return;
        int[] target=new int[9];
        for(int i=0;i<9;i++)target[i]=Random.Range(0,symbols.Length);
        Spin(target,now);
    }
    public void Spin(int[] target,float now){
        if(Rolling)return;
        coins-=stakes[stake]; win=lines=stops=0;
        target.CopyTo(next,0);
        started=now;Rolling=true;Tone(0);
    }
    static readonly int[,] paths={{0,1,2},{3,4,5},{6,7,8},{0,4,8},{6,4,2}};
    void Pay(float now){
        Rolling=false;finished=now;next.CopyTo(board,0);
        int tenths=0;
        for(int i=0;i<5;i++){
            int k=board[paths[i,0]];
            if(k!=board[paths[i,1]]||k!=board[paths[i,2]])continue;
            tenths+=stakes[stake]*values[k];
            for(int j=0;j<3;j++)lines|=1<<paths[i,j];
        }
        win=Mathf.RoundToInt(tenths/10f);
        coins+=win;if(win>0)Tone(4);
    }
    void Update(){
        if(Input.GetMouseButtonDown(0)){
            var p=cam.ScreenToWorldPoint(Input.mousePosition);
            Tap(p.x,-p.y,Time.time);
        }
        Frame(Time.time);
    }
    public void Frame(float now){
        cursor=0;halfWidth=422*cam.aspect;
        float width=halfWidth*2, colWidth=width/3, ui=Mathf.Min(1,width/390);
        controlScale=Mathf.Min(width/390,1.15f);
        controlY=724+(controlScale-1)*18;
        float elapsed=now-started;
        while(Rolling&&stops<3&&elapsed>=1.05f+stops*.27f)Tone(++stops);
        if(Rolling&&stops==3)Pay(now);
        float age=now-finished;
        Color cocoa=new Color(.35f,.12f,.09f), gold=new Color(1,.69f,.13f);
        float backdrop=Mathf.Max(475,width);
        Draw("garden",195,422,backdrop,backdrop*1672/941);
        string pose=Rolling?"look":age<1.3f?(win>0?"cheer":"sad"):now%10<.14f?"wink":now%3.4f<.13f?"blink":"master";
        float jump=win>0&&age<.55f?Mathf.Sin(age/.55f*Mathf.PI)*14:0;
        Draw(pose,195,168-jump,249,249);
        Draw("prize",195-halfWidth+84*ui,38,152*ui,46*ui);
        Draw("t6",195-halfWidth+31*ui,38,33*ui,33*ui);
        Num(coins,195-halfWidth+99*ui,38,27*ui,cocoa);
        Draw("prize",195,190,196*ui,62*ui);
        if(win>0)Num(win,195,190,39*ui,cocoa);
        Draw("solid",195,423,width+2,408,new Color(1,.965f,.891f));
        for(int col=0;col<3;col++){
            float x=195+(col-1)*colWidth;
            float duration=1.05f+col*.27f;
            float u=Mathf.Clamp01((elapsed-col*.06f)/(duration-col*.06f));
            int count=10+col*2;
            float p=count*(1-Mathf.Pow(1-u,1.55f))+.075f*Mathf.Sin(Mathf.PI*Mathf.Clamp01((u-.83f)/.17f));
            if(!Rolling)p=0;
            int whole=Mathf.FloorToInt(p);
            for(int row=-1;row<3;row++){
                int offset=row-whole;
                int index=offset>=0?board[offset*3+col]:offset>=-count&&offset<3-count?next[(offset+count)*3+col]:(-offset+col*3)%5;
                string key=symbols[index];
                float y=287+136*(row+p-whole);
                if(y<149||y>695)continue;
                bool lit=!Rolling&&age<1.6f&&lines!=0;
                bool hit=lit&&row>=0&&(lines&(1<<(row*3+col)))!=0;
                float size=Mathf.Min(114,colWidth*.87f)*(hit?1+.06f*Mathf.Sin(age*12):1);
                var rect=Art(key).rect;
                float k=size/Mathf.Max(rect.width,rect.height);
                float top=Mathf.Max(y-k*rect.height/2,219),bottom=Mathf.Min(y+k*rect.height/2,627);
                if(top>=bottom)continue;
                if(hit)Draw("solid",x,287+136*row,colWidth,136,new Color(1,.74f,.18f,.32f));
                Draw(key,x,y,k*rect.width,k*rect.height,lit&&!hit?new Color(.64f,.6f,.6f):Color.white);
                var r=pool[cursor-1];
                r.maskInteraction=SpriteMaskInteraction.VisibleInsideMask;
            }
            if(col<2)Draw("solid",x+colWidth/2,423,2,408,new Color(.5f,.28f,.13f,.45f));
        }
        if(!mask){
            mask=new GameObject("Reels clip").AddComponent<SpriteMask>();
            mask.sprite=Art("solid");
            mask.transform.position=new Vector3(195,-423,0);
        }
        mask.transform.localScale=new Vector3(width/Art("solid").rect.width,408/Art("solid").rect.height,1);
        for(int j=0;j<2;j++){
            float edge=j==0?219:627;
            for(int i=0;i<18;i++)Draw("solid",195,edge+(j==0?1:-1)*(i*2+1),width,2.1f,new Color(.34f,.14f,.06f,.42f*Mathf.Pow(1-i/18f,2)));
            Draw("solid",195,edge,width,7,gold);Draw("solid",195,edge-1,width,2,Color.white);
        }
        // Anchor every key and hit target to the same control group.
        ui=controlScale;
        float press=Rolling?8:0;
        Draw("spin-base-aaa-v1",195,controlY+(737-724)*ui,223*ui,135*ui);
        Draw("spin-king-side-purple-v2",195,controlY+(720-724)*ui+press/2,211*ui,114*ui-press);
        Draw("spin-king-cap-purple-v1",195,controlY+(710-724)*ui+press,211*ui,86*ui);
        Draw("spin-cap-gloss-aaa-v1",195,controlY+(710-724)*ui+press,211*ui,86*ui);
        Num(stakes[stake],195,controlY+(712-724)*ui+press,51*ui,new Color(.27f,.05f,.46f));
        Num(stakes[stake],195,controlY+(709-724)*ui+press,51*ui,Color.white);
        for(int dir=-1;dir<=1;dir+=2){
            string prefix="bet-key-"+(dir<0?"left":"right")+"-";
            float x=195+dir*152*ui;
            Draw(prefix+"base-v4",x,controlY+(733-724)*ui,69*ui,82*ui);
            Draw(prefix+"side-v4",x,controlY+(727-724)*ui,66*ui,76*ui);
            Draw(prefix+"cap-v4",x,controlY+(720-724)*ui,66*ui,64*ui);
            Draw(dir<0?"d-":"d+",x+dir*3*ui,controlY+(720-724)*ui,24*ui,40*ui,new Color(.04f,.29f,.5f));
        }
        for(int i=cursor;i<pool.Count;i++)pool[i].enabled=false;
    }
    SpriteMask mask;
}
