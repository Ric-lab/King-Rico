using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.UI;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    // The pilot piece line, opened with ?linha=1 in the same build as the coin factory (which it leaves alone).
    // LineSim holds the rules; this draws them on the machines modelled in game/Art/factory.py (build_line) with
    // the goods of game/Art/goods.py, and plays each sound on the frame its contact happens (GPT's cue sheet, #31):
    //   crusher  hopper edge 316 ms, impact 656 ms (rock 119 ms)
    //   claw     closes 551-786 ms, latch 83 ms; next cycle touches the lava at 648 ms
    //   foundry  pours at the start of the next cycle, quench hiss 259 ms, metal tick when the bar settles
    //   oven     press hit at 437 ms; paint sprays 211-478 ms of the next cycle; the piece lands at 782 ms
    // The line's stock is its own: it never touches the coin wallet. Fictional goods only.
    public partial class LineGame : MonoBehaviour {
        public const string SaveKey="kr.linha.v1";
        // A little farther than the coin stages, so the Park's wheel fits beside the line.
        const float CamDistance=39.6f;
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void FabricaVibrate(string pattern);
#else
        static void FabricaVibrate(string pattern){}
#endif
        static void Vibrate(string p){try{FabricaVibrate(p);}catch{}}

        readonly LineSim sim=new();
        GameObject[] cleanSilver;
        int nextSilver;
        Camera cam;Shader toy,glow;FactorySound snd;FactoryHud hud;GameObject[] goods;Transform root;
        readonly Dictionary<string,Material> mats=new();
        MaterialPropertyBlock mpb;

        Vector3 muzzle,hopper,nip,chuteTop,chuteOut,clawHome,clawOver,lavaIn,spout,ovenIn,ovenOut,plate,nozzle;
        readonly Vector3[] slot=new Vector3[12],rackAt=new Vector3[4],bin=new Vector3[4];
        Vector3 xAxis,yAxis,rail;

        Transform carriage,head,jawA,jawB,lavaSurf,door,press,paintNozzle,paintPlate,cable;
        Vector3 carRest,headRest,jawARest,jawBRest,doorRest,pressRest,nozzleRest,lavaRest;Quaternion plateRest;
        readonly List<(Transform t,Quaternion rest,float sign)> rollers=new();
        readonly List<(Transform t,Vector3 rest)> cannon=new();
        Renderer[] lavaR;
        float carX,carStart,rollAngle,plateAngle,dTray,dLava;

        // Goods on the line.
        Transform raw,clean;bool crushHit,crushEdge;                          // the crusher's job
        readonly List<Transform> trayItems=new();
        readonly Transform[] pair=new Transform[2];bool latched,released;     // the claw's pair
        Transform pourBar;bool hissed,ticked;                                 // the foundry's job
        readonly List<Transform> rackItems=new();
        Transform[] mouldBars;Transform mouldPiece;int mouldShape;bool pressed; // the oven's job
        Transform paintPiece;int paintShape;bool sprayed,coloured,landed;     // the paint booth's job
        readonly List<Transform>[] binItems={new(),new(),new(),new()};
        // The Park: the Ferris wheel's plot (sockets glow for the pieces in stock) and the wheel, built with one of each.
        RectTransform buildHolder;
        Transform wheelGroup,wheelRim;Vector3 hubLocal,axleLocal;Quaternion rimRest;float wheelAngle,buildAge=-1;
        readonly List<(Transform t,Vector3 rest)> gondolas=new();
        readonly Renderer[][] socketR=new Renderer[4][];readonly Vector3[] socketAt=new Vector3[4];
        readonly Transform[] socketPiece=new Transform[4];readonly Vector3[] flyFrom=new Vector3[4];readonly bool[] seated=new bool[4];bool raised;
        int lastWheel;string lastLog="";float saveTimer,holdAcc;bool dirty;

        static readonly string[] PieceMat={"KR_PieceRed","KR_PieceYellow","KR_PieceBlue","KR_PieceGreen"};
        static readonly string[] PieceGlow={"ff4a60","ffd23a","3a9aff","3ae060"};
        Material[] sprayMat;Material sparkMat,lavaSpark;

        public void Begin(FactoryGame host,Transform line){
            cleanSilver=host.cleanSilver;
            nextSilver=0;
            cam=host.cam;toy=host.toy;glow=host.glow;goods=host.goods;root=line;
            mpb=new MaterialPropertyBlock();
            line.localPosition=Vector3.zero;line.gameObject.SetActive(true);
            Read();
            sparkMat=Glow(glow,Hex("ffe9a0",3f),2,4f);lavaSpark=Glow(glow,Hex("ff8a2a",3f),2,3f);
            sprayMat=new Material[4];for(int k=0;k<4;k++)sprayMat[k]=Glow(glow,Hex(PieceGlow[k],1.8f),2,3f);

            // Camera: the same angle as the coin stages, aimed at the line.
            var target=M("L_Cam");var dir=-cam.transform.forward;
            cam.transform.position=target+dir*CamDistance;cam.transform.LookAt(target,Vector3.up);
            Frame();
            // Cool the distant park independently of the coin game.
            var landscape=new Dictionary<string,string>{
                {"KR_Grass","429d80"},{"KR_GrassAlt","40987d"},{"KR_Hill","60a598"},
                {"KR_Leaf","328977"},{"KR_LeafAlt","5dad87"}
            };
            foreach(var r in host.factory.GetComponentsInChildren<MeshRenderer>()){
                var ms=r.sharedMaterials;
                for(int i=0;i<ms.Length;i++){
                    if(ms[i]==null||!landscape.TryGetValue(Clean(ms[i].name),out var tint))continue;
                    mpb.Clear();mpb.SetColor("_BaseColor",Hex(tint));r.SetPropertyBlock(mpb,i);
                }
            }

            snd=gameObject.AddComponent<FactorySound>();
            hud=new FactoryHud(cam,host.font,host.textHud,host.textPlain);
            foreach(var n in new[]{"Money Holder","Valor","Valor Shadow","Auto","Auto Shadow","Sacudir","Sacudir Shadow","Sacudir Contact"}){
                var t=hud.root.Find("Safe/"+n);if(t!=null)t.gameObject.SetActive(false);
            }
            hud.dropButton.onPress=()=>Tap();
            hud.dropText.text="SOLTAR";

            // Saved line (?novo=1 starts it fresh, see FactoryGame).
            var json=PlayerPrefs.GetString(SaveKey,"");
            if(!string.IsNullOrEmpty(json)){try{sim.Load(JsonUtility.FromJson<LineSim.Saved>(json));}catch{}}
            for(int i=0;i<sim.tray;i++){var c=Spawn(1);c.position=slot[i];trayItems.Add(c);}
            for(int i=0;i<sim.rack;i++){var b=Spawn(2);Lay(b,yAxis);b.position=rackAt[i];rackItems.Add(b);}
            for(int k=0;k<4;k++)for(int i=0;i<Mathf.Min(sim.stock[k],3);i++){var p=Piece(k,true);p.position=BinTop(k,i);binItems[k].Add(p);}
            // The build button is the round gold one of the coin factory, moved down beside SOLTAR.
            // They move into one holder that is scaled up and breathes (the button itself sinks when pressed).
            var safe=(RectTransform)hud.root.Find("Safe");
            buildHolder=new GameObject("Build Holder",typeof(RectTransform)).GetComponent<RectTransform>();buildHolder.SetParent(safe,false);
            buildHolder.anchorMin=buildHolder.anchorMax=new Vector2(1,0);buildHolder.pivot=new Vector2(.5f,.5f);buildHolder.anchoredPosition=new Vector2(-925,437);buildHolder.sizeDelta=Vector2.zero;
            foreach(var n in new[]{"Sacudir Contact","Sacudir Shadow","Sacudir"}){var t=(RectTransform)safe.Find(n);if(t==null)continue;var ap=t.anchoredPosition;t.SetParent(buildHolder,false);t.anchorMin=t.anchorMax=new Vector2(.5f,.5f);t.anchoredPosition=ap-new Vector2(-150,420);t.gameObject.SetActive(true);}
            buildHolder.gameObject.SetActive(false);
            hud.shakeText.text="CONSTRUIR";hud.shakeText.fontSize=34;hud.shakeWait.fillAmount=0;
            hud.shakeButton.onPress=()=>BuildWheel();
            wheelGroup.gameObject.SetActive(sim.built);
            if(sim.built)for(int k=0;k<4;k++){socketPiece[k]=Piece(k,true);socketPiece[k].position=socketAt[k];}
            WorkshopUI(safe);
            lastWheel=sim.Wheel;
            sim.boundary=Boundary;
            Hud();
            Debug.Log("KR_LINE start "+sim);
        }

        // ---------- Model ----------
        Transform Find(string name){foreach(var t in root.GetComponentsInChildren<Transform>(true))if(Clean(t.name)==name)return t;return null;}
        Vector3 M(string name){var t=Find(name);if(t==null){Debug.LogWarning("KR_LINE missing "+name);return Vector3.zero;}return t.position;}
        void Read(){
            muzzle=M("L_Muzzle");hopper=M("L_Hopper");nip=M("L_Nip");chuteTop=M("L_ChuteTop");chuteOut=M("L_ChuteOut");
            clawHome=M("L_ClawHome");clawOver=M("L_ClawOver");lavaIn=M("L_LavaIn");spout=M("L_Spout");
            ovenIn=M("L_OvenIn");ovenOut=M("L_OvenOut");plate=M("L_Plate");nozzle=M("L_Nozzle");
            for(int i=0;i<12;i++)slot[i]=M($"L_Slot{i:00}");
            for(int i=0;i<4;i++){rackAt[i]=M($"L_Rack{i}");bin[i]=M($"L_Bin{i}");}
            xAxis=(slot[1]-slot[0]).normalized;yAxis=(slot[2]-slot[0]).normalized;
            rail=clawOver-clawHome;
            carriage=Find("ClawCarriage");head=Find("ClawHead");jawA=Find("ClawJawA");jawB=Find("ClawJawB");
            lavaSurf=Find("LavaSurface");door=Find("OvenDoor");press=Find("OvenPress");paintNozzle=Find("PaintNozzle");paintPlate=Find("PaintPlate");
            carRest=carriage.position;headRest=head.position;jawARest=jawA.position;jawBRest=jawB.position;
            doorRest=door.position;pressRest=press.position;nozzleRest=paintNozzle.position;plateRest=paintPlate.rotation;lavaRest=lavaSurf.position;
            lavaR=lavaSurf.GetComponentsInChildren<Renderer>();
            foreach(var t in root.GetComponentsInChildren<Transform>(true))if(Clean(t.name)=="CrushRoller")
                rollers.Add((t,t.rotation,Vector3.Dot(t.position-nip,yAxis)>0?1:-1));
            var m0=Find("L_M0_cannon");
            if(m0!=null)foreach(var t in m0.GetComponentsInChildren<Transform>())if(Clean(t.name).StartsWith("Cannon")&&t!=m0)cannon.Add((t,t.localPosition));
            // How far the head drops: jaw tips just under a clean on the tray, and just into the lava.
            float tip=headRest.y-Lowest(jawA);
            dTray=headRest.y-(slot[0].y-.06f+tip);dLava=headRest.y-(lavaIn.y+.18f+tip);
            cable=Cylinder("Claw Cable",Mat("KR_Dark"));
            wheelGroup=Find("L_M9_wheel");wheelRim=Find("WheelRim");
            var hub=M("L_WheelHub");var axle=(M("L_WheelAxle")-hub).normalized;
            var wp=wheelRim.parent;hubLocal=wp.InverseTransformPoint(hub);axleLocal=wp.InverseTransformDirection(axle);rimRest=wheelRim.localRotation;
            foreach(var t in wheelGroup.GetComponentsInChildren<Transform>(true))if(Clean(t.name)=="Gondola")gondolas.Add((t,t.localPosition));
            for(int k=0;k<4;k++){var sk=Find($"PlotSocket{k}");socketR[k]=sk!=null?sk.GetComponentsInChildren<Renderer>():new Renderer[0];socketAt[k]=M($"L_Socket{k}");}
        }
        static float Lowest(Transform t){float y=float.MaxValue;foreach(var r in t.GetComponentsInChildren<Renderer>())y=Mathf.Min(y,r.bounds.min.y);return y;}

        Material Mat(string n){if(!mats.TryGetValue(n,out var m))mats[n]=m=Make(n,toy);return m;}
        Transform Spawn(int k){
            var model=goods[k];
            if(k==1 && cleanSilver!=null && cleanSilver.Length>0){
                model=cleanSilver[nextSilver] ?? model;
                nextSilver=(nextSilver+1)%cleanSilver.Length;
            }
            var go=Instantiate(model,transform);go.transform.localScale=Vector3.one;
            foreach(var r in go.GetComponentsInChildren<MeshRenderer>()){
                var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++)ms[i]=Mat(Clean(ms[i]?ms[i].name:"KR_OreRaw"));r.sharedMaterials=ms;
                r.shadowCastingMode=ShadowCastingMode.On;
            }
            if(k<2)go.transform.rotation=Random.rotationUniform;
            return go.transform;
        }
        Transform Piece(int k,bool painted){var p=Spawn(3+k);Paint(p,k,painted);Lay(p,Quaternion.AngleAxis(Random.Range(-25f,25f),Vector3.up)*xAxis);return p;}
        void Paint(Transform p,int k,bool painted){
            foreach(var r in p.GetComponentsInChildren<MeshRenderer>()){
                var ms=r.sharedMaterials;for(int i=0;i<ms.Length;i++){var n=Clean(ms[i].name);if(n.StartsWith("KR_Piece")&&n!="KR_PieceDot"||n=="KR_Bar")ms[i]=Mat(painted?PieceMat[k]:"KR_Bar");}r.sharedMaterials=ms;
            }
        }
        // Lays a bar or a piece flat with its long side along d.
        static void Lay(Transform t,Vector3 d){d.y=0;t.rotation=Quaternion.LookRotation(Vector3.Cross(d.normalized,Vector3.up),Vector3.up);}
        Vector3 BinTop(int k,int i)=>bin[k]+Vector3.up*(.02f+.14f*i);

        // ---------- Input ----------
        float impulse;
        void Tap(){
            if(!sim.Manual()){snd.Play(snd.deny,.5f);return;}
            impulse=1;snd.Play(snd.tap,.7f);Vibrate("8");dirty=true;Hud();
        }

        // ---------- Cycle boundaries: hand goods on, start new jobs ----------
        int prevClaw;
        void Boundary(){
            // A slow WebGL frame can skip the last 25 ms of a job.
            if(prevClaw==1&&!latched)Latch();
            if(paintPiece!=null&&!landed)Land(BinTop(paintShape,Mathf.Min(binItems[paintShape].Count,2)));
            // Paint finished: the piece is in its bin.
            if(paintPiece!=null){var list=binItems[paintShape];if(list.Count>=3){Destroy(list[0].gameObject);list.RemoveAt(0);for(int i=0;i<list.Count;i++)list[i].position=BinTop(paintShape,i);}list.Add(paintPiece);paintPiece.position=BinTop(paintShape,list.Count-1);paintPiece=null;}
            Transform made=null;int madeShape=0;
            if(mouldBars!=null){foreach(var b in mouldBars)Destroy(b.gameObject);mouldBars=null;made=mouldPiece;madeShape=mouldShape;mouldPiece=null;}
            if(pourBar!=null){rackItems.Add(pourBar);pourBar.position=rackAt[rackItems.Count-1];Glowing(pourBar,0);pourBar=null;}
            if(prevClaw==2){for(int i=0;i<2;i++)if(pair[i]!=null){Destroy(pair[i].gameObject);pair[i]=null;}}
            if(clean!=null){trayItems.Add(clean);clean=null;}
            if(raw!=null){Destroy(raw.gameObject);raw=null;}

            if(sim.painting&&made!=null){paintPiece=made;paintShape=madeShape;sprayed=coloured=landed=false;}
            if(sim.moulding){mouldBars=rackItems.GetRange(0,4).ToArray();rackItems.RemoveRange(0,4);mouldShape=sim.mouldShape;mouldPiece=Piece(mouldShape,false);mouldPiece.gameObject.SetActive(false);pressed=false;}
            if(sim.pouring){pourBar=Spawn(2);Lay(pourBar,yAxis);pourBar.gameObject.SetActive(false);hissed=ticked=false;}
            if(sim.claw==1&&prevClaw!=1){for(int i=0;i<2;i++){pair[i]=trayItems[0];trayItems.RemoveAt(0);}carStart=carX;latched=false;}
            if(sim.claw==2)released=false;
            if(sim.crushing){raw=Spawn(0);raw.position=muzzle;clean=Spawn(1);clean.gameObject.SetActive(false);crushHit=crushEdge=false;snd.Play(snd.fire,.6f);}
            prevClaw=sim.claw;
            dirty=true;Hud();
            var log=sim.ToString();if(log!=lastLog){lastLog=log;Debug.Log("KR_LINE "+log);}
        }

        // ---------- Frame ----------
        void Update(){
            float dt=Mathf.Min(Time.deltaTime,.05f*Time.timeScale);
            if(hud.dropButton.held&&hud.dropButton.heldFor>.3f){holdAcc+=dt*5;while(holdAcc>=1){holdAcc-=1;Tap();}}else holdAcc=0;
            WorkshopStep(dt);
            sim.Advance(dt);
            float p=sim.Phase;
            Crusher(p,dt);Tray(dt);Claw(p,dt);Lava(p,dt);Oven(p);PaintBooth(p,dt);
            Park(dt);
            Effects(dt);
            saveTimer+=dt;if(dirty&&saveTimer>2){saveTimer=0;Save();}
        }
        static float E(float u){u=Mathf.Clamp01(u);return u*u*(3-2*u);}
        static float Seg(float p,float a,float b)=>Mathf.Clamp01((p-a)/(b-a));
        static Vector3 Arc(Vector3 a,Vector3 b,float u,float h)=>Vector3.Lerp(a,b,u)+Vector3.up*h*4*u*(1-u);

        void Crusher(float p,float dt){
            float spin=40;
            if(raw!=null){
                // Thrown from the cannon; touches the hopper's edge at 316 ms, drops between the rollers.
                if(p<.39f){raw.position=Arc(muzzle,hopper,p/.39f,.9f);raw.Rotate(Vector3.right,500*dt,Space.World);}
                else if(p<.62f){if(!crushEdge){crushEdge=true;snd.Play(snd.thunk,.7f);}raw.position=Vector3.Lerp(hopper,nip,Seg(p,.39f,.62f)*Seg(p,.39f,.62f));}
                else if(p<.81f){raw.position=nip+Random.insideUnitSphere*.025f;spin=260;}
                else if(!crushHit){
                    crushHit=true;snd.Play(snd.rock,.64f);Vibrate("12");
                    raw.gameObject.SetActive(false);clean.gameObject.SetActive(true);
                    for(int i=0;i<6;i++)Spark(nip+Random.insideUnitSphere*.2f,sparkMat,Random.insideUnitSphere*1.2f+Vector3.up);
                }
                if(p>=.62f&&p<.81f)spin=260;
            }
            if(clean!=null&&crushHit){
                if(p<.9f)clean.position=Vector3.Lerp(nip,chuteTop,Seg(p,.81f,.9f));
                else clean.position=Vector3.Lerp(chuteTop,chuteOut,Seg(p,.9f,1));
            }
            rollAngle+=spin*dt;
            foreach(var (t,rest,sign) in rollers)t.rotation=Quaternion.AngleAxis(rollAngle*sign,xAxis)*rest;
            // The cannon kicks back as it throws, then settles.
            impulse=Mathf.Max(0,impulse-dt*5);
            float kick=impulse*impulse*.12f+(raw!=null?.16f*(1-E(p/.29f)):0);var back=(muzzle-hopper).normalized;
            foreach(var (t,rest) in cannon)t.position=t.parent.TransformPoint(rest)+back*kick;
        }

        void Tray(float dt){
            float k=1-Mathf.Exp(-dt*7);
            for(int i=0;i<trayItems.Count;i++)trayItems[i].position=Vector3.Lerp(trayItems[i].position,slot[i],k);
        }

        void Latch(){latched=true;snd.Play(snd.latch,.5f);}
        void Claw(float p,float dt){
            float drop=0,close=0,depth=dTray;
            if(sim.claw==1){
                // Back over the tray, down, and the jaws close on the pair (551-786 ms); the latch clicks at 786.
                carX=Mathf.Lerp(carStart,0,E(p/.3f));
                drop=E(Seg(p,.3f,.68f));close=E(Seg(p,.68f,.97f));
                if(p>=.97f&&!latched)Latch();
            }else if(sim.claw==2){
                // Up, across, down into the lava; the pair touches it at 648 ms and the jaws let go.
                carX=E(Seg(p,.15f,.55f));close=p<.8f?1:1-E(Seg(p,.8f,.88f));
                if(p<.15f)drop=1-E(p/.15f);
                else{depth=dLava;drop=p<.8f?E(Seg(p,.55f,.8f)):1-E(Seg(p,.82f,1));}
                if(p>=.8f&&!released){
                    released=true;snd.Play(snd.blub,.9f);Vibrate("10");
                    for(int i=0;i<8;i++)Spark(lavaIn+Random.insideUnitSphere*.3f,lavaSpark,Random.insideUnitSphere*1.4f+Vector3.up*1.6f);
                    for(int i=0;i<2;i++)if(pair[i]!=null)pair[i].gameObject.SetActive(false);
                }
            }else{carX=Mathf.Lerp(carX,0,1-Mathf.Exp(-dt*3));}
            var car=carRest+rail*carX;carriage.position=car;
            var h=headRest+(car-carRest)+Vector3.down*(drop*depth);head.position=h;
            var side=rail.normalized;float shut=close*.11f;
            jawA.position=jawARest+(h-headRest)-side*Mathf.Sign(Vector3.Dot(jawARest-headRest,side))*shut;
            jawB.position=jawBRest+(h-headRest)-side*Mathf.Sign(Vector3.Dot(jawBRest-headRest,side))*shut;
            var top=car+Vector3.down*.32f;var bottom=h;var len=Mathf.Max(.01f,top.y-bottom.y);
            cable.position=(top+bottom)/2;cable.localScale=new Vector3(.05f,len/2,.05f);
            // The pair rests on the tray, is pulled into the jaws as they shut, then rides with the head.
            var lift=slot[0].y-headRest.y+dTray;var across=Vector3.Cross(side,Vector3.up).normalized;
            for(int i=0;i<2;i++){
                if(pair[i]==null||!pair[i].gameObject.activeSelf)continue;
                var held=h+Vector3.up*lift+across*(i==0?.15f:-.15f);
                if(sim.claw==1&&p<.68f)pair[i].position=Vector3.Lerp(pair[i].position,slot[i],1-Mathf.Exp(-dt*7));
                else if(sim.claw==1)pair[i].position=Vector3.Lerp(pair[i].position,held,E(Seg(p,.68f,.97f)));
                else pair[i].position=held;
            }
        }

        float emberTime;
        readonly Transform[] eddies=new Transform[5];
        void Lava(float p,float dt){
            // Pools of heat fold back into the surface. Reuse the five glows.
            for(int i=0;i<eddies.Length;i++){
                var t=eddies[i];
                if(t==null)t=eddies[i]=Quad("Molten",sparkMat).transform;
                float angle=Time.time*.86f+i*2.4f;
                float swell=.5f+.5f*Mathf.Sin(Time.time*4+i*1.7f);
                float radius=.09f+.08f*i;
                t.position=lavaIn+Vector3.up*(.045f+lavaSurf.position.y-lavaRest.y)
                    +radius*(xAxis*Mathf.Cos(angle)+yAxis*Mathf.Sin(angle));
                t.rotation=Quaternion.LookRotation(Vector3.down);
                t.localScale=Vector3.one*(.14f+.42f*swell);
            }
            emberTime-=dt;
            if(emberTime<=0){
                emberTime=Random.Range(.09f,.22f);
                var d=Random.insideUnitCircle*.54f;
                Spark(lavaIn+xAxis*d.x+yAxis*d.y,lavaSpark,Vector3.up*Random.Range(1f,2f),.15f);
            }
            // The lava breathes; it swells while a bar pours.
            float pour=sim.pouring?Mathf.Sin(Mathf.Clamp01(p/.4f)*Mathf.PI):0;
            lavaSurf.position=lavaRest+Vector3.up*(Mathf.Sin(Time.time*2.2f)*.012f+pour*.04f);
            float k=.85f+.2f*Mathf.Sin(Time.time*3.1f)+pour*.9f+(sim.metal?.3f:0);
            mpb.Clear();mpb.SetColor("_EmissionColor",Hex("ff3000",k));foreach(var r in lavaR)r.SetPropertyBlock(mpb);
            if(pourBar!=null){
                if(p<.2f){pourBar.gameObject.SetActive(false);return;}
                pourBar.gameObject.SetActive(true);
                var to=rackAt[Mathf.Min(rackItems.Count,3)];
                // Out of the spout, down onto the rack; quench hiss at 259 ms, a metal tick when it settles.
                pourBar.position=p<.6f?Arc(spout,to,Seg(p,.2f,.6f),.25f):to;
                float bounce=Seg(p,.6f,.86f);
                pourBar.position+=Vector3.up*(.09f*Mathf.Sin(bounce*Mathf.PI)*(1-bounce));
                if(p>=.32f&&!hissed){hissed=true;snd.Play(snd.hiss,.36f);}
                if(p>=.6f&&!ticked){ticked=true;snd.Play(snd.tick,.68f,.85f+.1f*rackItems.Count);}
                Glowing(pourBar,1-Seg(p,.32f,.95f));
            }
        }
        void Glowing(Transform t,float heat){
            mpb.Clear();mpb.SetColor("_EmissionColor",Hex("ff6a10",2.4f*heat));
            foreach(var r in t.GetComponentsInChildren<Renderer>())r.SetPropertyBlock(heat>0?mpb:null);
        }

        void Oven(float p){
            float open=0,ram=0;
            if(mouldBars!=null){
                // The four bars sink into the roof, the press thumps at 437 ms, the door lifts and the piece comes out.
                for(int i=0;i<4;i++){float start=.083f*i;var u=Seg(p,start,start+.20f);
                    mouldBars[i].position=Arc(rackAt[i],ovenIn,u,.12f);
                    mouldBars[i].localScale=Vector3.one*(1-E(Seg(u,.42f,1)));}
                ram=p<.45f?0:p<.54f?E(Seg(p,.45f,.54f)):1-E(Seg(p,.6f,.9f));
                if(p>=.54f&&!pressed){pressed=true;snd.Play(snd.thump,1);Vibrate("16");for(int i=0;i<5;i++)Spark(ovenIn+Random.insideUnitSphere*.2f,lavaSpark,Random.insideUnitSphere*1f+Vector3.up*1.4f);}
                open=E(Seg(p,.6f,.8f));
                if(p>=.8f){mouldPiece.gameObject.SetActive(true);mouldPiece.position=Vector3.Lerp(ovenOut+yAxis*.5f,ovenOut,E(Seg(p,.8f,1)));}
            }
            if(paintPiece!=null&&sim.Phase<.3f)open=Mathf.Max(open,1-E(Seg(sim.Phase,.1f,.3f)));
            door.position=doorRest+Vector3.up*open*.5f;
            press.position=pressRest+Vector3.down*ram*.13f;
        }

        void Land(Vector3 to){landed=true;Pop(paintPiece);snd.Play(snd.note,1,1+.055f*sim.Wheel);Vibrate("10,40,10");for(int i=0;i<8;i++)Spark(to+Vector3.up*.2f,sprayMat[paintShape],Random.insideUnitSphere*1.2f+Vector3.up*1.4f);}
        void PaintBooth(float p,float dt){
            float jig=0,turn=8;
            if(paintPiece!=null){
                // Onto the turntable, sprayed 211-478 ms in its colour, then it hops into its bin and lands at 782 ms.
                if(p<.26f)paintPiece.position=Arc(ovenOut,plate,E(p/.26f),.4f);
                else if(p<.62f){paintPiece.position=plate;turn=320;
                    if(p<.59f){jig=1;if(!sprayed){sprayed=true;snd.Play(snd.spray,.8f);}if(Random.value<.7f)Spark(nozzle,sprayMat[paintShape],(plate-nozzle).normalized*2.2f+Random.insideUnitSphere*.5f,.25f);}
                    if(p>=.45f&&!coloured){coloured=true;Paint(paintPiece,paintShape,true);Pop(paintPiece);}
                    paintPiece.rotation=Quaternion.AngleAxis(turn*dt,Vector3.up)*paintPiece.rotation;
                }else{
                    var to=BinTop(paintShape,Mathf.Min(binItems[paintShape].Count,2));
                    if(p<.965f)paintPiece.position=Arc(plate,to,Seg(p,.62f,.965f),1.1f);
                    else{paintPiece.position=to;if(!landed){Land(to);}}
                }
            }
            plateAngle+=turn*dt;paintPlate.rotation=Quaternion.AngleAxis(plateAngle,Vector3.up)*plateRest;
            paintNozzle.position=nozzleRest+(jig>0?Random.insideUnitSphere*.015f:Vector3.zero);
        }

        // ---------- The Park ----------
        void BuildWheel(){
            if(buildAge>=0||!sim.Build()){snd.Play(snd.deny,.5f);return;}
            Save();snd.Play(snd.buy,1);Vibrate("12");
            // One piece of each colour leaves the top of its bin for its socket on the plot.
            for(int k=0;k<4;k++){
                var list=binItems[k];flyFrom[k]=list.Count>0?list[list.Count-1].position:bin[k];
                foreach(var b in list)Destroy(b.gameObject);list.Clear();
                for(int i=0;i<Mathf.Min(sim.stock[k],3);i++){var p=Piece(k,true);p.position=BinTop(k,i);list.Add(p);}
                socketPiece[k]=Piece(k,true);socketPiece[k].position=flyFrom[k];seated[k]=false;
            }
            buildAge=0;raised=false;Hud();
            Debug.Log("KR_LINE build "+sim);
        }
        void Park(float dt){
            if(buildAge>=0){
                buildAge+=dt;
                for(int k=0;k<4;k++){
                    float u=Mathf.Clamp01((buildAge-.15f*k)/.6f);
                    socketPiece[k].position=Arc(flyFrom[k],socketAt[k],E(u),1.2f);
                    if(u>=1&&!seated[k]){seated[k]=true;snd.Play(snd.note,.9f,1+.12f*k);for(int i=0;i<5;i++)Spark(socketAt[k]+Vector3.up*.15f,sprayMat[k],Random.insideUnitSphere*1f+Vector3.up*1.2f);}
                }
                // The wheel rises out of the plot with a little overshoot, as the stages assemble.
                float r=buildAge-1.15f;
                if(r>=0){
                    if(!raised){raised=true;wheelGroup.gameObject.SetActive(true);snd.Play(snd.stage,1);Vibrate("20,60,20,60,40");hud.banner.text="Roda-gigante!";bannerAge=0;}
                    float e=Mathf.Clamp01(r/.7f);float sc=e<1?1-Mathf.Pow(1-e,3)*Mathf.Cos(e*9f):1;
                    wheelGroup.localScale=new Vector3(1,Mathf.Max(.01f,sc),1);
                    if(r>.7f){wheelGroup.localScale=Vector3.one;buildAge=-1;Hud();}
                }
            }
            if(wheelGroup.gameObject.activeSelf){
                // The rim turns; each cabin rides on it and stays upright.
                wheelAngle+=16*dt;var q=Quaternion.AngleAxis(wheelAngle,axleLocal);
                wheelRim.localRotation=q*rimRest;
                foreach(var (t,rest) in gondolas)t.localPosition=hubLocal+q*(rest-hubLocal);
            }
            // Before the wheel is built, each socket glows while its piece is in stock.
            for(int k=0;k<4;k++){
                bool on=!sim.built&&sim.stock[k]>0;
                mpb.Clear();mpb.SetColor("_EmissionColor",Hex(PieceGlow[k],.35f+.3f*Mathf.Sin(Time.time*4+k)));
                foreach(var r in socketR[k])r.SetPropertyBlock(on?mpb:null);
            }
            bool can=sim.CanBuild&&buildAge<0;
            if(buildHolder.gameObject.activeSelf!=can)buildHolder.gameObject.SetActive(can);
            // Big enough for an old hand, and breathing so it is seen.
            if(can)buildHolder.localScale=Vector3.one*1.32f*(1+.05f*Mathf.Sin(Time.time*5));
        }

        // ---------- HUD ----------
        void Hud(){
            RefreshShop();
            if(lastStage!=W.stage){lastStage=W.stage;hud.banner.text=$"Fase {W.stage}";bannerAge=0;}
            hud.stageText.text=sim.built?$"Peças {sim.Delivered%4}/4":$"Roda {sim.Wheel}/4";
            int bars=sim.moulding||sim.painting?4:sim.rack;
            hud.SetFill(bars*.25f);
            hud.barText.text=sim.painting?"Pintando":sim.moulding?"Moldando":$"Barras {bars}/4";
            hud.rateText.text=sim.queue>0?$"Fila  {sim.queue}":"Segure";
            if(!sim.built&&sim.Wheel==4&&lastWheel<4){hud.banner.text="Pode construir!";bannerAge=0;snd.Play(snd.stage,.9f);Vibrate("20,60,20,60,40");}
            lastWheel=sim.Wheel;
        }
        float bannerAge=9;

        // ---------- Effects ----------
        class Fx{public Transform t;public Material m;public float age,life,size;public Vector3 v;}
        readonly List<Fx> fx=new();readonly Dictionary<Transform,float> pops=new();
        void Spark(Vector3 at,Material m,Vector3 v,float size=.22f){
            if(fx.Count>60)return;
            var go=Quad("Spark",m);go.transform.position=at;fx.Add(new Fx{t=go.transform,m=m,life=Random.Range(.3f,.55f),v=v,size=size});
        }
        void Pop(Transform t){pops[t]=0;}
        void Effects(float dt){
            for(int i=fx.Count-1;i>=0;i--){
                var f=fx[i];f.age+=dt;
                if(f.age>=f.life){Destroy(f.t.gameObject);fx.RemoveAt(i);continue;}
                f.v+=Vector3.down*6*dt;f.t.position+=f.v*dt;f.t.rotation=cam.transform.rotation;f.t.localScale=Vector3.one*f.size*(1-f.age/f.life);
            }
            var keys=new List<Transform>(pops.Keys);
            foreach(var t in keys){
                if(t==null){pops.Remove(t);continue;}
                float a=pops[t]+dt;pops[t]=a;
                t.localScale=Vector3.one*(1+.35f*Mathf.Sin(Mathf.Clamp01(a/.3f)*Mathf.PI));
                if(a>.3f){t.localScale=Vector3.one;pops.Remove(t);}
            }
            bannerAge+=dt;
            hud.bannerGroup.alpha=bannerAge<.25f?bannerAge/.25f:bannerAge<2.2f?1:Mathf.Clamp01(1-(bannerAge-2.2f)/.4f);
        }

        static Mesh quad,tube;
        GameObject Quad(string name,Material m){
            if(quad==null){
                quad=new Mesh{name="Quad",vertices=new[]{new Vector3(-.5f,-.5f),new Vector3(.5f,-.5f),new Vector3(-.5f,.5f),new Vector3(.5f,.5f)},
                    uv=new[]{new Vector2(0,0),new Vector2(1,0),new Vector2(0,1),new Vector2(1,1)},triangles=new[]{0,2,1,2,3,1}};
                quad.RecalculateNormals();quad.RecalculateBounds();
            }
            var go=new GameObject(name);go.transform.SetParent(transform,false);go.AddComponent<MeshFilter>().sharedMesh=quad;
            var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
            return go;
        }
        // A capped cylinder two units tall (radius one) for the claw's cable.
        Transform Cylinder(string name,Material m){
            if(tube==null){
                const int n=12;var v=new Vector3[n*2];var tri=new int[n*6+(n-2)*6];
                for(int i=0;i<n;i++){float a=i*Mathf.PI*2/n;var d=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));v[i]=d+Vector3.down;v[i+n]=d+Vector3.up;}
                for(int i=0;i<n;i++){int j=(i+1)%n;tri[i*6]=i;tri[i*6+1]=i+n;tri[i*6+2]=j;tri[i*6+3]=j;tri[i*6+4]=i+n;tri[i*6+5]=j+n;}
                for(int i=1;i<n-1;i++){
                    int k=6*n+6*(i-1);
                    tri[k]=0;tri[k+1]=i;tri[k+2]=i+1;
                    tri[k+3]=n;tri[k+4]=n+i+1;tri[k+5]=n+i;
                }
                tube=new Mesh{name="Cable",vertices=v,triangles=tri};tube.RecalculateNormals();tube.RecalculateBounds();
            }
            var go=new GameObject(name);go.transform.SetParent(transform,false);go.AddComponent<MeshFilter>().sharedMesh=tube;
            var r=go.AddComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.On;
            return go.transform;
        }

        int lastW,lastH;
        void Frame(){
            lastW=Screen.width;lastH=Screen.height;
            const float baseFov=24,baseAspect=1080f/2340f;float aspect=cam.aspect;
            cam.fieldOfView=aspect>=baseAspect?baseFov:2*Mathf.Atan(Mathf.Tan(baseFov*Mathf.Deg2Rad/2)*baseAspect/aspect)*Mathf.Rad2Deg;
        }
        void LateUpdate(){if(Screen.width!=lastW||Screen.height!=lastH)Frame();}

        void Save(){dirty=false;PlayerPrefs.SetString(SaveKey,JsonUtility.ToJson(sim.Save()));PlayerPrefs.Save();}
        void OnApplicationPause(bool p){if(p)Save();}
        void OnApplicationQuit(){Save();}
    }
}
