using System.Collections.Generic;
using UnityEngine;

namespace KingRico.Factory {
    // One carrier per ore variant. The next shot may start while the previous ore is still on the belt.
    public sealed class OreConveyor {
        const float Top=-1.467f, RollerZ=2.32f, AxisY=-1.595f;
        const float Speed=.51f, Pitch=.27f, Loop=7*Pitch, Gravity=10f;
        readonly Vector3 origin, side, forward, lateral;
        readonly FactorySound sound;
        readonly List<Transform> treads=new(), drums=new(), bubbles=new();
        readonly Load[] loads;
        readonly List<(Transform part,Vector3 rest)> ram=new();
        const float Table=-2.85f, Lip=4.30f, Blade=2.52f, PushSpeed=1.85f;
        readonly List<(Transform part,Vector3 rest,int lane)> shoes=new();
        readonly (Transform part,Vector3 rest,Vector3 scale)[] plates=new (Transform,Vector3,Vector3)[3];
        readonly float[] strokes=new float[3], laneZ=new float[3];
        const float Rate=1.28f, Step=Mathf.PI/4;
        readonly List<(Transform part,Vector3 offset,Quaternion rest)> rotor=new();
        readonly Vector3 center,axis;
        public Vector3 Lateral=>lateral;
        float phaseAngle;
        int nextLane;
        float offset,clock,stroke;
        sealed class Load {
            public Transform ore;
            public Quaternion rest;
            public int lane;
            public bool seated,released;
            public Quaternion spin;
            public bool received,braked,returned;
            public float thirdRear,height,lowerHeight,rear,impact,time;
            public bool active,landed,stopped;
        }

        public OreConveyor(Transform deck,Transform[] rocks,Vector3 origin,Vector3 side,Vector3 forward,FactorySound sound){
            this.origin=origin;this.side=side;this.forward=forward;this.sound=sound;
            foreach(var t in deck.GetComponentsInChildren<Transform>()){
                if(t.name.StartsWith("Shoe")){
                    int lane=t.name[4]-'0';
                    if(t.name.EndsWith("Plate"))plates[lane]=(t,t.position,t.localScale);
                    else shoes.Add((t,t.position,lane));
                    if(t.name.EndsWith("Blade"))laneZ[lane]=Vector3.Dot(t.position-origin,forward);
                }
                if(t.name=="TripleSlot"){
                    // The imported rig may be mirrored. Always push away from the slot.
                    lateral=side*Mathf.Sign(Vector3.Dot(origin-t.position,side));
                }
                if(t.name.StartsWith("Ram"))ram.Add((t,t.position));
                if(t.name.StartsWith("Tread"))treads.Add(t);
                if(t.name.StartsWith("Drum"))drums.Add(t);
                if(t.name.StartsWith("Ember"))bubbles.Add(t);
            }
            center=origin+lateral*2.52f+forward*5.40f;
            axis=Vector3.Cross(lateral,forward);
            foreach(var t in deck.GetComponentsInChildren<Transform>())
                if(t.name.StartsWith("Rotor"))rotor.Add((t,t.position-center,t.rotation));
            loads=new Load[rocks.Length];
            for(int i=0;i<rocks.Length;i++){
                var ore=rocks[i];
                var rest=Quaternion.AngleAxis(i*35f+13f,Vector3.up);
                ore.rotation=rest;
                // Measure the actual support point once. The five meshes are not spheres.
                float height=0,lowerHeight=0,rear=0,thirdRear=0;
                foreach(var mesh in ore.GetComponentsInChildren<MeshFilter>(true)){
                    foreach(var v in mesh.sharedMesh.vertices){
                        Vector3 delta=mesh.transform.TransformPoint(v)-ore.position;
                        height=Mathf.Max(height,-delta.y);
                        // A half turn on the way down reverses both vertical and forward axes.
                        lowerHeight=Mathf.Max(lowerHeight,delta.y);
                        float depth=Vector3.Dot(delta,forward);
                        rear=Mathf.Max(rear,depth);
                        thirdRear=Mathf.Max(thirdRear,-Vector3.Dot(delta,lateral));
                    }
                }
                loads[i]=new Load{ore=ore,rest=rest,height=height,lowerHeight=lowerHeight,rear=rear,thirdRear=thirdRear,
                    impact=.1f+Mathf.Sqrt(-2*(Top+height)/Gravity)};
            }
        }

        public void Fire(int index){
            var load=loads[index];
            load.active=true;
            load.landed=load.stopped=false;
            load.received=load.braked=load.returned=false;
            load.lane=nextLane;
            nextLane=(nextLane+1)%3;
            load.seated=load.released=false;
            load.spin=Quaternion.identity;
            load.time=0;
            Place(load);
        }

        public void Tick(float dt){
            offset=Mathf.Repeat(offset+Speed*dt,Loop);
            phaseAngle=Mathf.Repeat(phaseAngle+Rate*dt,2*Mathf.PI);
            var turn=Quaternion.AngleAxis(-phaseAngle*Mathf.Rad2Deg,axis);
            foreach(var (part,delta,q) in rotor)
                part.SetPositionAndRotation(center+turn*delta,turn*q);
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
            System.Array.Clear(strokes,0,3);
            foreach(var load in loads){
                if(!load.active)continue;
                float before=load.time;
                load.time+=dt;
                if(before<load.impact && load.time>=load.impact)sound.Play(sound.thunk,.42f);
                Place(load);
            }
            // Keep the rear of each continuous plate inside the wall. The blade
            // and painted lines move at full speed without changing their shape.
            for(int i=0;i<plates.Length;i++){
                var (plate,rest,scale)=plates[i];
                plate.position=rest+lateral*(strokes[i]*.5f);
                scale.x*=1+strokes[i]/.58f;
                plate.localScale=scale;
            }
            foreach(var (shoe,pos,lane) in shoes)shoe.position=pos+lateral*strokes[lane];
            foreach(var (part,rest) in ram)part.position=rest+forward*stroke;
        }

        // Both decks accelerate for 180 ms, then brake for 120 ms before retracting.
        static float Travel(float t,float speed,float brakeAt,float returnAt,float duration){
            float brake=Mathf.Clamp(t-brakeAt,0,.12f);
            float run=t<.18f ? t*t/.36f : Mathf.Min(t,brakeAt)-.09f+brake-brake*brake/.24f;
            return Mathf.SmoothStep(speed*run,0,(t-returnAt)/duration);
        }

        // Coast to the lip as the blade brakes, retaining the exit speed in flight.
        static float Coast(float t,float start,float speed,float lip,out float z){
            float exitSpeed=Mathf.Sqrt(speed*speed-4.4f*(lip-start));
            float slip=(speed-exitSpeed)/2.2f;
            float d=Mathf.Min(t,slip), drop=Mathf.Max(0,t-slip);
            z=start+speed*d-1.1f*d*d+exitSpeed*drop;
            return drop;
        }

        void Push(Load load,float elapsed,float landingZ,float vx,ref float x,ref float z,ref float y,ref float roll){
            if(!load.landed){load.landed=true;sound.Play(sound.thunk,.48f);}
            float t=Mathf.Max(0,elapsed-.30f);
            float travel=Travel(t,PushSpeed,.90f,1.12f,.82f);
            stroke=Mathf.Max(stroke,travel);
            if(t>=1.02f && !load.stopped){load.stopped=true;sound.Play(sound.thunk,.23f);}
            float u=Mathf.Min(elapsed,.2f);
            y=Table+load.lowerHeight+5*u*(.2f-u);
            z=Mathf.Max(landingZ+vx*(u-2.5f*u*u),Blade+travel+load.rear);
            if(t<.90f)return;
            float start=Blade+PushSpeed*.81f+load.rear;
            float drop=Coast(t-.90f,start,PushSpeed,Lip,out z);
            const float thirdTop=-4.13f;
            float flight=Mathf.Sqrt(2*(Table+load.lowerHeight-thirdTop-load.height)/Gravity);
            float progress=Mathf.Clamp01(drop/flight);
            if(drop>0)z=Mathf.Lerp(Lip,laneZ[load.lane],progress);
            roll+=180*progress;
            if(drop<flight){y-=.5f*Gravity*drop*drop;return;}
            Triple(load,drop-flight,ref x,ref z,ref y,ref roll);
        }

        void Triple(Load load,float elapsed,ref float x,ref float z,ref float y,ref float roll){
            const float blade=-.88f, speed=2.1f, stagger=.18f, delay=.20f;
            if(!load.received){load.received=true;sound.Play(sound.thunk,.41f);}
            for(int i=0;i<3;i++){
                float phase=Mathf.Max(0,elapsed-delay-i*stagger);
                strokes[i]=Mathf.Max(strokes[i],Travel(phase,speed,.84f,1.02f,.72f));
            }
            load.returned=elapsed>=delay+2*stagger+1.74f;
            float t=elapsed-delay-load.lane*stagger;
            float u=Mathf.Min(elapsed,.2f);
            y=-4.13f+load.height+5*u*(.2f-u);
            x=Mathf.Max(0,blade+strokes[load.lane]+load.thirdRear);
            if(t<.84f)return;
            if(t>=.96f && !load.braked){load.braked=true;sound.Play(sound.thunk,.23f);}
            float start=blade+speed*.75f+load.thirdRear;
            float drop=Coast(t-.84f,start,speed,1.04f,out x);
            if(drop>0)Carousel(load,drop,ref x,ref z,ref y,ref roll);
        }

        void Carousel(Load load,float drop,ref float x,ref float z,ref float y,ref float roll){
            float flight=Mathf.Sqrt(2*1.14f/Gravity);
            float ride=drop-flight, progress=Mathf.Clamp01(drop/flight);
            // Sample at impact, even across a clock wrap. Eight seats repeat every revolution.
            float entry=Mathf.PI-(load.lane-1)*.62f;
            float phase=phaseAngle-Rate*ride;
            int seat=Mathf.RoundToInt((entry+phase)/Step);
            bool green=(seat&1)!=0;
            float start=seat*Step-phase;
            float duration=(start-(green ? Mathf.PI*.5f : 0))/Rate;
            float swept=Rate*Mathf.Clamp(ride,0,duration);
            float angle=start-swept;
            float exit=Mathf.Max(0,ride-duration), radius=1+2*exit;
            x=Mathf.Lerp(1.04f,2.52f+radius*Mathf.Cos(angle),progress);
            z=Mathf.Lerp(laneZ[load.lane],5.40f+radius*Mathf.Sin(angle),progress);
            float hop=Mathf.Clamp(ride,0,.16f), fall=Mathf.Max(0,exit-.47f);
            y-=1.14f*progress*progress+Mathf.SmoothStep(0,.087f,(exit-.17f)/.13f);
            y+=5*hop*(.16f-hop)-.5f*Gravity*fall*fall;
            roll+=360*progress;
            load.spin=Quaternion.AngleAxis(fall*5*Mathf.Rad2Deg,Vector3.Cross(Vector3.up,green?forward:lateral))
                *Quaternion.AngleAxis(-swept*Mathf.Rad2Deg,axis);
            if(ride>=0 && !load.seated){load.seated=true;sound.Play(sound.thunk,.36f);}
            if(exit>.2f && !load.released){load.released=true;sound.Play(sound.thunk,.21f);}
        }

        void Place(Load load){
            float x=0,time=load.time;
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
                        Push(load,air-flight,RollerZ+radius*Mathf.Sin(angle)+vx*flight,vx,ref x,ref z,ref y,ref roll);
                    }
                }
            }
            var rotation=load.received
                ? Quaternion.AngleAxis(roll-360,Vector3.Cross(Vector3.up,lateral))*load.rest
                : Quaternion.AngleAxis(-roll,side)*load.rest;
            load.ore.SetPositionAndRotation(origin+lateral*x+forward*z+Vector3.up*y,load.spin*rotation);
            // Keep the carrier alive until the plate has fully retracted.
            if(load.returned && y < -6.55f){
                load.active=false;
                load.ore.gameObject.SetActive(false);
            }
        }
    }
}
