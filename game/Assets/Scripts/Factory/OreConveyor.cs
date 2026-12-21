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
        readonly List<(Transform part,Vector3 rest)> ram=new();
        const float Table=-2.85f, Lip=4.30f, Blade=2.52f, PushSpeed=1.85f;
        float offset,clock,stroke;
        sealed class Load {
            public Transform ore;
            public Quaternion rest;
            public float height,lowerHeight,rear,impact,time;
            public bool active,landed,stopped;
        }

        public OreConveyor(Transform deck,Transform[] rocks,Vector3 origin,Vector3 side,Vector3 forward,FactorySound sound){
            this.origin=origin;this.side=side;this.forward=forward;this.sound=sound;
            foreach(var t in deck.GetComponentsInChildren<Transform>()){
                if(t.name.StartsWith("Ram"))ram.Add((t,t.position));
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
                float height=0,lowerHeight=0,rear=0;
                foreach(var mesh in ore.GetComponentsInChildren<MeshFilter>(true)){
                    foreach(var v in mesh.sharedMesh.vertices){
                        Vector3 delta=mesh.transform.TransformPoint(v)-ore.position;
                        height=Mathf.Max(height,-delta.y);
                        // A half turn on the way down reverses both vertical and forward axes.
                        lowerHeight=Mathf.Max(lowerHeight,delta.y);
                        rear=Mathf.Max(rear,Vector3.Dot(delta,forward));
                    }
                }
                loads[i]=new Load{ore=ore,rest=rest,height=height,lowerHeight=lowerHeight,rear=rear,
                    impact=.1f+Mathf.Sqrt(-2*(Top+height)/Gravity)};
            }
        }

        public void Fire(int index){
            var load=loads[index];
            load.active=true;
            load.landed=load.stopped=false;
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
            stroke=0;
            foreach(var load in loads){
                if(!load.active)continue;
                float before=load.time;
                load.time+=dt;
                if(before<load.impact && load.time>=load.impact)sound.Play(sound.thunk,.42f);
                Place(load);
            }
            foreach(var (part,rest) in ram)part.position=rest+forward*stroke;
        }

        // The full cycle takes 2.24 s, inside the cannon's 2.45 s recharge.
        void Push(Load load,float elapsed,float landingZ,float vx,ref float z,ref float y,ref float roll){
            if(!load.landed){load.landed=true;sound.Play(sound.thunk,.48f);}
            float t=Mathf.Max(0,elapsed-.30f);
            float brake=Mathf.Clamp(t-.90f,0,.12f);
            float travel=t<.18f ? PushSpeed*t*t/.36f :
                t<.90f ? PushSpeed*(t-.09f) :
                PushSpeed*(.81f+brake-brake*brake/.24f);
            stroke=Mathf.Max(stroke,Mathf.SmoothStep(travel,0,(t-1.12f)/.82f));
            if(t>=1.02f && !load.stopped){load.stopped=true;sound.Play(sound.thunk,.23f);}
            float u=Mathf.Min(elapsed,.2f);
            y=Table+load.lowerHeight+5*u*(.2f-u);
            z=Mathf.Max(landingZ+vx*(u-2.5f*u*u),Blade+travel+load.rear);
            if(t<.90f)return;
            // The ore coasts when the plate brakes. It cannot follow it backwards.
            float start=Blade+PushSpeed*.81f+load.rear;
            float slip=(PushSpeed-Mathf.Sqrt(PushSpeed*PushSpeed-4.4f*(Lip-start)))/2.2f;
            float d=Mathf.Min(t-.90f,slip), drop=Mathf.Max(0,t-.90f-slip);
            z=start+PushSpeed*d-1.1f*d*d+(PushSpeed-2.2f*d)*drop;
            y-=.5f*Gravity*drop*drop;
            roll+=drop*5*Mathf.Rad2Deg;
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
                    float exitAngle=Speed*.27f/radius+6*.27f*.27f;
                    float vy=(Speed+12*radius*.27f)*Mathf.Sin(exitAngle);
                    float gap=AxisY+radius*Mathf.Cos(exitAngle)-Table-load.lowerHeight;
                    float flight=(Mathf.Sqrt(vy*vy+2*Gravity*gap)-vy)/Gravity;
                    roll=180*Mathf.Clamp01(edge/(.27f+flight));
                    if(air>=flight){
                        float vx=speed*Mathf.Cos(angle);
                        Push(load,air-flight,RollerZ+radius*Mathf.Sin(angle)+vx*flight,vx,ref z,ref y,ref roll);
                    }
                }
            }
            load.ore.SetPositionAndRotation(origin+forward*z+Vector3.up*y,Quaternion.AngleAxis(-roll,side)*load.rest);
            // Keep the carrier alive until the plate has fully retracted.
            if(y < -8.5f){
                load.active=false;
                load.ore.gameObject.SetActive(false);
            }
        }
    }
}
