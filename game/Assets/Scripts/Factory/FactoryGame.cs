using System.Collections.Generic;
using System.Runtime.InteropServices;
using KingRico.Procedural;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    // The playable coin factory. Each stage is a staircase of machine modules (built in Blender, game/Art/factory.py)
    // that comes down toward the camera: the cannon fires, the coin goes through every machine and ends in the
    // treasure chest. No free physics: every coin follows its stage's scripted route, and money is paid on
    // contact, when a coin thrown by a machine touches the next module (or the chest), with a "+$" right there.
    // Machine levels belong to the stage; VALOR (coin value) and AUTO (fire rate) stay. Fictional coins only.
    public class FactoryGame : MonoBehaviour {
        [Header("Set by FactoryBuild")]
        public Transform factory;
        public Camera cam;
        public GameObject coinModel,royalCannon,oreConveyor;
        public GameObject[] cannonOres;
        public bool inspectCannon,inspectConveyor;
        bool cannonMode;
        public GameObject[] cleanSilver;
        public GameObject[] goods;   // RawOre, CleanOre, Bar, Piece0-3 for the piece line (?linha=1)
        public Shader toy,glow;
        public TMP_FontAsset font;
        public Material textHud,textLabel,textPop,textPlain;

#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void FabricaReady();
        [DllImport("__Internal")] static extern void FabricaVibrate(string pattern);
#else
        static void FabricaReady(){}
        static void FabricaVibrate(string pattern){}
#endif

        // ---------- State and economy ----------
        [System.Serializable] class State{public double money,stageEarned,total;public int stage=1,value=1,rapid;public int[] lv=new int[6];public long saved;}
        State s=new();
        const string SaveKey="kr.fabrica.v2",OldKey="kr.fabrica.v1";
        bool dirty,hudDirty=true;float saveTimer;

        const int RapidMax=12;
        static double Price(double basePrice,double growth,int level)=>System.Math.Round(basePrice*System.Math.Pow(growth,level));
        static readonly double[] MachineBase={8,20,35,55,80};
        // Later stages pay more per coin and their machines cost more.
        double StageMul=>System.Math.Pow(2,s.stage-1);
        double StageCost=>System.Math.Pow(2.4,s.stage-1);
        double MachinePrice(int j)=>System.Math.Round(Price(MachineBase[Mathf.Clamp(stage.machines-j,0,MachineBase.Length-1)],1.6,s.lv[j])*StageCost);
        double ValorPrice=>Price(50,1.75,s.value-1);
        double RapidPrice=>Price(75,1.7,s.rapid);
        // The cannon only fires when touched until AUTO is bought (dono, 20/12: "ta clicando sozinho").
        float Rate=>s.rapid==0?0:.6f+.35f*(s.rapid-1);
        double CoinValue=>s.value*StageMul;
        // Money one AUTO coin brings: the chest plus every machine it touches on the way.
        double PerCoin{get{double k=1;for(int j=1;j<=stage.machines&&j<s.lv.Length;j++)k+=s.lv[j];return CoinValue*k;}}
        // Away earnings (GPT, #31): 25% of the AUTO income, at most 2 hours away, only once AUTO is bought.
        const double AwayShare=.25,AwayMaxSeconds=7200,AwayMinSeconds=60;
        double awaySeconds,awayGain;
        static long Now=>System.DateTimeOffset.UtcNow.ToUnixTimeSeconds();
        static double Goal(int stage)=>System.Math.Round(120*System.Math.Pow(2.4,stage-1));

        // ---------- Stages, modules and the route ----------
        class Module{
            public Transform root;public string kind;public int index;public Vector3 rest;public float depth;
            public readonly List<(Transform t,Vector3 rest)> cleats=new(),rollers=new(),pushers=new(),barrel=new();
            public Vector3 flow,flowLocal;public float cleatMin,cleatMax;
            public Transform skin;public Label label;
        }
        class Pt{public Vector3 p;public char mode;public int pay;public bool chest;public Vector3 side;public float jitter;public int module;}
        class Stage{public Transform root;public Module[] mods;public Pt[] route;public Vector3 camTarget;public int machines;public Transform chestGlowAt;
            public Transform[] pile=new Transform[0];public Vector3[] pileScale,pileRest;public float[] pileAge;public Renderer[] pileR;public int pileShown;}
        readonly List<Stage> stages=new();
        Stage stage;
        Vector3 camDir;float camDist;Vector3 camFrom,camTo;float camT=1;

        FactorySound snd;
        FactoryHud hud;
        Vector3 fireDir;float recoil;
        Transform flash,chestGlow;MaterialPropertyBlock mpb;float chestPulse;
        Material coinMat,starMat,edgeMat,trailMat,sparkMat,flashMat,pillOn,pillOff,pillGold,pillEdge,glowMat;
        const float G=16f;
        public const float CamDistance=38;

        void Start(){
            Application.targetFrameRate=60;
            // Page options: ?novo=1 starts a fresh factory; ?ritmo=N runs the clock N times faster (for tests).
            var url=Application.absoluteURL??"";
            var rm=System.Text.RegularExpressions.Regex.Match(url,@"ritmo=(\d+)");
            if(rm.Success)Time.timeScale=Mathf.Clamp(int.Parse(rm.Groups[1].Value),1,20);
            bool belt=inspectConveyor||url.Contains("esteira=1");
            cannonMode=belt||inspectCannon||url.Contains("spawner=1");
            if(cannonMode){
                gameObject.AddComponent<RoyalCannon>().Begin(this,inspectCannon||url.Contains("close=1"),belt);
                enabled=false;FabricaReady();return;
            }
            // ?linha=1 opens the pilot piece line instead (LineGame); the coin factory and its save stay untouched.
            var line=factory.Find("Line");
            if(url.Contains("linha=1")&&line!=null&&goods!=null&&goods.Length==7){
                if(url.Contains("novo=1"))PlayerPrefs.DeleteKey(LineGame.SaveKey);
                foreach(Transform t in factory)if(t.name.StartsWith("Stage"))t.gameObject.SetActive(false);
                gameObject.AddComponent<LineGame>().Begin(this,line);
                enabled=false;FabricaReady();return;
            }
            if(url.Contains("novo=1")){PlayerPrefs.DeleteKey(SaveKey);PlayerPrefs.DeleteKey(OldKey);}
            if(line!=null)line.gameObject.SetActive(false);
            Load();
            // ?fora=N pretends the player left N minutes ago (for tests).
            var fm=System.Text.RegularExpressions.Regex.Match(url,@"fora=(\d+)");
            if(fm.Success&&s.saved>0)s.saved-=long.Parse(fm.Groups[1].Value)*60;
            awaySeconds=s.saved>0?System.Math.Min(System.Math.Max(0,Now-s.saved),AwayMaxSeconds):0;

            mpb=new MaterialPropertyBlock();
            coinMat=Make("KR_Coin",toy);starMat=Make("KR_CoinStar",toy);edgeMat=Make("KR_CoinEdge",toy);
            trailMat=Glow(glow,Hex("ffb020",1.4f),3,1.5f);sparkMat=Glow(glow,Hex("ffe9a0",3f),2,4f);flashMat=Glow(glow,Hex("ffd27a",2.5f),0,2.5f);
            glowMat=Glow(glow,Hex("ffd24a",.4f),0,3f);
            pillOn=Flat("Pill",toy,Hex("3fd250"),Hex("0d4a14",.25f));pillOff=Flat("Pill Off",toy,Hex("fff3dc"),Hex("3a2a10",.05f));
            pillGold=Flat("Pill Gold",toy,Hex("ffc23a"),Hex("4a2a00",.3f));pillEdge=Flat("Pill Edge",toy,Hex("e0a526"),Hex("3a2000",.2f));

            camDir=-cam.transform.forward;camDist=CamDistance;
            foreach(Transform t in factory)if(t.name.StartsWith("Stage"))stages.Add(ReadStage(t));
            stages.Sort((a,b)=>string.CompareOrdinal(a.root.name,b.root.name));
            Debug.Log("KR_FABRICA stages="+stages.Count+" routes="+string.Join(",",stages.ConvertAll(x=>x.route.Length+"/"+x.mods.Length)));

            snd=gameObject.AddComponent<FactorySound>();
            if(EventSystem.current==null){var es=new GameObject("EventSystem");es.AddComponent<EventSystem>();es.AddComponent<StandaloneInputModule>();}
            hud=new FactoryHud(cam,font,textHud,textPlain);
            hud.dropButton.onPress=()=>{if(ManualFire())Vibrate("8");};
            hud.valorButton.onPress=()=>BuyValor();
            hud.rapidButton.onPress=()=>BuyRapid();
            hud.shakeButton.onPress=()=>Shake();

            flash=Quad("Muzzle Flash",Vector3.zero,1.2f,flashMat).transform;flash.gameObject.SetActive(false);
            chestGlow=Quad("Chest Glow",Vector3.zero,2.8f,glowMat).transform;
            foreach(var st in stages)st.root.gameObject.SetActive(false);
            Enter(Layout(s.stage),true);
            RefreshHud();
            FabricaReady();
        }
        int Layout(int stageNumber)=>stages.Count==0?0:(stageNumber-1)%stages.Count;
        static Transform Find(Transform root,string suffix){foreach(var t in root.GetComponentsInChildren<Transform>(true))if(Clean(t.name).EndsWith(suffix))return t;return null;}

        // Reads one stage from the model: modules (S<k>_M<j>_<kind>) and route markers (S<k>_P<ii>_<mode>_<pay>).
        // The stage root is moved onto the park's centre; Blender models the stages side by side.
        Stage ReadStage(Transform root){
            var st=new Stage{root=root};
            var cam0=Find(root,"_Cam");
            root.localPosition=Vector3.zero;
            var mods=new List<Module>();var pts=new List<(int i,Pt p)>();
            foreach(var t in root.GetComponentsInChildren<Transform>(true)){
                var n=Clean(t.name);var parts=n.Split('_');
                if(parts.Length==3&&parts[1].StartsWith("M")&&t.parent==root&&int.TryParse(parts[1].Substring(1),out int j))
                    mods.Add(new Module{root=t,kind=parts[2],index=j,rest=t.localPosition});
                else if(parts.Length==4&&parts[1].StartsWith("P")&&int.TryParse(parts[1].Substring(1),out int i)){
                    var pay=parts[3];var p=new Pt{p=root.InverseTransformPoint(t.position),mode=parts[2][0],chest=pay.EndsWith("C"),module=-1};
                    var digits=pay.Trim('M','C','x');if(digits.Length>0)int.TryParse(digits,out p.pay);
                    pts.Add((i,p));
                }
            }
            mods.Sort((a,b)=>a.index.CompareTo(b.index));pts.Sort((a,b)=>a.i.CompareTo(b.i));
            st.mods=mods.ToArray();st.route=pts.ConvertAll(x=>x.p).ToArray();
            st.machines=mods.Count-2;
            st.camTarget=root.InverseTransformPoint(cam0?cam0.position:root.position);
            // Lanes: each run of points through one machine gets a side vector, so coins spread across trays and belts.
            var r=st.route;
            for(int i=1;i<r.Length;i++){
                char m=r[i].mode;
                if(m=='p'||m=='r'||m=='s'||m=='k'){
                    int e=i;while(e<r.Length-1&&r[e].mode!='f')e++;
                    var dir=r[e].p-r[i].p;dir.y=0;dir.Normalize();var side=Vector3.Cross(Vector3.up,dir);
                    float jit=m=='k'?.03f:m=='s'?.3f:.38f;
                    int mod=Nearest(st,(r[i].p+r[e].p)/2);
                    for(int k=i;k<=e;k++){r[k].side=side;r[k].jitter=k==e&&m!='k'?jit*.6f:jit;r[k].module=mod;}
                    var M=st.mods[mod];M.flow=root.TransformDirection((r[e].p-r[i].p).normalized);
                    i=e;
                }else if(m=='b'){r[i].module=Nearest(st,r[i].p);r[i].jitter=.18f;}
            }
            foreach(var M in st.mods){
                M.depth=.5f;foreach(var mr in M.root.GetComponentsInChildren<MeshRenderer>(true))M.depth=Mathf.Max(M.depth,mr.bounds.max.y-M.root.position.y+.6f);
                foreach(var t in M.root.GetComponentsInChildren<Transform>(true)){
                    var n=Clean(t.name);
                    if(n=="BeltCleat")M.cleats.Add((t,t.localPosition));
                    else if(n=="BeltRoller")M.rollers.Add((t,t.localPosition));
                    else if(n=="Pusher"||n=="PusherStripe")M.pushers.Add((t,t.localPosition));
                    else if(n=="DrumSkin")M.skin=t;
                    else if(n=="Cannon"||n=="CannonMouth"||n=="CannonRing")M.barrel.Add((t,t.localPosition));
                }
                if(M.cleats.Count>0){
                    M.flowLocal=M.cleats[0].t.parent.InverseTransformDirection(M.flow);
                    M.cleatMin=float.MaxValue;M.cleatMax=float.MinValue;
                    foreach(var (t,rest) in M.cleats){float d=Vector3.Dot(rest,M.flowLocal);M.cleatMin=Mathf.Min(M.cleatMin,d);M.cleatMax=Mathf.Max(M.cleatMax,d);}
                    M.cleatMax+=(M.cleatMax-M.cleatMin)/Mathf.Max(1,M.cleats.Count-1);
                }
            }
            // The heap of coins in the chest, ordered bottom to top by the builder.
            var tag=st.mods[st.mods.Length-1].root.GetComponentInChildren<PileTag>(true);
            if(tag!=null){
                int n=tag.transform.childCount;st.pile=new Transform[n];st.pileScale=new Vector3[n];st.pileRest=new Vector3[n];st.pileAge=new float[n];st.pileR=new Renderer[n];
                for(int i=0;i<n;i++){st.pile[i]=tag.transform.GetChild(i);st.pileR[i]=st.pile[i].GetComponentInChildren<Renderer>();st.pileScale[i]=st.pile[i].localScale;st.pileRest[i]=st.pile[i].localPosition;st.pileAge[i]=99;}
            }
            return st;
        }
        // ---------- The chest's heap grows with the stage goal ----------
        const int PileMin=0;   // the chest starts each stage empty (GPT, #31)
        int PileTarget(Stage st){
            int n=st.pile.Length;if(n==0)return 0;
            float f=Mathf.Clamp01((float)(s.stageEarned/Goal(s.stage)));
            int lo=Mathf.Min(PileMin,n);return lo+Mathf.FloorToInt((n-lo)*f+.0001f);
        }
        void SetPile(Stage st,int shown){
            st.pileShown=shown;
            for(int i=0;i<st.pile.Length;i++){st.pile[i].gameObject.SetActive(i<shown);st.pile[i].localScale=st.pileScale[i];st.pile[i].localPosition=st.pileRest[i];st.pileAge[i]=99;}
        }
        float pileGap,pileBump;bool pileWas;
        // Every coin that reaches the chest shakes the top of the heap, even when it does not add a new coin.
        void BumpPile(){pileBump=1;}
        void GrowPile(float dt){
            var st=stage;if(st.pile.Length==0)return;
            pileGap-=dt;
            int target=PileTarget(st);
            // One coin at a time, quickly, so a big payout visibly pours into the chest.
            while(st.pileShown<target&&pileGap<=0){
                int i=st.pileShown++;st.pile[i].gameObject.SetActive(true);st.pileAge[i]=0;
                pileGap+=target-st.pileShown>12?.012f:.045f;
            }
            if(pileGap<0)pileGap=0;
            for(int i=Mathf.Max(0,st.pileShown-40);i<st.pileShown;i++){
                float a=st.pileAge[i];if(a>=1)continue;
                a+=dt;st.pileAge[i]=a;float u=Mathf.Clamp01(a/.22f);
                float k=u<1?1+2.4f*Mathf.Pow(u-1,3)+1.4f*Mathf.Pow(u-1,2):1;
                st.pile[i].localScale=st.pileScale[i]*k;
                // A short glow on the coin that just arrived, and only on it (GPT, #31).
                var pr=st.pileR[i];
                if(pr!=null){
                    if(a<.45f){mpb.Clear();mpb.SetColor("_EmissionColor",Hex("ffd27a",1.6f*(1-a/.45f)));pr.SetPropertyBlock(mpb);}
                    else pr.SetPropertyBlock(null);
                }
            }
            if(pileBump>0||pileWas){
                pileBump=Mathf.Max(0,pileBump-dt*4.5f);pileWas=pileBump>0;
                float hop=Mathf.Sin((1-pileBump)*Mathf.PI)*pileBump;
                for(int i=Mathf.Max(0,st.pileShown-8);i<st.pileShown;i++){
                    float w=(i-(st.pileShown-8))/8f;
                    st.pile[i].localPosition=st.pileRest[i]+Vector3.up*(.07f*hop*(.4f+.6f*w)*(1+(i%3)*.25f));
                }
            }
        }
        static int Nearest(Stage st,Vector3 local){
            int best=1;float bd=float.MaxValue;
            for(int j=1;j<st.mods.Length-1;j++){var p=st.mods[j].rest;float d=new Vector2(p.x-local.x,p.z-local.z).sqrMagnitude;if(d<bd){bd=d;best=j;}}
            return best;
        }
        Vector3 W(Vector3 local)=>stage.root.TransformPoint(local);

        // ---------- Entering a stage, with the build-up animation ----------
        float montage=-1;Stage leaving;bool firstEnter;
        const float SinkTime=.9f,RiseStart=1.1f,RiseStep=.12f,RiseTime=.55f;
        void Enter(int layout,bool first){
            stage=stages[layout];firstEnter=first;
            stage.root.gameObject.SetActive(true);
            foreach(var M in stage.mods)M.root.localPosition=M.rest;
            Labels();   // placed while the modules stand at rest, then they go down with them
            SetPile(stage,PileTarget(stage));
            foreach(var M in stage.mods)M.root.localPosition=M.rest-Vector3.up*M.depth;
            fireDir=(stage.route[1].p-stage.route[0].p).normalized;
            flash.position=W(stage.route[0].p);
            var end=stage.route[stage.route.Length-1].p;chestGlow.position=W(end)+Vector3.up*.1f;
            camFrom=cam.transform.position;camTo=W(stage.camTarget)+camDir*camDist;camT=first?1:0;
            if(first)cam.transform.position=camTo;
            montage=first?RiseStart-.2f:RiseStart;
            Frame();
        }
        bool Busy=>montage>=0;
        void Montage(float dt){
            if(montage<0)return;
            montage+=dt;
            // Leaving stage: modules sink into the lawn, chest first.
            if(leaving!=null){
                for(int i=0;i<leaving.mods.Length;i++){
                    var M=leaving.mods[i];float t0=(leaving.mods.Length-1-i)*.06f;
                    float u=Mathf.Clamp01((montage-t0)/(SinkTime-.3f));
                    M.root.localPosition=M.rest-Vector3.up*M.depth*u*u;
                    M.root.gameObject.SetActive(u<1);
                }
                if(montage>=SinkTime){leaving.root.gameObject.SetActive(false);foreach(var M in leaving.mods){M.root.localPosition=M.rest;M.root.gameObject.SetActive(true);}leaving=null;}
            }
            // New stage: modules rise one by one from the cannon down to the chest, with a little overshoot.
            float last=0;
            for(int i=0;i<stage.mods.Length;i++){
                var M=stage.mods[i];float t0=RiseStart+i*RiseStep;
                float u=Mathf.Clamp01((montage-t0)/RiseTime);
                float k=u<1?1+2.2f*Mathf.Pow(u-1,3)+1.2f*Mathf.Pow(u-1,2):1;
                M.root.localPosition=M.rest-Vector3.up*M.depth*(1-k);
                M.root.gameObject.SetActive(u>0);
                if(u>=1&&M.label!=null&&!M.label.root.gameObject.activeSelf){M.label.root.gameObject.SetActive(true);Punch(M.label.root,.25f);snd.Play(snd.tap,.3f,1+.08f*i);}
                if(u>0&&u<1&&Mathf.Abs(u-.5f)<dt/RiseTime)snd.Play(snd.tick,.25f,.8f+.1f*i);
                last=t0+RiseTime;
            }
            if(montage>=last){
                montage=-1;
                if(!firstEnter){showers+=10;}
                else if(s.rapid>0&&awaySeconds>=AwayMinSeconds){
                    awayGain=System.Math.Round(AwayShare*Rate*PerCoin*awaySeconds);
                    if(awayGain>0){
                        s.money+=awayGain;s.stageEarned+=awayGain;s.total+=awayGain;dirty=hudDirty=true;Save();
                        hud.banner.text="+$ "+Fmt(awayGain);bannerAge=0;chestPulse=1;
                        Punch(hud.money,.2f);snd.Play(snd.cash,.6f);Vibrate("30,50,30");
                    }
                }
                awaySeconds=0;
            }
        }
        void StageUp(){
            s.stageEarned-=Goal(s.stage);s.stage++;
            for(int i=0;i<s.lv.Length;i++)s.lv[i]=0;
            dirty=hudDirty=true;Save();
            snd.Play(snd.stage,.6f);Vibrate("40,60,40,60,90");
            hud.banner.text="Fase "+s.stage+"!";bannerAge=0;
            // Coins still flying finish with a sparkle; the machines go down and the next stage builds itself.
            foreach(var c in live){Spark(c.t.position);Release(c);}
            live.Clear();showers=0;
            int next=Layout(s.stage);
            foreach(var l in labelsAll)Destroy(l.root.gameObject);labelsAll.Clear();
            var old=stage;
            Enter(next,false);
            leaving=old==stage?null:old;
            montage=0;
        }

        // Portrait framing: keep the whole stage in view on narrower screens.
        int lastW,lastH;
        void Frame(){
            lastW=Screen.width;lastH=Screen.height;
            const float baseFov=24,baseAspect=1080f/2340f;
            float aspect=cam.aspect;
            cam.fieldOfView=aspect>=baseAspect?baseFov:2*Mathf.Atan(Mathf.Tan(baseFov*Mathf.Deg2Rad/2)*baseAspect/aspect)*Mathf.Rad2Deg;
        }

        // ---------- Coins ----------
        class Coin{
            public Transform t;public TrailRenderer trail;public Vector3[] pts=new Vector3[24];
            public int seg,state;public float time,dur,vy,spin,yaw,yawSpeed,rest,land,squash;public bool fall,boost;
            public Vector3 a,b,axis;public Quaternion rot;
        }
        readonly List<Coin> live=new();
        readonly Stack<Coin> free=new();
        const int MaxCoins=90;
        float autoAcc,manualCool,holdAcc;

        Coin Take(){
            if(free.Count>0){var c=free.Pop();c.t.gameObject.SetActive(true);return c;}
            if(live.Count>=MaxCoins)return null;
            var go=Instantiate(coinModel,transform);go.name="Coin";go.transform.localScale=Vector3.one;
            foreach(var r in go.GetComponentsInChildren<MeshRenderer>()){
                var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++){var n=Clean(ms[i]?ms[i].name:"");ms[i]=n.Contains("Star")?starMat:n.Contains("Edge")?edgeMat:coinMat;}r.sharedMaterials=ms;
                r.shadowCastingMode=ShadowCastingMode.On;
            }
            var tr=go.AddComponent<TrailRenderer>();tr.sharedMaterial=trailMat;tr.time=.16f;tr.minVertexDistance=.05f;
            tr.widthCurve=new AnimationCurve(new Keyframe(0,.26f),new Keyframe(1,0));tr.shadowCastingMode=ShadowCastingMode.Off;tr.receiveShadows=false;
            var gr=new Gradient();gr.SetKeys(new[]{new GradientColorKey(Color.white,0),new GradientColorKey(Color.white,1)},new[]{new GradientAlphaKey(1,0),new GradientAlphaKey(0,1)});tr.colorGradient=gr;
            return new Coin{t=go.transform,trail=tr};
        }
        void Release(Coin c){c.trail.Clear();c.trail.emitting=false;c.t.localScale=Vector3.one;c.t.gameObject.SetActive(false);free.Push(c);}

        bool ManualFire(){
            if(manualCool>0||Busy)return false;
            manualCool=.11f;return Fire();
        }
        bool Fire(){
            if(Busy)return false;
            var c=Take();if(c==null)return false;
            live.Add(c);
            var r=stage.route;
            // Each coin takes its own lane through the wide machines; the pins keep it in their gaps.
            float lane=Random.Range(-1f,1f);var disk=Random.insideUnitCircle;
            for(int i=0;i<r.Length;i++){
                var p=r[i].p;
                if(r[i].mode=='b')p+=new Vector3(disk.x,0,disk.y)*r[i].jitter;
                else if(r[i].mode=='e')p+=new Vector3(Random.Range(-.5f,.5f),Random.Range(-.12f,.1f),Random.Range(-.28f,.28f));
                else if(r[i].jitter>0)p+=r[i].side*(r[i].mode=='k'?Random.Range(-1f,1f):lane)*r[i].jitter;
                c.pts[i]=W(p);
            }
            c.boost=false;c.state=0;c.rot=Quaternion.LookRotation(fireDir)*Quaternion.Euler(90,0,0);c.yaw=Random.Range(0,360f);c.land=9;c.squash=0;
            c.t.SetPositionAndRotation(c.pts[0],c.rot);
            c.trail.Clear();c.trail.emitting=true;
            Begin(c,0,0);
            recoil=1;flash.gameObject.SetActive(true);flashAge=0;
            snd.Play(snd.fire,.45f,Random.Range(.93f,1.07f));
            return true;
        }
        void Begin(Coin c,int i,float carry){
            c.seg=i;c.a=c.pts[i];c.b=c.pts[i+1];c.time=carry;
            char m=stage.route[i].mode;
            c.fall=m=='f'||m=='b';   // belts slope down, but the coin rides them
            if(c.fall){
                float drop=c.a.y-c.b.y;
                c.vy=m=='b'?5.2f:i==0?-2.5f:1.1f;
                c.dur=(c.vy+Mathf.Sqrt(Mathf.Max(0,c.vy*c.vy+2*G*drop)))/G;
                c.axis=Random.onUnitSphere;c.spin=Random.Range(380f,820f);
            }else{
                float speed=m=='p'?.85f:m=='r'?1.3f:m=='k'?1.5f:2f;
                c.dur=Vector3.Distance(c.a,c.b)/speed;
                c.yawSpeed=m=='r'?0:m=='p'?Random.Range(-60f,60f):Random.Range(-260f,260f);
            }
        }
        void Step(Coin c,float dt){
            if(c.state==1){c.rest-=dt;if(c.rest<=0){c.state=2;c.rest=.7f;}return;}
            if(c.state==2){c.rest-=dt;c.t.position+=Vector3.down*dt*.45f;if(c.rest<=0){live.Remove(c);Release(c);}return;}
            c.time+=dt;c.land+=dt;
            float t=Mathf.Min(c.time,c.dur),u=c.dur>0?t/c.dur:1;
            Vector3 pos=Vector3.Lerp(c.a,c.b,u);
            if(c.fall){
                pos.y=c.a.y+c.vy*t-G*.5f*t*t;
                c.rot=Quaternion.AngleAxis(c.spin*dt,c.axis)*c.rot;
            }else{
                // Settling after a landing: a small hop that dies out, then the coin rides flat.
                pos.y+=Mathf.Abs(Mathf.Sin(c.land*18))*.12f*Mathf.Exp(-c.land*9);
                if(stage.route[c.seg].mode=='k')pos.y+=Mathf.Abs(Mathf.Sin(u*Mathf.PI))*.04f;
                c.yaw+=c.yawSpeed*dt;
                c.rot=Quaternion.Slerp(c.rot,Quaternion.Euler(0,c.yaw,0),1-Mathf.Exp(-dt*18));
            }
            // Contact squash: flatter and wider for a moment.
            c.squash=Mathf.MoveTowards(c.squash,0,dt*5);
            float q=c.squash*c.squash;c.t.localScale=new Vector3(1+.25f*q,1-.4f*q,1+.25f*q);
            c.t.SetPositionAndRotation(pos,c.rot);
            if(c.time<c.dur)return;
            int at=c.seg+1;
            Arrive(c,at,c.fall);
            if(at>=stage.route.Length-1){
                c.state=1;c.rest=2.2f;c.trail.emitting=false;
                c.t.rotation=Quaternion.Euler(Random.Range(-14f,14f),c.yaw,Random.Range(-14f,14f));
            }else Begin(c,at,c.time-c.dur);
        }
        void Arrive(Coin c,int at,bool landed){
            var pt=stage.route[at];var p=c.pts[at];
            if(landed){c.squash=1;c.land=0;snd.Clink(.5f);}
            else if(stage.route[at-1].mode=='k')snd.Play(snd.tick,.22f,Random.Range(.9f,1.2f));
            if(pt.mode=='b'){var M=stage.mods[pt.module];if(M.skin)Punch(M.skin,.18f);snd.Play(snd.tick,.35f,Random.Range(.55f,.65f));}
            if(pt.pay>0&&pt.pay<stage.mods.Length-1){
                var M=stage.mods[pt.pay];double amount=s.lv[pt.pay]*CoinValue;
                if(amount>0){Pay(M.label,p+Vector3.up*.6f,amount);Spark(p+Vector3.up*.2f);}
            }
            if(pt.chest){
                Pay(null,p+Vector3.up*1.0f,CoinValue);chestPulse=1;BumpPile();
                Spark(p+Vector3.up*.3f);
                var chest=stage.mods[stage.mods.Length-1].root;if(!punches.ContainsKey(chest))Punch(chest,.035f);
                if(Time.time-lastCash>.12f){lastCash=Time.time;snd.Play(snd.cash,.4f,Random.Range(.96f,1.06f));}else snd.Clink(.4f);
            }
        }
        float lastCash;

        // ---------- Money ----------
        void Pay(Label from,Vector3 at,double amount){
            if(amount<=0)return;
            s.money+=amount;s.stageEarned+=amount;s.total+=amount;dirty=hudDirty=true;
            Pop(from==null?"chest":from.root.name,at,amount);
            Punch(hud.money,.08f);
            if(from!=null)Punch(from.root,.12f);
            if(s.stageEarned>=Goal(s.stage)&&!Busy)stageUpPending=true;
        }
        int showers;float showerAcc,bannerAge=99;bool stageUpPending;

        // ---------- Sacudir (GPT, #31) ----------
        // A manual jolt: the machines kick for 0.35 s and settle, the coins already in transit run 1.5x for 2 s,
        // then 12 s to recharge. It never creates coins nor pays anything by itself, and away earnings ignore it.
        const float ShakeKick=.35f,ShakeBoost=1.5f,ShakeBoostTime=2,ShakeRecharge=12;
        float shakeCool,boostLeft,shakeAge=9;
        void Shake(){
            if(Busy||shakeCool>0){snd.Play(snd.deny,.4f);Punch(hud.shake,.08f);return;}
            shakeCool=ShakeRecharge;boostLeft=ShakeBoostTime;shakeAge=0;
            foreach(var c in live)c.boost=true;
            BumpPile();Punch(hud.shake,.18f);
            snd.Play(snd.stage,.35f,1.6f);snd.Clink(.6f);Vibrate("30,40,30");
            hudDirty=true;
        }
        void ShakeStage(float dt){
            if(shakeAge>ShakeKick+.05f){return;}
            shakeAge+=dt;float u=Mathf.Clamp01(shakeAge/ShakeKick),damp=(1-u)*(1-u);
            stage.root.localPosition=new Vector3(Mathf.Sin(shakeAge*2*Mathf.PI*7)*.09f*damp,Mathf.Abs(Mathf.Sin(shakeAge*2*Mathf.PI*7))*.05f*damp,0);
            if(u>=1)stage.root.localPosition=Vector3.zero;
        }

        void BuyMachine(Label l){
            int j=l.machine;double price=MachinePrice(j);
            if(s.money<price){Deny(l.root);return;}
            s.money-=price;s.lv[j]++;
            dirty=hudDirty=true;Save();
            snd.Play(snd.buy,.55f);Vibrate("25");
            Punch(l.root,.3f);for(int i=0;i<4;i++)Spark(l.root.position+Random.insideUnitSphere*.5f);
            RefreshLabels();
        }
        void BuyValor(){
            double price=ValorPrice;if(s.money<price){Deny(hud.valor);return;}
            s.money-=price;s.value++;dirty=hudDirty=true;Save();snd.Play(snd.buy,.55f);Vibrate("25");Punch(hud.valor,.15f);
        }
        void BuyRapid(){
            if(s.rapid>=RapidMax){snd.Play(snd.deny,.4f);return;}
            double price=RapidPrice;if(s.money<price){Deny(hud.rapid);return;}
            s.money-=price;s.rapid++;dirty=hudDirty=true;Save();snd.Play(snd.buy,.55f);Vibrate("25");Punch(hud.rapid,.15f);
        }
        void Deny(Transform t){
            snd.Play(snd.deny,.45f);
            if(t is RectTransform)Punch(t,-.06f);else shakes[t]=0;
            Punch(hud.money,.12f);
        }

        // ---------- Labels over the machines ----------
        class Label{public int machine;public Transform root;public TextMeshPro price,badge;public MeshRenderer pill;public GameObject badgeGo;}
        readonly List<Label> labelsAll=new();
        Mesh pillMesh,edgeMesh,badgeMesh;
        void Labels(){
            pillMesh??=PillMesh(new Vector2(1.3f,.54f),.07f,.025f);edgeMesh??=PillMesh(new Vector2(1.42f,.66f),.04f,.015f);
            badgeMesh??=PillMesh(new Vector2(.8f,.38f),.05f,.02f);
            int k=stages.IndexOf(stage)+1;
            for(int j=1;j<stage.mods.Length-1;j++){
                var anchor=Find(stage.root,$"S{k}_Label_M{j}");
                var root=new GameObject("Label M"+j).transform;root.SetParent(stage.mods[j].root,false);
                root.position=anchor?anchor.position:stage.mods[j].root.position+Vector3.up*3;
                root.rotation=Quaternion.LookRotation(-camDir,Vector3.up);
                var l=new Label{machine=j,root=root};
                l.pill=Child("Pill",pillMesh,pillOff,root,Vector3.zero);
                Child("Pill Edge",edgeMesh,pillEdge,root,new Vector3(0,-.02f,.05f));
                l.price=Text3D("Price",root,new Vector3(0,.01f,-.12f),.36f,Color.white,textLabel);
                l.badgeGo=new GameObject("Badge");l.badgeGo.transform.SetParent(root,false);l.badgeGo.transform.localPosition=new Vector3(0,.52f,0);
                Child("Badge Pill",badgeMesh,pillGold,l.badgeGo.transform,Vector3.zero);
                l.badge=Text3D("Badge Text",l.badgeGo.transform,new Vector3(0,0,-.1f),.26f,Hex("6b3a12"),textPlain);
                var col=root.gameObject.AddComponent<BoxCollider>();col.size=new Vector3(1.6f,1.4f,.4f);col.center=new Vector3(0,.2f,0);
                root.gameObject.SetActive(false);   // shown when its machine has risen
                stage.mods[j].label=l;labelsAll.Add(l);
            }
            RefreshLabels();
        }
        void RefreshLabels(){
            foreach(var l in labelsAll){
                double price=MachinePrice(l.machine);
                l.price.text="$ "+Fmt(price);
                bool can=s.money>=price;
                l.pill.sharedMaterial=can?pillOn:pillOff;
                l.price.fontSharedMaterial=can?textLabel:textPlain;l.price.color=can?Color.white:Hex("8a5a2a");
                int lv=s.lv[l.machine];
                l.badgeGo.SetActive(lv>0);
                if(lv>0)l.badge.text="+"+Fmt(lv*CoinValue);
            }
        }
        Mesh PillMesh(Vector2 size,float depth,float bevel){
            var p=new List<Vector2>();foreach(var q in ShapeKit.RoundedRect(size,size.y/2-.001f,12))p.Add(q);
            return ShapeKit.Extrude(p,depth,bevel,"Pill");
        }
        MeshRenderer Child(string name,Mesh mesh,Material m,Transform parent,Vector3 pos){
            var go=new GameObject(name);go.transform.SetParent(parent,false);go.transform.localPosition=pos;
            go.AddComponent<MeshFilter>().sharedMesh=mesh;var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.Off;return r;
        }
        TextMeshPro Text3D(string name,Transform parent,Vector3 pos,float size,Color c,Material m){
            var go=new GameObject(name);go.transform.SetParent(parent,false);go.transform.localPosition=pos;
            var t=go.AddComponent<TextMeshPro>();t.font=font;t.fontSharedMaterial=m;t.color=c;t.alignment=TextAlignmentOptions.Center;
            t.textWrappingMode=TextWrappingModes.NoWrap;t.fontSize=size*10;t.rectTransform.sizeDelta=new Vector2(4,1);
            return t;
        }

        // ---------- Pops and sparks ----------
        class Pop3{public string key;public TextMeshPro t;public double amount;public float age;public Vector3 at;}
        readonly List<Pop3> pops=new();readonly Stack<TextMeshPro> popPool=new();
        void Pop(string key,Vector3 at,double amount){
            foreach(var p in pops)if(p.key==key&&p.age<.28f){p.amount+=amount;p.t.text="+$"+Fmt(p.amount);p.age=Mathf.Min(p.age,.05f);return;}
            var t=popPool.Count>0?popPool.Pop():Text3D("Pop",transform,Vector3.zero,.55f,Hex("7dff6a"),textPop);
            t.gameObject.SetActive(true);t.text="+$"+Fmt(amount);
            pops.Add(new Pop3{key=key,t=t,amount=amount,at=at});
        }
        class Spark3{public Transform t;public Renderer r;public float age,life;public Vector3 v;}
        readonly List<Spark3> sparks=new();readonly Stack<Spark3> sparkPool=new();
        void Spark(Vector3 at){
            if(sparks.Count>40)return;
            var s3=sparkPool.Count>0?sparkPool.Pop():null;
            if(s3==null){var go=Quad("Spark",at,.3f,sparkMat);s3=new Spark3{t=go.transform,r=go.GetComponent<Renderer>()};}
            s3.t.gameObject.SetActive(true);s3.t.position=at;s3.age=0;s3.life=Random.Range(.35f,.6f);s3.v=Random.insideUnitSphere*.8f+Vector3.up*1.2f;
            sparks.Add(s3);
        }
        static Mesh quadMesh;
        GameObject Quad(string name,Vector3 at,float size,Material m){
            if(quadMesh==null){
                quadMesh=new Mesh{name="Quad",vertices=new[]{new Vector3(-.5f,-.5f),new Vector3(.5f,-.5f),new Vector3(-.5f,.5f),new Vector3(.5f,.5f)},
                    uv=new[]{new Vector2(0,0),new Vector2(1,0),new Vector2(0,1),new Vector2(1,1)},triangles=new[]{0,2,1,2,3,1}};
                quadMesh.RecalculateNormals();quadMesh.RecalculateBounds();
            }
            var go=new GameObject(name);go.AddComponent<MeshFilter>().sharedMesh=quadMesh;
            go.transform.SetParent(transform,true);go.transform.position=at;go.transform.localScale=Vector3.one*size;
            var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
            return go;
        }

        // ---------- Punches (UI and world) ----------
        readonly Dictionary<Transform,(float amount,float age,Vector3 rest)> punches=new();
        readonly Dictionary<Transform,float> shakes=new();
        void Punch(Transform t,float amount){
            var rest=punches.TryGetValue(t,out var p)?p.rest:t.localScale;punches[t]=(amount,0,rest);
        }
        float flashAge=9;

        // ---------- Loop ----------
        void Update(){
            float dt=Mathf.Min(Time.deltaTime,.05f*Time.timeScale);
            if(Screen.width!=lastW||Screen.height!=lastH)Frame();
            manualCool-=dt;
            Input_();
            if(!Busy){
                autoAcc+=Rate*dt;while(autoAcc>=1){autoAcc-=1;Fire();}
                if(hud.dropButton.held&&hud.dropButton.heldFor>.25f){holdAcc+=dt*6;while(holdAcc>=1){holdAcc-=1;Fire();}}else holdAcc=0;
                if(showers>0){showerAcc+=dt*8;while(showerAcc>=1&&showers>0){showerAcc-=1;showers--;Fire();}}
            }
            shakeCool=Mathf.Max(0,shakeCool-dt);boostLeft-=dt;
            for(int i=live.Count-1;i>=0;i--)if(i<live.Count){var c=live[i];Step(c,c.boost&&boostLeft>0?dt*ShakeBoost:dt);}
            ShakeStage(dt);
            hud.shakeWait.fillAmount=shakeCool/ShakeRecharge;hud.shakeText.alpha=shakeCool>0?.55f:1;
            if(!stageUpPending&&!Busy&&s.stageEarned>=Goal(s.stage))stageUpPending=true;
            if(stageUpPending&&bannerAge>=2.7f){stageUpPending=false;StageUp();}
            Montage(dt);
            if(camT<1){camT=Mathf.Min(1,camT+dt/1.2f);float e=camT*camT*(3-2*camT);cam.transform.position=Vector3.Lerp(camFrom,camTo,e);}
            Machines(dt);
            Effects(dt);
            if(hudDirty){hudDirty=false;RefreshHud();RefreshLabels();}
            saveTimer+=dt;if(dirty&&saveTimer>4){saveTimer=0;Save();}
        }
        readonly List<RaycastResult> uiHits=new();
        void Input_(){
            Vector2 pos;bool down=false;pos=default;
            if(Input.touchCount>0){for(int i=0;i<Input.touchCount;i++){var t=Input.GetTouch(i);if(t.phase==TouchPhase.Began){pos=t.position;down=true;break;}}}
            else if(Input.GetMouseButtonDown(0)){pos=Input.mousePosition;down=true;}
            if(!down)return;
            if(EventSystem.current!=null){
                uiHits.Clear();EventSystem.current.RaycastAll(new PointerEventData(EventSystem.current){position=pos},uiHits);
                if(uiHits.Count>0)return;
            }
            if(Physics.Raycast(cam.ScreenPointToRay(pos),out var hit,500)){
                foreach(var l in labelsAll)if(hit.collider.transform==l.root){BuyMachine(l);return;}
            }
            ManualFire();
        }
        float clock;
        void Machines(float dt){
            clock+=dt;
            foreach(var M in stage.mods){
                // Belts: the cleats run down the slope and wrap around at the far roller.
                if(M.cleats.Count>0){
                    float span=M.cleatMax-M.cleatMin;
                    for(int i=0;i<M.cleats.Count;i++){
                        var (t,rest)=M.cleats[i];
                        var lp=t.localPosition+M.flowLocal*(1.3f*dt/Mathf.Max(1e-4f,t.parent.lossyScale.x));
                        if(Vector3.Dot(lp,M.flowLocal)>M.cleatMax)lp-=M.flowLocal*span;
                        t.localPosition=lp;
                    }
                    var axis=Vector3.Cross(M.flow,Vector3.up).normalized;
                    foreach(var (t,_) in M.rollers)t.Rotate(axis,-1.3f/.14f*Mathf.Rad2Deg*dt,Space.World);
                }
                // Pushers: the back wall shoves forward and comes back, over and over.
                if(M.pushers.Count>0&&stage.route.Length>2){
                    float off=(1-Mathf.Cos(clock*Mathf.PI*2/1.6f))*.5f*.42f;
                    foreach(var (t,rest) in M.pushers){
                        var dirLocal=t.parent.InverseTransformDirection(PusherFlow(M));
                        t.localPosition=rest+dirLocal*(off/Mathf.Max(1e-4f,t.parent.lossyScale.x));
                    }
                }
                if(M.barrel.Count>0){
                    recoil=Mathf.MoveTowards(recoil,0,dt*7);
                    float k=recoil*recoil;
                    foreach(var (t,rest) in M.barrel){var d=t.parent.InverseTransformDirection(-fireDir);t.localPosition=rest+d*(.18f*k/Mathf.Max(1e-4f,t.parent.lossyScale.x));}
                }
            }
        }
        // Pushers push along their module's coin flow: from the module's landing point to its edge.
        readonly Dictionary<Module,Vector3> pusherFlow=new();
        Vector3 PusherFlow(Module M){
            if(pusherFlow.TryGetValue(M,out var f))return f;
            var r=stage.route;f=Vector3.forward;
            for(int i=0;i<r.Length;i++)if(r[i].module>=0&&stage.mods[r[i].module]==M&&r[i].mode=='p'){var e=i;while(e<r.Length-1&&r[e].mode!='f')e++;f=stage.root.TransformDirection(r[e].p-r[i].p);f.y=0;f.Normalize();break;}
            return pusherFlow[M]=f;
        }
        void Effects(float dt){
            var camRot=cam.transform.rotation;
            flashAge+=dt;
            if(flash.gameObject.activeSelf){
                float a=Mathf.Clamp01(1-flashAge/.12f);
                if(a<=0)flash.gameObject.SetActive(false);
                else{flash.rotation=camRot;flash.localScale=Vector3.one*(.8f+.7f*(1-a));SetColor(flash.GetComponent<Renderer>(),Hex("ffd27a",2.5f*a));}
            }
            chestPulse=Mathf.MoveTowards(chestPulse,0,dt*3);
            if(!Busy)GrowPile(dt);
            chestGlow.gameObject.SetActive(!Busy);
            chestGlow.rotation=camRot;SetColor(chestGlow.GetComponent<Renderer>(),Hex("ffd24a",.25f+.7f*chestPulse));
            for(int i=pops.Count-1;i>=0;i--){
                var p=pops[i];p.age+=dt;
                float u=p.age/1.0f;
                p.t.transform.position=p.at+Vector3.up*(u*1.1f);p.t.transform.rotation=camRot;
                p.t.transform.localScale=Vector3.one*(1+.5f*Mathf.Exp(-p.age*14));
                p.t.alpha=1-Mathf.SmoothStep(0,1,(u-.6f)/.4f);
                if(u>=1){p.t.gameObject.SetActive(false);popPool.Push(p.t);pops.RemoveAt(i);}
            }
            for(int i=sparks.Count-1;i>=0;i--){
                var s3=sparks[i];s3.age+=dt;float u=s3.age/s3.life;
                s3.t.position+=s3.v*dt;s3.t.rotation=camRot;s3.t.localScale=Vector3.one*(.34f*(1-u*.6f));
                SetColor(s3.r,Hex("ffe9a0",3f*(1-u)));
                if(u>=1){s3.t.gameObject.SetActive(false);sparkPool.Push(s3);sparks.RemoveAt(i);}
            }
            var keys=new List<Transform>(punches.Keys);
            foreach(var t in keys){
                if(t==null){punches.Remove(t);continue;}
                var (amount,age,rest)=punches[t];age+=dt;
                float w=amount*Mathf.Exp(-age*9)*Mathf.Cos(age*28);
                t.localScale=rest*(1+w);
                if(age>.6f){t.localScale=rest;punches.Remove(t);}else punches[t]=(amount,age,rest);
            }
            var sk=new List<Transform>(shakes.Keys);
            foreach(var t in sk){
                if(t==null){shakes.Remove(t);continue;}
                float age=shakes[t]+dt;
                var l=labelsAll.Find(x=>x.root==t);if(l!=null)l.pill.transform.localPosition=new Vector3(Mathf.Sin(age*60)*.06f*Mathf.Exp(-age*8),0,0);
                if(age>.4f){if(l!=null)l.pill.transform.localPosition=Vector3.zero;shakes.Remove(t);}else shakes[t]=age;
            }
            if(bannerAge<3){
                bannerAge+=dt;
                float a=bannerAge<.25f?bannerAge/.25f:bannerAge>2.2f?Mathf.Clamp01(1-(bannerAge-2.2f)/.5f):1;
                hud.bannerGroup.alpha=a;hud.bannerGroup.transform.localScale=Vector3.one*(1+.25f*Mathf.Exp(-bannerAge*10));
            }
        }
        void SetColor(Renderer r,Color c){r.GetPropertyBlock(mpb);mpb.SetColor("_Color",c);r.SetPropertyBlock(mpb);}

        void RefreshHud(){
            hud.stageText.text="Fase "+s.stage;
            double goal=Goal(s.stage);
            float f=Mathf.Clamp01((float)(s.stageEarned/goal));
            hud.SetFill(f);
            hud.barText.text=Fmt(s.stageEarned)+" / "+Fmt(goal);
            hud.moneyText.text=Fmt(s.money);
            hud.rateText.text=s.rapid==0?"toque para soltar":"auto "+Dec(Rate)+" moedas/s";
            hud.SetUpgrade(hud.valorPrice,hud.valorLevel,hud.valorTag,s.value,"$ "+Fmt(ValorPrice),s.money>=ValorPrice,false);
            bool max=s.rapid>=RapidMax;
            hud.SetUpgrade(hud.rapidPrice,hud.rapidLevel,hud.rapidTag,s.rapid,max?"MÁX":"$ "+Fmt(RapidPrice),!max&&s.money>=RapidPrice,max);
        }
        // Brazilian number style: 1.250, 12,5 mil, 3,4 mi.
        static string Fmt(double v){
            v=System.Math.Floor(v);
            if(v<100000)return v.ToString("#,0",System.Globalization.CultureInfo.InvariantCulture).Replace(',','.');
            if(v<1e6)return Dec((float)(v/1e3))+" mil";
            if(v<1e9)return Dec((float)(v/1e6))+" mi";
            return Dec((float)(v/1e9))+" bi";
        }
        static string Dec(float v)=>v.ToString(v<10?"0.0":"0",System.Globalization.CultureInfo.InvariantCulture).Replace('.',',');

        static void Vibrate(string pattern){try{FabricaVibrate(pattern);}catch{}}

        // ---------- Save ----------
        [System.Serializable] class OldState{public double money,stageEarned,total;public int stage=1,value=1,rapid;}
        void Load(){
            var json=PlayerPrefs.GetString(SaveKey,"");
            if(!string.IsNullOrEmpty(json)){try{JsonUtility.FromJsonOverwrite(json,s);}catch{s=new State();}}
            else{
                // Coming from the first factory: keep the wallet, the stage and the upgrades that still exist.
                var old=PlayerPrefs.GetString(OldKey,"");
                if(!string.IsNullOrEmpty(old)){try{var o=JsonUtility.FromJson<OldState>(old);s.money=o.money;s.stageEarned=o.stageEarned;s.total=o.total;s.stage=o.stage;s.value=o.value;s.rapid=o.rapid;}catch{}}
            }
            if(s.value<1)s.value=1;if(s.stage<1)s.stage=1;if(s.lv==null||s.lv.Length<6)s.lv=new int[6];
        }
        void Save(){if(cannonMode)return;dirty=false;s.saved=Now;PlayerPrefs.SetString(SaveKey,JsonUtility.ToJson(s));PlayerPrefs.Save();}
        void OnApplicationPause(bool p){if(p)Save();}
        void OnApplicationQuit(){Save();}
    }
}
