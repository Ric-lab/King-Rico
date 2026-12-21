using System.Collections.Generic;
using UnityEngine;

namespace KingRico.Factory {
    // One carrier per ore variant. The next shot may start while the previous ore is still on the belt.
    public sealed class OreConveyor {
        const float Top=-1.467f, RollerZ=2.32f, AxisY=-1.595f;
        const float Speed=.51f, Pitch=.27f, Loop=7*Pitch, Gravity=10f;
        readonly Vector3 origin, side, forward;
        readonly FactorySound sound;
        readonly List<Transform> treads=new(), drums=new(), bubbles=new();
        readonly Load[] loads;
        float offset,clock;
        sealed class Load {
            public Transform ore;
            public Quaternion rest;
            public float height,impact,time;
            public bool active;
        }

        public OreConveyor(Transform deck,Transform[] rocks,Vector3 origin,Vector3 side,Vector3 forward,FactorySound sound){
            this.origin=origin;this.side=side;this.forward=forward;this.sound=sound;
            foreach(var t in deck.GetComponentsInChildren<Transform>()){
                if(t.name.StartsWith("Tread"))treads.Add(t);
                if(t.name.StartsWith("Drum"))drums.Add(t);
                if(t.name.StartsWith("Ember"))bubbles.Add(t);
            }
            loads=new Load[rocks.Length];
            for(int i=0;i<rocks.Length;i++){
                var ore=rocks[i];
                var rest=Quaternion.AngleAxis(i*35f+13f,Vector3.up);
                ore.rotation=rest;
                // Measure the actual support point once. The five meshes are not spheres.
                float height=0;
                foreach(var mesh in ore.GetComponentsInChildren<MeshFilter>(true)){
                    foreach(var v in mesh.sharedMesh.vertices)
                        height=Mathf.Max(height,ore.position.y-mesh.transform.TransformPoint(v).y);
                }
                loads[i]=new Load{ore=ore,rest=rest,height=height,
                    impact=.1f+Mathf.Sqrt(-2*(Top+height)/Gravity)};
            }
        }

        public void Fire(int index){
            var load=loads[index];
            load.active=true;
            load.time=0;
            Place(load);
        }

        public void Tick(float dt){
            offset=Mathf.Repeat(offset+Speed*dt,Loop);
            clock=Mathf.Repeat(clock+4*dt,Mathf.PI*2);
            for(int i=0;i<treads.Count;i++){
                float d=Mathf.Repeat(i*Pitch+offset+.135f,Loop);
                // Sink each chevron into the belt as it passes the drums.
                float lift=Mathf.SmoothStep(0,1,Mathf.Min(d,Loop-d)/.08f);
                treads[i].position=origin+Vector3.up*(-1.496f+.020f*lift)+forward*(.33f+d);
            }
            foreach(var drum in drums)drum.Rotate(-side,Speed*dt/.115f*Mathf.Rad2Deg,Space.World);
            for(int i=0;i<bubbles.Count;i++)
                bubbles[i].localScale=Vector3.one*(.72f+.45f*Mathf.Sin(clock+i));
            foreach(var load in loads){
                if(!load.active)continue;
                float before=load.time;
                load.time+=dt;
                if(before<load.impact && load.time>=load.impact)sound.Play(sound.thunk,.42f);
                Place(load);
            }
        }

        void Place(Load load){
            float time=load.time;
            float b=time-load.impact;
            float fall=Mathf.Max(0,time-.10f);
            float z=-.02f+2.6f*Mathf.Min(time,.1f)+1.04f*fall;
            float y=-.5f*Gravity*fall*fall;
            float roll=-297f*(1-Mathf.Min(1,time/load.impact));
            if(b>=0){
                // Two diminishing bounces and a short slip into belt speed.
                float hop=b<.2f?5*b*(.2f-b):b<.28f?5*(b-.2f)*(.28f-b):0;
                y=Top+load.height+hop;
                z=.24f+1.04f*(load.impact-.1f)+Speed*b+(1.04f-Speed)*.08f*(1-Mathf.Exp(-b/.08f));
                if(z>RollerZ){
                    // Roll around the front drum and depart along its tangent.
                    float edge=(z-RollerZ)/Speed;
                    float q=Mathf.Min(edge,.27f), air=edge-q, radius=Top+load.height-AxisY;
                    float angle=Speed*q/radius+6*q*q;
                    float speed=Speed+12*radius*q;
                    z=RollerZ+radius*Mathf.Sin(angle)+speed*Mathf.Cos(angle)*air;
                    y=AxisY+radius*Mathf.Cos(angle)-speed*Mathf.Sin(angle)*air-.5f*Gravity*air*air;
                    roll=edge*230;
                }
            }
            load.ore.SetPositionAndRotation(origin+forward*z+Vector3.up*y,Quaternion.AngleAxis(-roll,side)*load.rest);
            if(y < -6.4f){
                load.active=false;
                load.ore.gameObject.SetActive(false);
            }
        }
    }
}
