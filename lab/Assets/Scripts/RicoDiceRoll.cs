using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

// games/villain-dice/roll.mjs in Unity physics: the throw is simulated once, at 120 Hz, until the die
// truly rests (PhysX in a physics scene of its own, as cannon-es in the web), then played back. The
// receipt owns the face: playback turns the die by a fixed cube symmetry chosen before it starts, so
// the physical motion never changes after the throw. Unity space is three.js space mirrored in z.
public static class RicoDiceRoll {
    public const float DieHalf=.95f;
    // 54 degrees: the camera elevation shared by the camera, the table and the pointer mapping.
    public const float Elevation=Mathf.PI*.3f;
    public static readonly float Foreshortening=Mathf.Sin(Elevation);

    public struct Bounds{public float halfX,halfZ,startZ,shift,top;}
    // diceTableBounds: the table is the screen; its four gold rails sit on the four screen edges and the
    // top rail is thicker (1.4). startZ is three.js z (toward the camera); Unity z is -startZ.
    public static Bounds Table(float width,float height){
        float halfHeight=4.5f*height/Mathf.Max(1,width),c=Mathf.Cos(Elevation),s=Foreshortening,top=1.4f;
        float halfZ=Mathf.Max(DieHalf*3,(2*halfHeight-.34f*c)/(2*s)-.39f-top/2);
        return new Bounds{halfX=4.05f,halfZ=halfZ,startZ=halfZ-DieHalf*2.1f,shift=(halfZ+.39f+top)*s+.34f*c-halfHeight,top=top};
    }

    public struct Impact{public float time,speed;public bool wall;}
    public sealed class Plan{
        public readonly List<Vector3> p=new List<Vector3>();
        public readonly List<Quaternion> q=new List<Quaternion>();
        public readonly List<Impact> impacts=new List<Impact>();
        public Vector3 axis;public float duration,vx,vz;public bool rested;
    }

    [ExecuteAlways] sealed class Contact : MonoBehaviour {
        public Collider floor;public List<Impact> impacts;public int step;float last=-1;
        void OnCollisionEnter(Collision c){
            float t=step/120f,speed=0;
            for(int i=0;i<c.contactCount;i++){var k=c.GetContact(i);speed=Mathf.Max(speed,Mathf.Abs(Vector3.Dot(c.relativeVelocity,k.normal)));}
            if(speed<1.1f||t<.05f)return;
            var hit=new Impact{time=t,speed=speed,wall=c.collider!=floor};
            if(t-last>.075f){last=t;impacts.Add(hit);}
            else if(impacts.Count>0&&speed>impacts[impacts.Count-1].speed)impacts[impacts.Count-1]=hit;
        }
    }

    static Scene world;static PhysicsScene physics;
    // A gesture (dx, dy design px over `duration` ms, y down) on a width x height view, from the die's
    // pose (Unity space). Retries a wedged trajectory with a different spin, as the web does.
    public static Plan Throw(float dx,float dy,float duration,float width,float height,Vector3 start,Quaternion rotation){
        Plan plan=null;
        for(int attempt=0;attempt<5;attempt++){plan=Simulate(dx,dy,duration,width,height,start,rotation,attempt);if(plan.rested)break;}
        return plan;
    }
    static Plan Simulate(float dx,float dy,float duration,float width,float height,Vector3 start,Quaternion rotation,int attempt){
        if(!world.IsValid()){
#if UNITY_EDITOR
            // The probe runs in edit mode, where a preview scene carries its own physics.
            if(!Application.isPlaying)world=UnityEditor.SceneManagement.EditorSceneManager.NewPreviewScene();else
#endif
            world=SceneManager.CreateScene("Dice Physics",new CreateSceneParameters(LocalPhysicsMode.Physics3D));
            physics=world.GetPhysicsScene();
        }
        Physics.gravity=new Vector3(0,-15.5f,0);
        var b=Table(width,height);
        var made=new List<Object>();
        GameObject Body(string name,Vector3 at,Vector3 size,PhysicsMaterial m){
            var go=new GameObject(name);SceneManager.MoveGameObjectToScene(go,world);go.transform.position=at;
            var box=go.AddComponent<BoxCollider>();box.size=size;box.sharedMaterial=m;made.Add(go);return go;
        }
        // Felt (die-felt contact .12 friction, .51 restitution) and walls (.025, .3).
        var felt=new PhysicsMaterial("Felt"){dynamicFriction=.12f,staticFriction=.12f,bounciness=.51f,frictionCombine=PhysicsMaterialCombine.Minimum,bounceCombine=PhysicsMaterialCombine.Minimum};
        var rail=new PhysicsMaterial("Rail"){dynamicFriction=.025f,staticFriction=.025f,bounciness=.3f,frictionCombine=PhysicsMaterialCombine.Minimum,bounceCombine=PhysicsMaterialCombine.Minimum};
        var dieMat=new PhysicsMaterial("Die"){dynamicFriction=1,staticFriction=1,bounciness=1,frictionCombine=PhysicsMaterialCombine.Minimum,bounceCombine=PhysicsMaterialCombine.Minimum};
        made.Add(felt);made.Add(rail);made.Add(dieMat);
        var floor=Body("Floor",new Vector3(0,-1,0),new Vector3(40,2,60),felt).GetComponent<Collider>();
        Body("Left",new Vector3(-b.halfX,10,0),new Vector3(.22f,24,b.halfZ*2),rail);
        Body("Right",new Vector3(b.halfX,10,0),new Vector3(.22f,24,b.halfZ*2),rail);
        Body("Far",new Vector3(0,10,b.halfZ),new Vector3(9,24,.22f),rail);
        Body("Near",new Vector3(0,10,-b.halfZ),new Vector3(9,24,.22f),rail);
        float seconds=Mathf.Max(.1f,duration/1000);
        float vx=Mathf.Clamp(dx/seconds/width*6,-11,11),vz=-Mathf.Clamp(dy/seconds/height*11,-18,12),force=Mathf.Min(7.8f,Mathf.Sqrt(vx*vx+vz*vz)*1.07f);
        var die=Body("Die",new Vector3(Mathf.Clamp(start.x,-b.halfX+DieHalf+.2f,b.halfX-DieHalf-.2f),start.y,Mathf.Clamp(start.z,-b.halfZ+DieHalf+.2f,b.halfZ-DieHalf-.2f)),Vector3.one*DieHalf*2,dieMat);
        die.transform.rotation=rotation;
        var rb=die.AddComponent<Rigidbody>();
        rb.mass=1;rb.sleepThreshold=0;rb.maxAngularVelocity=200;rb.solverIterations=10;rb.solverVelocityIterations=4;
        rb.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;rb.interpolation=RigidbodyInterpolation.None;
        var plan=new Plan{vx=vx,vz=vz};
        var contact=die.AddComponent<Contact>();contact.floor=floor;contact.impacts=plan.impacts;
        rb.linearVelocity=new Vector3(vx*1.07f,4.9f+force*.26f,vz*1.07f);
        // Forward rolling: the spin at the felt contact opposes the travel (v + w x r).
        rb.angularVelocity=new Vector3(vz/DieHalf*1.45f,vx*.65f+2+attempt*.73f,-vx/DieHalf*1.45f);
        float oldBounce=Physics.bounceThreshold;Physics.bounceThreshold=.5f;
        int stable=0,steps=attempt<4?720:1200;
        for(int i=0;i<steps;i++){
            // Free launch, then a felt drag that grows over 2.2 s from 2.7 s (cannon damping -> PhysX).
            float drag=Mathf.Clamp01((i/120f-2.7f)/2.2f);
            rb.linearDamping=-Mathf.Log(1-(.055f+drag*.5f));rb.angularDamping=-Mathf.Log(1-(.05f+drag*.5f));
            felt.dynamicFriction=felt.staticFriction=.12f+drag*.3f;
            // A resilient rail releases the die before it can wedge between wall and felt.
            var pos=rb.position;var vel=rb.linearVelocity;
            if(b.halfX-Mathf.Abs(pos.x)<1.79f&&pos.y<1.78f&&Mathf.Abs(vel.x)<1.85f)rb.AddForce(new Vector3(-Mathf.Sign(pos.x)*42,0,0));
            if(b.halfZ-Mathf.Abs(pos.z)<1.79f&&pos.y<1.78f&&Mathf.Abs(vel.z)<1.85f)rb.AddForce(new Vector3(0,0,-Mathf.Sign(pos.z)*42));
            contact.step=i+1;
            physics.Simulate(1/120f);
            plan.p.Add(rb.position);plan.q.Add(rb.rotation);
            var up=Quaternion.Inverse(rb.rotation)*Vector3.up;
            float t=(i+1)/120f,flat=Mathf.Max(Mathf.Abs(up.x),Mathf.Max(Mathf.Abs(up.y),Mathf.Abs(up.z)));
            stable=t>1.5f&&flat>.9999f&&rb.linearVelocity.sqrMagnitude<.0025f&&rb.angularVelocity.sqrMagnitude<.0025f?stable+1:0;
            if(stable>=12)break;
        }
        Physics.bounceThreshold=oldBounce;
        plan.rested=stable>=12;
        var rest=Quaternion.Inverse(rb.rotation)*Vector3.up;
        Vector3 best=Vector3.up;float dot=-2;
        foreach(var axis in RicoDiceMesh.Faces){float d=Vector3.Dot(rest,axis);if(d>dot){dot=d;best=axis;}}
        plan.axis=best;
        // Keep the stopped pose still for a quarter second before the face is announced.
        for(int i=0;i<30;i++){plan.p.Add(plan.p[plan.p.Count-1]);plan.q.Add(plan.q[plan.q.Count-1]);}
        plan.duration=Mathf.Min(4.8f,plan.p.Count/120f);
        foreach(var o in made)Object.DestroyImmediate(o);
        return plan;
    }
}
