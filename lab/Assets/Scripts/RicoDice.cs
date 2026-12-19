using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering;
using UnityEngine.UI;
using static RicoLayout;

// The villain die of ui/park/villain-dice.js and games/villain-dice (scene.js, table.js, roll.mjs):
// the villain's portrait grows from the middle cell of the line to cover the screen (1.3 s), the
// felt table in the villain's color fades in under it; the player swipes the die (or taps JOGAR
// DADO); the throw is simulated with real rigid-body bounces and played back; the receipt's face
// comes up, its number pops over the table, then swells to fill the screen while the table fades.
// The table is a real 3D scene (felt, gold rail, rounded die, two lights and soft shadows) rendered by
// its own camera into the texture shown here.
public sealed class RicoDice : RicoPart, IPointerDownHandler, IDragHandler, IPointerUpHandler {
    [SerializeField] RawImage table;
    [SerializeField] Image tray,zoom,button;
    [SerializeField] TMP_Text caption,captionShadow,label,labelShadow,number,numberShadow;
    [SerializeField] Sprite[] heads=new Sprite[3];
    [SerializeField] Texture2D[] faces=new Texture2D[18];
    [SerializeField] Material felt,die,gold,wood,emblem;

    // villain-dice.js colors (tony, tucker, ray) and timings.
    static readonly Color[] Tones={Hex("ff7a12"),Hex("168eff"),Hex("08ba66")};
    public const float Entry=1.3f,Hold=1.15f,Swell=.55f;
    const int Layer=30;
    // Distance of the table camera (orthographic) from the middle of the table.
    const float Far=150;

    public bool Active{get;private set;}
    public bool Ready(float now)=>Active&&now-begun>=Entry&&!launched;
    public bool Landed=>landedAt>0;
    // Seconds from the landing to the end of the scene.
    public float DoneAt=>landedAt>0?landedAt+Hold+Swell:float.MaxValue;
    public int Face{get;private set;}=-1;

    int kind,value,index;float begun=-100,launchAt,landedAt;bool launched;
    Rect from;
    // The 3D table.
    GameObject rig;Camera eye;Transform dieT;Material[] dieMats;Material feltMat,emblemMat;MeshFilter frameF,baseF,feltF;Transform feltT,emblemT;
    RenderTexture target;Vector2 sized;RicoDiceRoll.Bounds bounds;
    Vector3 position;Quaternion display=Quaternion.identity,correction=Quaternion.identity;
    RicoDiceRoll.Plan plan;int impact;
    // Pointer: the press, recent samples (110 ms) and the button press.
    bool down,onButton;Vector2 press;float pressAt;readonly System.Collections.Generic.List<Vector3> samples=new System.Collections.Generic.List<Vector3>();
    Material plate;

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        Hide();
        if(!plate){
            plate=RicoHud.PlateMaterial(button.material,new Look{top=Hex("fffcf0"),mid=Hex("ffe7a8"),bot=Hex("f4c55a"),stop=.52f,edge=Hex("fff5c8"),lip=Hex("8a4f12"),radius=99,border=2.5f,lipH=5,shine=.9f,shade=.48f},260,48);
            button.material=plate;
        }
    }
    void Hide(){
        Active=false;
        foreach(Behaviour b in new Behaviour[]{table,tray,zoom,button,caption,captionShadow,label,labelShadow,number,numberShadow})RicoUI.Show(b,false);
        if(rig)rig.SetActive(false);
    }

    // Starts the scene for the receipt's die (die.Value on face die.Index of die.Faces).
    public void Begin(RicoEconomy.Receipt r,float now){
        kind=r.Villain==RicoEconomy.Tucker?1:r.Villain==RicoEconomy.Ray?2:0;
        value=r.Dice.Value;index=r.Dice.Index;
        begun=now;launched=false;landedAt=-1;Face=-1;plan=null;down=false;Active=true;
        // The zoom starts on the symbol box of the middle villain ([data-sym] of res.cells[1]).
        int c=r.Res.Cells.Count>1?r.Res.Cells[1]:4;
        var sp=game.Reels.Spot(r.Villain);
        var center=new Vector2(CellX[c%3]+CellW/2+sp.x+sp.width/2-CellW/2,CellY0+CellH/2+RowPitch*(c/3)+sp.y+sp.height/2-CellH/2);
        from=new Rect(center.x-sp.width/2,center.y-sp.height/2,sp.width,sp.height);
        zoom.sprite=heads[kind];
        Rig();
        for(int k=0;k<6;k++)dieMats[k].mainTexture=faces[kind*6+r.Dice.Faces[k]];
        feltMat.color=Tones[kind];eye.backgroundColor=Tones[kind];
        emblemMat.mainTexture=heads[kind].texture;
        display=Quaternion.identity;
        sized=Vector2.zero;
        caption.text=captionShadow.text="Preparando o dado…";
        label.text=labelShadow.text="JOGAR DADO";
        number.text=numberShadow.text=value.ToString();
        game.Sound.Duck(true);
    }
    public void End(){if(!Active)return;Hide();game.Sound.Duck(false);}

    // ---- the 3D table ----
    void Rig(){
        if(rig){rig.SetActive(true);return;}
        rig=new GameObject("Dice Table"){layer=Layer};
        var camGo=Child("Camera");eye=camGo.AddComponent<Camera>();
        eye.orthographic=true;eye.cullingMask=1<<Layer;
        eye.clearFlags=CameraClearFlags.SolidColor;eye.allowHDR=false;eye.allowMSAA=true;eye.enabled=false;
        // HemisphereLight(white, #6c5682, 1.4), the key light (shadows) and a cool fill, as scene.js.
        var key=Child("Key Light").AddComponent<Light>();key.type=LightType.Directional;key.color=Color.white;key.intensity=.43f;
        key.transform.rotation=Quaternion.LookRotation(-new Vector3(-3,8,-5));key.shadows=LightShadows.Soft;key.shadowStrength=1;
        key.shadowResolution=LightShadowResolution.High;key.shadowBias=.02f;key.shadowNormalBias=.1f;key.cullingMask=1<<Layer;
        var fill=Child("Fill Light").AddComponent<Light>();fill.type=LightType.Directional;fill.color=Hex("b9dfff");fill.intensity=.28f;
        fill.transform.rotation=Quaternion.LookRotation(-new Vector3(5,3,3));fill.shadows=LightShadows.None;fill.cullingMask=1<<Layer;
        feltMat=new Material(felt);emblemMat=new Material(emblem);
        feltF=Part("Felt",feltMat,false,true);feltT=feltF.transform;
        var em=Part("Emblem",emblemMat,false,false);em.mesh=RicoDiceMesh.Quad(5.5f,5.5f);emblemT=em.transform;emblemT.localPosition=new Vector3(0,.012f,.25f);
        baseF=Part("Base",wood,true,true);frameF=Part("Rail",gold,true,true);
        var d=Part("Die",null,true,true);dieT=d.transform;
        d.mesh=RicoDiceMesh.RoundedBox(Vector3.one*RicoDiceRoll.DieHalf*2,.23f,4,true);
        dieMats=new Material[6];for(int k=0;k<6;k++)dieMats[k]=new Material(die);
        d.GetComponent<MeshRenderer>().sharedMaterials=dieMats;
    }
    GameObject Child(string name){var go=new GameObject(name){layer=Layer};go.transform.SetParent(rig.transform,false);return go;}
    MeshFilter Part(string name,Material m,bool cast,bool receive){
        var go=Child(name);var f=go.AddComponent<MeshFilter>();var r=go.AddComponent<MeshRenderer>();
        r.sharedMaterial=m;r.shadowCastingMode=cast?ShadowCastingMode.On:ShadowCastingMode.Off;r.receiveShadows=receive;
        r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        return f;
    }
    // resize(): the table fills the view (design px), the camera frames it, the die waits near the bottom.
    void Fit(float w,float h){
        var px=new Vector2Int(Mathf.Max(2,Mathf.RoundToInt(w*Scale())),Mathf.Max(2,Mathf.RoundToInt(h*Scale())));
        if(!target||target.width!=px.x||target.height!=px.y){
            if(target){eye.targetTexture=null;target.Release();if(Application.isPlaying)Destroy(target);else DestroyImmediate(target);}
            target=new RenderTexture(px.x,px.y,24,RenderTextureFormat.ARGB32){antiAliasing=4,name="Dice Table"};
            eye.targetTexture=target;table.texture=target;
        }
        if(sized==new Vector2(w,h))return;
        sized=new Vector2(w,h);
        bounds=RicoDiceRoll.Table(w,h);
        float top=4.5f*h/Mathf.Max(1,w),c=Mathf.Cos(RicoDiceRoll.Elevation),s=RicoDiceRoll.Foreshortening,u=bounds.shift;
        eye.orthographicSize=top;
        // The Standard shader takes the view direction from the camera position even when orthographic:
        // far away, it matches the projection (three.js uses the camera direction).
        eye.transform.position=new Vector3(0,Far*s+u*c,-(Far*c-u*s));eye.transform.LookAt(new Vector3(0,u*c,u*s));
        eye.nearClipPlane=Far-30;eye.farClipPlane=Far+30;
        float fx=(bounds.halfX-.11f)*2,fz=(bounds.halfZ-.11f)*2;
        feltF.mesh=RicoDiceMesh.Quad(fx,fz);feltT.localPosition=new Vector3(0,-.05f,0);
        feltMat.mainTextureScale=new Vector2((bounds.halfX-.11f)*.36f,(bounds.halfZ-.11f)*.36f);
        baseF.mesh=RicoDiceMesh.RoundedBox(new Vector3(bounds.halfX*2+.8f,.65f,bounds.halfZ*2+.8f+bounds.top),.1f,2,false);
        baseF.transform.localPosition=new Vector3(0,-.42f,bounds.top/2);
        frameF.mesh=RicoDiceMesh.Frame(bounds.halfX*2+.78f,bounds.halfZ*2+.78f+bounds.top,.3f,bounds.top/2,bounds.halfX*2-.22f,bounds.halfZ*2-.22f,.12f,0,-.01f,.24f,.09f,.12f);
        if(!launched)position=new Vector3(0,RicoDiceRoll.DieHalf+.02f,-bounds.startZ);
    }
    // Screen pixels per design pixel.
    float Scale(){var cv=GetComponentInParent<Canvas>();return cv&&cv.scaleFactor>0?cv.scaleFactor:1;}
    static void Lights(){
        RenderSettings.ambientMode=AmbientMode.Flat;
        var a=new Color(.52f,.52f,.52f);RenderSettings.ambientLight=a;
        var sh=new SphericalHarmonicsL2();sh.AddAmbientLight(a);RenderSettings.ambientProbe=sh;
        RenderSettings.fog=false;
    }

    // ---- input: a swipe throws, a tap on JOGAR DADO throws straight up the table ----
    public void OnPointerDown(PointerEventData e){
        if(!Ready(Time.time)||down)return;
        down=true;onButton=e.pointerCurrentRaycast.gameObject==button.gameObject;
        press=e.position;pressAt=Time.realtimeSinceStartup;samples.Clear();samples.Add(new Vector3(e.position.x,e.position.y,pressAt));
        if(!onButton)game.Sound.Buzz(6);
    }
    public void OnDrag(PointerEventData e){
        if(!down||onButton||launched)return;
        float now=Time.realtimeSinceStartup;samples.Add(new Vector3(e.position.x,e.position.y,now));
        samples.RemoveAll(p=>now-p.z>=.11f);
        Drag(Design(e.position-press));
    }
    public void OnPointerUp(PointerEventData e){
        if(!down)return;down=false;
        if(onButton){if(e.pointerCurrentRaycast.gameObject==button.gameObject)Launch(0,-150,240,Time.time);return;}
        var d=Design(e.position-press);
        if(d.magnitude>=12){
            float now=Time.realtimeSinceStartup;Vector3 sample=new Vector3(press.x,press.y,pressAt);
            foreach(var p in samples)if(now-p.z>=.035f){sample=p;break;}
            var v=Design(e.position-new Vector2(sample.x,sample.y));
            Launch(v.x,v.y,Mathf.Max(40,(now-sample.z)*1000),Time.time);
        }else Drag(Vector2.zero);
    }
    // Screen delta (y up) to design px (y down).
    Vector2 Design(Vector2 screen){float k=Scale();return new Vector2(screen.x/k,-screen.y/k);}
    // dragDie: the die follows the finger over the felt, lifted and tilted a little.
    public void Drag(Vector2 d){
        if(!Active||launched)return;
        float top=4.5f*sized.y/Mathf.Max(1,sized.x);
        position.x=Mathf.Clamp(d.x/sized.x*9,-bounds.halfX+RicoDiceRoll.DieHalf+.25f,bounds.halfX-RicoDiceRoll.DieHalf-.25f);
        position.z=-Mathf.Clamp(bounds.startZ+d.y/sized.y*top*2/RicoDiceRoll.Foreshortening,-bounds.halfZ+RicoDiceRoll.DieHalf+.25f,bounds.halfZ-RicoDiceRoll.DieHalf-.25f);
        position.y=RicoDiceRoll.DieHalf+.22f+Mathf.Min(.28f,d.magnitude/400);
        float rx=Mathf.Clamp(d.y*.0015f,-.3f,.3f),ry=d.x*.001f,rz=Mathf.Clamp(-d.x*.001f,-.18f,.18f);
        display=Quaternion.AngleAxis(-rx*Mathf.Rad2Deg,Vector3.right)*Quaternion.AngleAxis(-ry*Mathf.Rad2Deg,Vector3.up)*Quaternion.AngleAxis(rz*Mathf.Rad2Deg,Vector3.forward);
    }
    // throwDie: simulate the gesture once, then play it back with the receipt's face turned up.
    public void Launch(float dx,float dy,float ms,float now){
        if(!Ready(now))return;
        launched=true;launchAt=now;impact=0;
        game.Sound.DiceThrow();game.Sound.Buzz(16);
        plan=RicoDiceRoll.Throw(dx,dy,ms,sized.x,sized.y,position,display);
        correction=Quaternion.FromToRotation(RicoDiceMesh.Faces[index],plan.axis);
    }

    public void Paint(float now,float viewW,float viewH){
        if(!Active)return;
        float t=now-begun;
        Vector2 view=new Vector2(195-viewW/2,422-viewH/2);
        Fit(viewW,viewH);Lights();
        // Entry: the portrait grows from the cell to cover the screen x 1.6 (cubic-bezier(.45,.05,.3,1)).
        bool entering=t<Entry;
        RicoUI.Show(zoom,entering);
        if(entering){
            float e=Bezier(.45f,.05f,.3f,1,t/Entry);
            float cover=Mathf.Max(viewW/from.width,viewH/from.height)*1.6f,k=1+(cover-1)*e;
            var c=Vector2.Lerp(from.center,new Vector2(195,422),e);
            float side=Mathf.Min(from.width,from.height)*k;
            RicoUI.Place(zoom,c.x,c.y,side,side);
        }
        // The table fades in from 60% of the entry.
        float tableA=Mathf.Clamp01((t-Entry*.6f)/(Entry*.4f));
        bool ready=t>=Entry;
        // Rolling: the plan's frames at 120 Hz; the turn to the receipt's face blends in during the first
        // .14 s in the air, never at the landing.
        if(launched&&plan!=null&&landedAt<0){
            float el=now-launchAt,u=Mathf.Min(1,el/plan.duration);int n=plan.p.Count;
            float at=u*(n-1);int i=Mathf.FloorToInt(at),j=Mathf.Min(i+1,n-1);float f=at-i;
            position=Vector3.Lerp(plan.p[i],plan.p[j],f);
            var rot=Quaternion.Slerp(plan.q[i],plan.q[j],f);
            float blend=Smooth(el/.14f);
            display=Quaternion.Slerp(rot,rot*correction,blend);
            float sim=u*n/120;RicoDiceRoll.Impact hit=default;bool any=false;
            while(impact<plan.impacts.Count&&plan.impacts[impact].time<=sim){var nx=plan.impacts[impact++];if(!any||nx.speed>hit.speed){hit=nx;any=true;}}
            if(any&&sim-hit.time<.12f){game.Sound.DiceHit(hit.speed,hit.wall);if(hit.speed>4)game.Sound.Buzz(8);}
            if(u>=1){
                landedAt=now;
                float best=-2;for(int k=0;k<6;k++){float d=Vector3.Dot(display*RicoDiceMesh.Faces[k],Vector3.up);if(d>best){best=d;Face=k;}}
                game.Sound.Buzz(35);
            }
        }
        float since=landedAt>0?now-landedAt:-1;
        if(since>=Hold)tableA*=1-Mathf.Clamp01((since-Hold-.3f)/.25f);
        dieT.localPosition=position;dieT.localRotation=display;
        if(tableA>0){
            rig.SetActive(true);
            float shadows=QualitySettings.shadowDistance;QualitySettings.shadowDistance=Far+30;
            eye.Render();
            QualitySettings.shadowDistance=shadows;
        }
        table.color=new Color(1,1,1,tableA);
        RicoUI.Place(table,195,422,viewW,viewH);RicoUI.Show(table,tableA>0);
        // .park-dice-table:after: an inset shadow of 120 px (#0c0416, .46) at 38%.
        RicoUI.Place(tray,195,422,viewW,viewH);tray.color=new Color(1,1,1,.38f*tableA);RicoUI.Show(tray,tableA>0);
        // Caption at 70% of the screen; JOGAR DADO 28 px above the bottom (disabled until ready).
        string text=landedAt>0?"Tirou "+value:launched?"":ready?"Deslize para jogar":"Preparando o dado…";
        if(caption.text!=text)caption.text=captionShadow.text=text;
        float cy=view.y+.7f*viewH+15+.0265f*25;
        RicoUI.Place(caption,195,cy,viewW,30);RicoUI.Place(captionShadow,195,cy+3,viewW,30);
        caption.color=new Color(1,247/255f,232/255f,tableA);captionShadow.color=new Color(24/255f,8/255f,34/255f,.62f*tableA);
        RicoUI.Show(caption,tableA>0&&text.Length>0);RicoUI.Show(captionShadow,tableA>0&&text.Length>0);
        bool showButton=tableA>0&&!launched;
        float by=view.y+viewH-28-24+(down&&onButton?3:0),ba=tableA*(ready?1:.45f);
        RicoUI.Place(button,195,by,260+48,48+48);button.color=new Color(1,1,1,ba);
        RicoUI.Place(label,195,by+.0265f*20,260,48);RicoUI.Place(labelShadow,195,by+1+.0265f*20,260,48);
        label.color=RicoUI.Alpha(Hex("823318"),ba);labelShadow.color=new Color(1,1,1,.65f*ba);
        RicoUI.Show(button,showButton);RicoUI.Show(label,showButton);RicoUI.Show(labelShadow,showButton);
        // The number: .2 -> 1 in 350 ms (ease-out), then x22 in 550 ms (ease-in) from 1.15 s.
        if(since>=0){
            float s=since<Hold?.2f+.8f*Bezier(0,0,.58f,1,since/.35f):1+21*Bezier(.42f,0,1,1,(since-Hold)/Swell);
            float a=since<Hold?Bezier(0,0,.58f,1,since/.35f):1;
            float size=Mathf.Clamp(.85f*viewW,240,520);
            number.fontSize=numberShadow.fontSize=size;
            RicoUI.Place(number,195,422+.0265f*size,size*2,size*1.2f);RicoUI.Place(numberShadow,195,422+.0265f*size+8*s,size*2,size*1.2f);
            number.rectTransform.localScale=numberShadow.rectTransform.localScale=Vector3.one*s;
            number.color=new Color(1,246/255f,227/255f,a);numberShadow.color=new Color(0,0,0,.133f*a*(since<Hold?1:0));
            RicoUI.Show(number,true);RicoUI.Show(numberShadow,since<Hold);
        }else{RicoUI.Show(number,false);RicoUI.Show(numberShadow,false);}
    }
}
