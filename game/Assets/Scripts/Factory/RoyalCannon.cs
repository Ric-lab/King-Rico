using System.Collections.Generic;
using UnityEngine;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    // Isolated input/trajectory study, with no wallet or save. All distances in model units.
    public sealed class RoyalCannon : MonoBehaviour {
        const float Recharge=2.45f, LoadTime=.38f, ExitTime=.10f;
        readonly List<(Transform part,Vector3 rest)> moving=new();
        readonly Dictionary<string,Material> materials=new();
        readonly Transform[] rocks=new Transform[5], effects=new Transform[24];
        Camera cam;
        FactorySound sound;
        Vector3 origin,forward,side;
        float age=Recharge;
        int index;
        bool closeUp;
        OreConveyor belt;

        public void Begin(FactoryGame host,bool inspect,bool withBelt){
            host.factory.gameObject.SetActive(false);
            cam=host.cam;
            closeUp=inspect;
            sound=gameObject.AddComponent<FactorySound>();
            var rig=Instantiate(host.royalCannon,transform);
            var parts=rig.GetComponentsInChildren<Transform>(true);
            Vector3 Marker(string name)=>System.Array.Find(parts,t=>t.name==name).position;
            origin=Marker("Exit");
            forward=(origin-Marker("RearAxis")).normalized;
            side=Vector3.Cross(forward,Vector3.up);
            foreach(var t in parts){
                if(t.name.StartsWith("Tube")||t.name.StartsWith("Rod"))
                    moving.Add((t,t.position));
            }
            void Paint(GameObject go){
                foreach(var r in go.GetComponentsInChildren<MeshRenderer>()){
                    var ms=r.sharedMaterials;
                    for(int j=0;j<ms.Length;j++){
                        var n=Clean(ms[j].name);
                        if(!materials.TryGetValue(n,out var m))materials[n]=m=Make(n,host.toy);
                        ms[j]=m;
                    }
                    r.sharedMaterials=ms;
                }
            }
            Paint(rig);
            for(int i=0;i<rocks.Length;i++){
                var rock=Instantiate(host.cannonOres[i],transform);
                Paint(rock);
                rocks[i]=rock.transform;
                rocks[i].localScale=Vector3.one*.735f;
                rock.SetActive(i==0);
            }
            if(withBelt){
                var deck=Instantiate(host.oreConveyor,transform);
                if(Vector3.Dot(Marker("SideAxis")-origin,side)<0)
                    deck.transform.localScale=new Vector3(-1,1,1);
                Paint(deck);
                belt=new OreConveyor(deck.transform,rocks,origin,side,forward,sound);
            }
            var flash=Glow(host.glow,Hex("ff9b22",4),0,2.6f);
            var spark=Glow(host.glow,Hex("ffcb60",3),2,3);
            var steam=Glow(host.glow,Hex("bfd6ff",.16f),0,2.5f);
            for(int i=0;i<effects.Length;i++){
                var go=GameObject.CreatePrimitive(PrimitiveType.Quad);
                Destroy(go.GetComponent<Collider>());
                go.transform.SetParent(transform);
                var r=go.GetComponent<MeshRenderer>();
                r.sharedMaterial=i==0?flash:i<14?spark:steam;
                r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                effects[i]=go.transform;
                go.SetActive(false);
            }
            cam.orthographic=true;
            var target=origin-forward*.34f;
            cam.transform.position=target+side*4+Vector3.up*4.4f+forward*8;
            cam.transform.LookAt(target);
            Pose();
        }

        void Update(){
            belt?.Tick(Time.deltaTime);
            float before=age;
            age=Mathf.Min(Recharge,age+Time.deltaTime);
            if(before<1.6f && age>=1.6f){
                if(belt==null)rocks[index].gameObject.SetActive(false);
                index=(index+1)%rocks.Length;
            }
            bool tap=Input.touchCount>0?Input.GetTouch(0).phase==TouchPhase.Began:Input.GetMouseButtonDown(0);
            if(age>=Recharge&&tap){
                rocks[index].gameObject.SetActive(true);
                belt?.Fire(index);
                age=0;
                sound.Play(sound.fire,.78f);
            }
            Pose();
        }

        void Pose(){
            cam.orthographicSize=Mathf.Max(closeUp?1.45f:2.5f,(closeUp?1.48f:2.4f)/cam.aspect);
            // Reserve the lower part of a portrait screen for future machines.
            var aim=origin-forward*.34f-Vector3.up*(closeUp ? .46f : cam.orthographicSize*.48f);
            if(belt!=null){
                float width=closeUp?5.86f:8f;
                cam.orthographicSize=Mathf.Max(closeUp?3.9f:4.6f,width/(2*cam.aspect));
                aim=origin+forward*(closeUp?1.98f:1.35f)-side*(closeUp?0:1.08f)-Vector3.up*(closeUp?2.12f:cam.orthographicSize*.46f);
                cam.transform.position=aim+side*5+Vector3.up*6.7f+forward*8;
                cam.transform.LookAt(aim);
            }else cam.transform.position=aim+side*4+Vector3.up*4.4f+forward*8;
            float kick=.085f*Mathf.Clamp01(age/.04f)*Mathf.Pow(1-Mathf.Clamp01((age-.04f)/.18f),2);
            foreach(var (part,rest) in moving)
                part.position=rest-forward*kick*(part.name.StartsWith("Rod") ? .55f:1f);

            // Constrain the centre to the bore for the first 100 ms. Then gravity takes over.
            float fall=Mathf.Max(0,age-ExitTime);
            if(belt==null && age<1.6f){
                var ore=rocks[index];
                ore.position=origin+forward*(-.02f+2.6f*Mathf.Min(age,ExitTime)+1.04f*fall)
                    -Vector3.up*(5*fall*fall);
                ore.rotation=Quaternion.AngleAxis(age*290,side)*Quaternion.Euler(63,23,0);
            }
            if(age>=Recharge-LoadTime){
                var ore=rocks[index];
                ore.gameObject.SetActive(true);
                float u=(Recharge-age)/LoadTime;
                ore.position=origin-forward*(.02f+.31f*u*u);
                ore.rotation=belt==null?Quaternion.Euler(63,23,0):
                    Quaternion.AngleAxis(297f,side)*Quaternion.AngleAxis(index*35f+13f,Vector3.up);
            }
            float flash=Mathf.Clamp01(1-age/.19f);
            bool emerald=index==4;
            Color light=Hex(emerald?"34ff8a":"ff830e");
            materials["KR_GunBore"].SetColor("_EmissionColor",light*(flash*3+(age>=Recharge-LoadTime ? .32f : 0)));
            for(int i=0;i<effects.Length;i++){
                var fx=effects[i];
                float size;
                Vector3 pos=origin;
                if(i==0){
                    size=1.08f*Mathf.Sqrt(flash);
                    pos+=forward*(.03f-kick);
                }else if(i<14){
                    size=.067f*Mathf.Clamp01(1-age/.32f);
                    pos+=forward*(.05f+age*(1.6f+i*.1f))+side*(Mathf.Sin(i*2.4f)*age*1.92f)
                        +Vector3.up*(Mathf.Cos(i*2.4f)*age*1.92f-2*age*age);
                }else{
                    float u=age-.03f-.019f*(i%5);
                    size=u>0 ? .38f*Mathf.Sin(Mathf.PI*Mathf.Clamp01(u/.43f)):0;
                    pos+=side*((i<19?-1:1)*(.4f+u*.42f))+Vector3.up*(u*(.55f+.12f*(i%5)))+forward*(-.19f+u*.24f);
                }
                fx.gameObject.SetActive(size>.001f);
                if(size>.001f){
                    fx.SetPositionAndRotation(pos,cam.transform.rotation);
                    fx.localScale=Vector3.one*size;
                }
            }
        }
    }
}
