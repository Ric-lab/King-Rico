using UnityEngine;

// King Rico V2 in Unity, laid out exactly as the web preview V-23 at 390 x 844 design pixels.
// This component owns the round (bet, balance, spin, payout) and the input, and paints each frame
// through its parts in the web stacking order: sky, HUD top, reels, keys, prize effects.
// Lives on the camera of Scenes/Main.unity; the parts are its children.
public sealed class RicoGame : MonoBehaviour {
    [SerializeField] RicoArt art;
    [SerializeField] RicoSky sky;
    [SerializeField] RicoHud hud;
    [SerializeField] RicoReels reels;
    [SerializeField] RicoWinFx winFx;

    internal RicoPainter Painter{get;private set;}
    // Round state read by the parts.
    internal readonly int[] board={10,2,0,6,8,5,11,12,14};
    internal readonly int[] next=new int[9];
    internal int stake=3,coins=505000,win,lines,shields,wheels,meter;
    internal bool free,turbo,fast;
    internal float started=-10,finished=-10;
    int[] receipt;
    int stops,shown;
    float last=-1;
    Camera cam;
    AudioSource audioOut;
    AudioClip[] tones;

    public bool Rolling{get;private set;}
    internal int HudHeld=>hud.Held;
    public bool Wired=>art&&sky&&hud&&reels&&winFx;
    public int Credits=>coins;
    public string Cameo=>sky.Cameo;
    public float CameoAge=>sky.CameoAge;

    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern string RicoRound(int stake);
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern void RicoReady();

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
        Painter=new RicoPainter(art,new GameObject("Layers").transform);
        sky.Bind(this);hud.Bind(this);reels.Bind(this);winFx.Bind(this);
    }
    internal void Tone(int n){if(audioOut)audioOut.PlayOneShot(tones[n]);}

    // ---- input ----
    static bool Inside(float x,float y,float l,float t,float w,float h)=>x>=l&&x<=l+w&&y>=t&&y<=t+h;
    // A touch at (x, y) design pixels.
    public void Tap(float x,float y,float now){
        if(Rolling||now-finished<.32f)return;
        if((x-355)*(x-355)+(y-45.2f)*(y-45.2f)<26*26){turbo=!turbo;Tone(2);return;}
        bool minus=Inside(x,y,12.25f,631.1f,77.4f,93.4f),plus=Inside(x,y,300.35f,631.1f,77.4f,93.4f);
        if(minus||plus){
            if(free)return;
            hud.Press(minus?2:3,now);
            stake=Mathf.Clamp(stake+(minus?-1:1),0,RicoRules.Stakes.Length-1);
            Tone(1);return;
        }
        if(!Inside(x,y,RicoLayout.SpinX,601.43f,238.22f,147))return;
        if(!free&&coins<RicoRules.Stakes[stake])return;
        hud.Press(1,now);
#if UNITY_WEBGL && !UNITY_EDITOR
        string data=RicoRound(RicoRules.Stakes[stake]);
        if(string.IsNullOrEmpty(data))return;
        receipt=System.Array.ConvertAll<string,int>(data.Split(','),int.Parse);
        Spin(receipt,now);
#else
        var grid=new int[9];for(int i=0;i<9;i++)grid[i]=RicoRules.Tape[Random.Range(0,RicoRules.Tape.Length)];
        Spin(grid,now);
#endif
    }
    // Starts a spin that stops on `target` (9 cells; the v9 receipt carries the settlement after them).
    public void Spin(int[] target,float now){
        if(Rolling)return;
        coins-=receipt==null?RicoRules.Stakes[stake]:receipt[9];win=lines=stops=0;
        System.Array.Copy(target,next,9);
        fast=turbo;started=now;Rolling=true;Tone(0);
        reels.Lift(now);
    }
    void Pay(float now){
        Rolling=false;finished=now;next.CopyTo(board,0);
        win=RicoRules.Evaluate(board,RicoRules.Stakes[stake],out lines);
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
        Painter.Begin();
        float dt=last<0?0:Mathf.Clamp(now-last,0,.08f);last=now;
        // Show at least the 390 design width; extra room goes to the sides or above and below.
        cam.orthographicSize=Mathf.Max(RicoLayout.Height/2,RicoLayout.Width/2f/cam.aspect);
        float viewW=cam.orthographicSize*cam.aspect*2,viewH=cam.orthographicSize*2;
        hud.ReleaseIfUp(now);
        float elapsed=now-started;
        float first=fast?1.19f:1.81f;
        while(Rolling&&stops<3&&elapsed>=first+stops*.305f)Tone(++stops);
        if(Rolling&&stops==3)Pay(now);
        float age=now-finished;
        bool showWin=win>0&&age<2.4f;
        // Web prize state: lines, halos, beat and the lifted velvet last until winCalm (250 + 1620 ms).
        bool prize=!Rolling&&win>0&&age<1.87f;

        sky.Paint(now,dt,Rolling||prize,viewW,viewH);
        hud.PaintTop(now,age,showWin);
        reels.Paint(now,elapsed,age,prize,viewW);
        hud.PaintKeys(now);
        winFx.Paint(now,age,dt);
        Painter.End();
    }
}
