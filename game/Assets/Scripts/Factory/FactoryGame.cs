using System.Collections.Generic;
using System.Runtime.InteropServices;
using KingRico.Procedural;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    // The playable coin factory. The cannon fires coins that travel a scripted route through the machines
    // (tray A, belt B, pin board D, the cart), with no free physics: every coin stays on its path and the
    // wallet is credited at the exact moment a coin passes a machine or lands in the cart, with a "+$" there.
    // Machines, coin value and fire rate are bought with the money the coins make. Fictional coins only.
    public class FactoryGame : MonoBehaviour {
        [Header("Set by FactoryBuild")]
        public Transform factory;
        public Camera cam;
        public GameObject coinModel;
        public Shader toy,glow;
        public TMP_FontAsset font;
        public Material textHud,textLabel,textPop;

#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void FabricaReady();
        [DllImport("__Internal")] static extern void FabricaVibrate(string pattern);
#else
        static void FabricaReady(){}
        static void FabricaVibrate(string pattern){}
#endif

        // ---------- State and economy ----------
        [System.Serializable] class State{public double money,stageEarned,total;public int stage=1,value=1,rapid,a,b,d;public bool e;}
        State s=new();
        const string SaveKey="kr.fabrica.v1";
        bool dirty,hudDirty=true;float saveTimer;

        enum Machine{A,B,D,E,Valor,Rapid}
        const int RapidMax=12;
        static double Price(double basePrice,double growth,int level)=>System.Math.Round(basePrice*System.Math.Pow(growth,level));
        double PriceOf(Machine m)=>m switch{
            Machine.A=>Price(30,1.6,s.a),Machine.B=>Price(20,1.6,s.b),Machine.D=>Price(8,1.55,s.d),Machine.E=>80,
            Machine.Valor=>Price(50,1.75,s.value-1),_=>Price(75,1.7,s.rapid)};
        int LevelOf(Machine m)=>m switch{Machine.A=>s.a,Machine.B=>s.b,Machine.D=>s.d,Machine.E=>s.e?1:0,Machine.Valor=>s.value,_=>s.rapid};
        bool Maxed(Machine m)=>(m==Machine.E&&s.e)||(m==Machine.Rapid&&s.rapid>=RapidMax);
        // The cannon only fires when touched until AUTO is bought (dono, 20/12: "ta clicando sozinho").
        float Rate=>s.rapid==0?0:.6f+.35f*(s.rapid-1);
        double CoinValue=>s.value*(s.e?2:1);
        static double Goal(int stage)=>System.Math.Round(120*System.Math.Pow(2.4,stage-1));

        // ---------- Scene references ----------
        FactorySound snd;
        FactoryHud hud;
        readonly Dictionary<string,Transform> marks=new();
        Vector3[] route;
        Vector3 beltDir,beltSide;
        readonly List<Transform> cleats=new();
        readonly List<Transform> rollers=new();
        Vector3 rollerAxis;float cleatMin,cleatMax;
        readonly List<(Transform t,Vector3 rest)> cannon=new();
        Vector3 fireDir;float recoil;
        Transform flash;MaterialPropertyBlock mpb;
        Transform cartGlow;float cartPulse;
        Material coinMat,starMat,trailMat,sparkMat,flashMat,pillOn,pillOff,pillGold,pillEdge;
        const float G=16f,BeltSpeed=1.5f;

        void Start(){
            Application.targetFrameRate=60;
            // Page options: ?novo=1 starts a fresh factory; ?ritmo=N runs the clock N times faster (for tests).
            var url=Application.absoluteURL??"";
            if(url.Contains("novo=1"))PlayerPrefs.DeleteKey(SaveKey);
            var rm=System.Text.RegularExpressions.Regex.Match(url,@"ritmo=(\d+)");
            if(rm.Success)Time.timeScale=Mathf.Clamp(int.Parse(rm.Groups[1].Value),1,20);
            Load();
            foreach(var t in factory.GetComponentsInChildren<Transform>(true)){
                var n=Clean(t.name);if(!marks.ContainsKey(n))marks[n]=t;
                if(t.name.StartsWith("BeltBCleat"))cleats.Add(t);
                if(t.name.StartsWith("BeltBRoller"))rollers.Add(t);
                if(t.name.StartsWith("Cannon"))cannon.Add((t,t.position));
            }
            var pts=new List<Vector3>();for(int i=0;marks.ContainsKey($"Path_{i:00}");i++)pts.Add(M($"Path_{i:00}"));
            route=pts.ToArray();
            Debug.Log("KR_FABRICA route="+route.Length+" cleats="+cleats.Count+" rollers="+rollers.Count+" cannon="+cannon.Count);
            beltDir=(route[5]-route[4]);beltDir.y=0;beltDir.Normalize();beltSide=Vector3.Cross(Vector3.up,beltDir);
            rollerAxis=(M("AxisX")-factory.position).normalized;
            cleatMin=float.MaxValue;cleatMax=float.MinValue;
            foreach(var c in cleats){float d=Vector3.Dot(c.position,beltDir);cleatMin=Mathf.Min(cleatMin,d);cleatMax=Mathf.Max(cleatMax,d);}
            cleatMax+=(cleatMax-cleatMin)/Mathf.Max(1,cleats.Count-1);
            fireDir=(route[1]-route[0]).normalized;

            mpb=new MaterialPropertyBlock();
            coinMat=Make("KR_Coin",toy);starMat=Make("KR_CoinStar",toy);
            trailMat=Glow(glow,Hex("ffb020",1.4f),3,1.5f);sparkMat=Glow(glow,Hex("ffe9a0",3f),2,4f);flashMat=Glow(glow,Hex("ffd27a",2.5f),0,2.5f);
            pillOn=Flat("Pill",toy,Hex("3fd250"),Hex("0d4a14",.25f));pillOff=Flat("Pill Off",toy,Hex("8a9a90"),Color.black);
            pillGold=Flat("Pill Gold",toy,Hex("ffc23a"),Hex("4a2a00",.3f));pillEdge=Flat("Pill Edge",toy,Hex("1c8a2e"),Color.black);

            snd=gameObject.AddComponent<FactorySound>();
            if(EventSystem.current==null){var es=new GameObject("EventSystem");es.AddComponent<EventSystem>();es.AddComponent<StandaloneInputModule>();}
            hud=new FactoryHud(cam,font,textHud);
            hud.dropButton.onPress=()=>{if(ManualFire())Vibrate("8");};
            hud.valorButton.onPress=()=>Buy(Machine.Valor,null);
            hud.rapidButton.onPress=()=>Buy(Machine.Rapid,null);

            flash=Quad("Muzzle Flash",route[0],1.2f,flashMat).transform;flash.gameObject.SetActive(false);
            cartGlow=Quad("Cart Glow",route[route.Length-1]+Vector3.up*.2f,2.4f,Glow(glow,Hex("3cff5a",.35f),0,3f)).transform;
            Labels();
            Frame();
            RefreshHud();
            FabricaReady();
        }
        Vector3 M(string n)=>marks.TryGetValue(n,out var t)?t.position:Vector3.zero;

        // Portrait framing: keep the whole diorama in view on narrower screens.
        int lastW,lastH;
        void Frame(){
            lastW=Screen.width;lastH=Screen.height;
            const float baseFov=24,baseAspect=1080f/2340f;
            float aspect=cam.aspect;
            cam.fieldOfView=aspect>=baseAspect?baseFov:2*Mathf.Atan(Mathf.Tan(baseFov*Mathf.Deg2Rad/2)*baseAspect/aspect)*Mathf.Rad2Deg;
            foreach(var l in labels.Values)l.root.rotation=Quaternion.LookRotation(l.root.position-cam.transform.position,cam.transform.up);
        }

        // ---------- Coins ----------
        class Coin{
            public Transform t;public TrailRenderer trail;public Vector3[] pts=new Vector3[16];
            public int seg,state;public float time,dur,vy,spin,yaw,yawSpeed,rest;public bool fall;
            public Vector3 a,b,axis;public Quaternion rot;
        }
        readonly List<Coin> live=new();
        readonly Stack<Coin> free=new();
        const int MaxCoins=90;
        float autoAcc,manualCool,holdAcc;

        Coin Take(){
            if(free.Count>0){var c=free.Pop();c.t.gameObject.SetActive(true);return c;}
            if(live.Count>=MaxCoins)return null;
            var go=Instantiate(coinModel,transform);go.name="Coin";go.transform.localScale=Vector3.one*.72f;
            foreach(var r in go.GetComponentsInChildren<MeshRenderer>()){
                var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++)ms[i]=Clean(ms[i]?ms[i].name:"").Contains("Star")?starMat:coinMat;r.sharedMaterials=ms;
                r.shadowCastingMode=ShadowCastingMode.On;
            }
            var tr=go.AddComponent<TrailRenderer>();tr.sharedMaterial=trailMat;tr.time=.16f;tr.minVertexDistance=.05f;
            tr.widthCurve=new AnimationCurve(new Keyframe(0,.2f),new Keyframe(1,0));tr.shadowCastingMode=ShadowCastingMode.Off;tr.receiveShadows=false;
            var gr=new Gradient();gr.SetKeys(new[]{new GradientColorKey(Color.white,0),new GradientColorKey(Color.white,1)},new[]{new GradientAlphaKey(1,0),new GradientAlphaKey(0,1)});tr.colorGradient=gr;
            return new Coin{t=go.transform,trail=tr};
        }
        void Release(Coin c){c.trail.Clear();c.trail.emitting=false;c.t.gameObject.SetActive(false);free.Push(c);}

        bool ManualFire(){
            if(manualCool>0)return false;
            manualCool=.11f;return Fire();
        }
        bool Fire(){
            var c=Take();if(c==null)return false;
            live.Add(c);
            // Each coin takes its own line through the wide machines; the pin board keeps it in the gaps.
            float trayOff=Random.Range(-.35f,.35f),beltOff=Random.Range(-.45f,.45f);
            var trayAcross=Vector3.Cross(Vector3.up,(route[3]-route[1]).normalized);
            for(int i=0;i<route.Length;i++){
                var p=route[i];
                if(i>=1&&i<=3)p+=trayAcross*trayOff*(i==3?.6f:1);
                else if(i==4||i==5)p+=beltSide*beltOff;
                else if(i>=6&&i<route.Length-1)p+=new Vector3(Random.Range(-.03f,.03f),0,Random.Range(-.03f,.03f));
                else if(i==route.Length-1)p+=new Vector3(Random.Range(-.45f,.45f),Random.Range(-.08f,.12f),Random.Range(-.3f,.3f));
                c.pts[i]=p;
            }
            c.state=0;c.rot=Quaternion.LookRotation(fireDir)*Quaternion.Euler(90,0,0);c.yaw=Random.Range(0,360f);
            c.t.SetPositionAndRotation(c.pts[0],c.rot);
            c.trail.Clear();c.trail.emitting=true;
            Begin(c,0,0);
            recoil=1;flash.gameObject.SetActive(true);flashAge=0;
            snd.Play(snd.fire,.45f,Random.Range(.93f,1.07f));
            return true;
        }
        void Begin(Coin c,int i,float carry){
            c.seg=i;c.a=c.pts[i];c.b=c.pts[i+1];c.time=carry;
            float drop=c.a.y-c.b.y;
            c.fall=drop>.35f;
            if(c.fall){
                c.vy=i==0?-2.5f:1.4f;
                c.dur=(c.vy+Mathf.Sqrt(c.vy*c.vy+2*G*drop))/G;
                c.axis=Random.onUnitSphere;c.spin=Random.Range(380f,820f);
            }else{
                float speed=i==4?BeltSpeed:i<=2?2.3f:1.9f;
                c.dur=Vector3.Distance(c.a,c.b)/speed;
                c.yawSpeed=i==4?0:Random.Range(-260f,260f);
            }
        }
        void Step(Coin c,float dt){
            if(c.state==1){c.rest-=dt;if(c.rest<=0){c.state=2;c.rest=.7f;}return;}
            if(c.state==2){c.rest-=dt;c.t.position+=Vector3.down*dt*.45f;if(c.rest<=0){live.Remove(c);Release(c);}return;}
            c.time+=dt;
            float t=Mathf.Min(c.time,c.dur),u=c.dur>0?t/c.dur:1;
            Vector3 pos=Vector3.Lerp(c.a,c.b,u);
            if(c.fall){
                pos.y=c.a.y+c.vy*t-G*.5f*t*t;
                c.rot=Quaternion.AngleAxis(c.spin*dt,c.axis)*c.rot;
            }else{
                // Chevrons give the coin a little hop; on the belt it rides still.
                if(c.seg<=2)pos.y+=Mathf.Abs(Mathf.Sin(u*Mathf.PI*4))*.035f;
                c.yaw+=c.yawSpeed*dt;
                c.rot=Quaternion.Slerp(c.rot,Quaternion.Euler(0,c.yaw,0),1-Mathf.Exp(-dt*16));
            }
            c.t.SetPositionAndRotation(pos,c.rot);
            if(c.time<c.dur)return;
            int at=c.seg+1;
            Arrive(c,at);
            if(at>=route.Length-1){
                c.state=1;c.rest=2.6f;c.trail.emitting=false;
                c.t.rotation=Quaternion.Euler(Random.Range(-12f,12f),c.yaw,Random.Range(-12f,12f));
            }else Begin(c,at,c.time-c.dur);
        }
        void Arrive(Coin c,int at){
            var p=c.pts[at];
            switch(at){
                case 1:case 4:case 6:snd.Clink(.5f);break;
                case 3:Pay("A",p+Vector3.up*.5f,s.a*CoinValue);break;
                case 5:Pay("B",p+Vector3.up*.5f,s.b*CoinValue);break;
                case 7:case 8:case 9:snd.Play(snd.tick,.22f,Random.Range(.9f,1.2f));break;
                case 10:Pay("D",p+Vector3.up*.5f,s.d*CoinValue);break;
                default:
                    if(at==route.Length-1){
                        Pay("Cart",route[at]+Vector3.up*1.1f,CoinValue);cartPulse=1;
                        Spark(p+Vector3.up*.3f);
                        if(Time.time-lastCash>.12f){lastCash=Time.time;snd.Play(snd.cash,.4f,Random.Range(.96f,1.06f));}else snd.Clink(.4f);
                    }
                    break;
            }
        }
        float lastCash;

        // ---------- Money ----------
        void Pay(string key,Vector3 at,double amount){
            if(amount<=0)return;
            s.money+=amount;s.stageEarned+=amount;s.total+=amount;dirty=hudDirty=true;
            Pop(key,at,amount);
            Punch(hud.money,.08f);
            if(labels.TryGetValue(key,out var l))Punch3D(l.root,.12f);
            if(s.stageEarned>=Goal(s.stage))StageUp();
        }
        void StageUp(){
            s.stageEarned-=Goal(s.stage);s.stage++;dirty=hudDirty=true;
            Save();
            snd.Play(snd.stage,.6f);Vibrate("40,60,40,60,90");
            hud.banner.text="Fase "+s.stage+"!";bannerAge=0;
            // A shower of coins on the house to celebrate.
            showers+=10;
            for(int i=0;i<10;i++)Spark(route[route.Length-1]+new Vector3(Random.Range(-1f,1f),Random.Range(.3f,1.8f),Random.Range(-.7f,.7f)));
        }
        int showers;float showerAcc,bannerAge=99;

        void Buy(Machine m,Label l){
            if(Maxed(m)){snd.Play(snd.deny,.4f);return;}
            double price=PriceOf(m);
            if(s.money<price){
                snd.Play(snd.deny,.45f);
                if(l!=null)shakes[l.root]=0;else Punch(m==Machine.Valor?hud.valor:hud.rapid,-.06f);
                Punch(hud.money,.12f);
                return;
            }
            s.money-=price;
            switch(m){
                case Machine.A:s.a++;break;case Machine.B:s.b++;break;case Machine.D:s.d++;break;
                case Machine.E:s.e=true;break;case Machine.Valor:s.value++;break;case Machine.Rapid:s.rapid++;break;
            }
            dirty=hudDirty=true;Save();
            snd.Play(snd.buy,.55f);Vibrate("25");
            if(l!=null){Punch3D(l.root,.3f);for(int i=0;i<4;i++)Spark(l.root.position+Random.insideUnitSphere*.5f);}
            else Punch(m==Machine.Valor?hud.valor:hud.rapid,.15f);
            RefreshLabels();
        }

        // ---------- Labels over the machines ----------
        class Label{public Machine m;public Transform root;public TextMeshPro price,badge;public MeshRenderer pill;public GameObject badgeGo;}
        readonly Dictionary<string,Label> labels=new();
        void Labels(){
            var pillMesh=PillMesh(new Vector2(1.25f,.5f),.07f,.025f);var edgeMesh=PillMesh(new Vector2(1.32f,.57f),.04f,.015f);
            var badgeMesh=PillMesh(new Vector2(.78f,.36f),.05f,.02f);
            void Add(string key,Machine m){
                var root=new GameObject("Label "+key).transform;root.SetParent(transform,false);root.position=M("Label_"+key);
                var l=new Label{m=m,root=root};
                l.pill=Child("Pill",pillMesh,pillOn,root,Vector3.zero);
                Child("Pill Edge",edgeMesh,pillEdge,root,new Vector3(0,-.03f,.05f));
                l.price=Text3D("Price",root,new Vector3(0,.01f,-.12f),.36f,Color.white,textLabel);
                l.badgeGo=new GameObject("Badge");l.badgeGo.transform.SetParent(root,false);l.badgeGo.transform.localPosition=new Vector3(0,.5f,0);
                Child("Badge Pill",badgeMesh,pillGold,l.badgeGo.transform,Vector3.zero);
                l.badge=Text3D("Badge Text",l.badgeGo.transform,new Vector3(0,.0f,-.1f),.26f,Hex("5a2a00"),textHud);
                var col=root.gameObject.AddComponent<BoxCollider>();col.size=new Vector3(1.5f,1.3f,.4f);col.center=new Vector3(0,.2f,0);
                labels[key]=l;
            }
            Add("A",Machine.A);Add("B",Machine.B);Add("D",Machine.D);Add("E",Machine.E);
            RefreshLabels();
        }
        void RefreshLabels(){
            foreach(var l in labels.Values){
                if(l.m==Machine.E&&s.e){l.price.text="x2";l.pill.sharedMaterial=pillGold;l.price.color=Hex("5a2a00");l.badgeGo.SetActive(false);continue;}
                double price=PriceOf(l.m);
                l.price.text="$ "+Fmt(price);
                l.pill.sharedMaterial=s.money>=price?pillOn:pillOff;
                int lv=LevelOf(l.m);
                l.badgeGo.SetActive(lv>0&&l.m!=Machine.E);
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
            var t=popPool.Count>0?popPool.Pop():Text3D("Pop",transform,Vector3.zero,.5f,Hex("7dff6a"),textPop);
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
        void Punch3D(Transform t,float amount)=>Punch(t,amount);
        float flashAge=9;

        // ---------- Loop ----------
        void Update(){
            float dt=Mathf.Min(Time.deltaTime,.05f*Time.timeScale);
            if(Screen.width!=lastW||Screen.height!=lastH)Frame();
            manualCool-=dt;
            Input_();
            autoAcc+=Rate*dt;while(autoAcc>=1){autoAcc-=1;Fire();}
            if(hud.dropButton.held&&hud.dropButton.heldFor>.25f){holdAcc+=dt*6;while(holdAcc>=1){holdAcc-=1;Fire();}}else holdAcc=0;
            if(showers>0){showerAcc+=dt*8;while(showerAcc>=1&&showers>0){showerAcc-=1;showers--;Fire();}}
            for(int i=live.Count-1;i>=0;i--)Step(live[i],dt);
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
                foreach(var l in labels.Values)if(hit.collider.transform==l.root){Buy(l.m,l);return;}
            }
            ManualFire();
        }
        void Machines(float dt){
            // Belt: the cleats run toward the camera and wrap around at the far roller.
            float span=cleatMax-cleatMin;
            foreach(var c in cleats){
                c.position+=beltDir*BeltSpeed*dt;
                float d=Vector3.Dot(c.position,beltDir);if(d>cleatMax)c.position-=beltDir*span;
            }
            foreach(var r in rollers)r.Rotate(rollerAxis,BeltSpeed/.14f*Mathf.Rad2Deg*dt,Space.World);
            // Cannon recoil.
            recoil=Mathf.MoveTowards(recoil,0,dt*7);
            float k=recoil*recoil;
            foreach(var (t,rest) in cannon)t.position=rest-fireDir*.16f*k;
        }
        void Effects(float dt){
            var camRot=cam.transform.rotation;
            flashAge+=dt;
            if(flash.gameObject.activeSelf){
                float a=Mathf.Clamp01(1-flashAge/.12f);
                if(a<=0)flash.gameObject.SetActive(false);
                else{flash.rotation=camRot;flash.localScale=Vector3.one*(.8f+.7f*(1-a));SetColor(flash.GetComponent<Renderer>(),Hex("ffd27a",2.5f*a));}
            }
            cartPulse=Mathf.MoveTowards(cartPulse,0,dt*3);
            cartGlow.rotation=camRot;SetColor(cartGlow.GetComponent<Renderer>(),Hex("3cff5a",.3f+.6f*cartPulse));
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
                var (amount,age,rest)=punches[t];age+=dt;
                float w=amount*Mathf.Exp(-age*9)*Mathf.Cos(age*28);
                t.localScale=rest*(1+w);
                if(age>.6f){t.localScale=rest;punches.Remove(t);}else punches[t]=(amount,age,rest);
            }
            var sk=new List<Transform>(shakes.Keys);
            foreach(var t in sk){
                float age=shakes[t]+dt;
                var l=FindLabel(t);if(l!=null)l.pill.transform.localPosition=new Vector3(Mathf.Sin(age*60)*.06f*Mathf.Exp(-age*8),0,0);
                if(age>.4f){if(l!=null)l.pill.transform.localPosition=Vector3.zero;shakes.Remove(t);}else shakes[t]=age;
            }
            if(bannerAge<3){
                bannerAge+=dt;
                float a=bannerAge<.25f?bannerAge/.25f:bannerAge>2.2f?Mathf.Clamp01(1-(bannerAge-2.2f)/.5f):1;
                hud.bannerGroup.alpha=a;hud.bannerGroup.transform.localScale=Vector3.one*(1+.25f*Mathf.Exp(-bannerAge*10));
            }
        }
        Label FindLabel(Transform t){foreach(var l in labels.Values)if(l.root==t)return l;return null;}
        void SetColor(Renderer r,Color c){r.GetPropertyBlock(mpb);mpb.SetColor("_Color",c);r.SetPropertyBlock(mpb);}

        void RefreshHud(){
            hud.stageText.text="Fase "+s.stage;
            double goal=Goal(s.stage);
            float f=Mathf.Clamp01((float)(s.stageEarned/goal));
            hud.fill.sizeDelta=new Vector2(Mathf.Lerp(42,FactoryHud.BarWidth,f),42);
            hud.barText.text=Fmt(s.stageEarned)+" / "+Fmt(goal);
            hud.moneyText.text=Fmt(s.money);
            hud.rateText.text=s.rapid==0?"toque para soltar":"auto "+Dec(Rate)+" moedas/s";
            Upgrade(Machine.Valor,hud.valorPrice,hud.valorLevel,hud.valorTag);
            Upgrade(Machine.Rapid,hud.rapidPrice,hud.rapidLevel,hud.rapidTag);
        }
        void Upgrade(Machine m,TextMeshProUGUI price,TextMeshProUGUI level,UnityEngine.UI.Image tag){
            level.text=(m==Machine.Valor?s.value:s.rapid).ToString();
            if(Maxed(m)){price.text="MÁX";tag.color=Hex("ffc21a");return;}
            double p=PriceOf(m);price.text="$ "+Fmt(p);
            tag.color=s.money>=p?Hex("3fd250"):Hex("8a9a90");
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
        void Load(){
            var json=PlayerPrefs.GetString(SaveKey,"");
            if(!string.IsNullOrEmpty(json)){try{JsonUtility.FromJsonOverwrite(json,s);}catch{s=new State();}}
            if(s.value<1)s.value=1;if(s.stage<1)s.stage=1;
        }
        void Save(){dirty=false;PlayerPrefs.SetString(SaveKey,JsonUtility.ToJson(s));PlayerPrefs.Save();}
        void OnApplicationPause(bool p){if(p)Save();}
        void OnApplicationQuit(){Save();}
    }
}
