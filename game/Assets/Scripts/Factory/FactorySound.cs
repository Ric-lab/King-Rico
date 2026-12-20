using UnityEngine;

namespace KingRico.Factory {
    // Every sound of the factory is synthesized here at load: no recorded files. Short clips, played from a
    // small pool of sources with a little pitch spread so a stream of coins never sounds like one loop.
    public class FactorySound : MonoBehaviour {
        const int Rate=44100;
        AudioSource[] pool;int next;
        public AudioClip fire,clink,tick,cash,buy,stage,deny,tap;
        float lastClink;
        public bool muted;

        void Awake(){
            pool=new AudioSource[12];
            for(int i=0;i<pool.Length;i++){var s=gameObject.AddComponent<AudioSource>();s.playOnAwake=false;s.spatialBlend=0;pool[i]=s;}
            fire=Make("Fire",.32f,Fire);
            clink=Make("Clink",.22f,t=>Bell(t,new[]{2350f,3720f,5480f},new[]{1f,.55f,.3f},22));
            tick=Make("Tick",.08f,t=>Bell(t,new[]{1650f,2900f},new[]{.8f,.35f},60));
            cash=Make("Cash",.7f,Cash);
            buy=Make("Buy",.5f,t=>Arp(t,new[]{523.25f,659.25f,783.99f,1046.5f},.07f,.22f));
            stage=Make("Stage",1.6f,Stage);
            deny=Make("Deny",.2f,t=>Tri(t*170)*.35f*Env(t,.01f,.18f));
            tap=Make("Tap",.06f,t=>Tri(t*900)*.4f*Env(t,.002f,.05f));
        }
        public void Play(AudioClip c,float vol=1,float pitch=1){
            if(muted||c==null)return;
            var s=pool[next];next=(next+1)%pool.Length;
            s.clip=c;s.volume=vol;s.pitch=pitch;s.Play();
        }
        // Landings come in bursts; past a dozen a second they only blur, so thin them out.
        public void Clink(float vol=.55f){
            if(Time.unscaledTime-lastClink<.07f)return;lastClink=Time.unscaledTime;
            Play(clink,vol,Random.Range(.88f,1.14f));
        }

        // ---------- synthesis ----------
        delegate float Wave(float t);
        static AudioClip Make(string name,float seconds,Wave w){
            int n=(int)(seconds*Rate);var d=new float[n];float peak=0;
            for(int i=0;i<n;i++){d[i]=w(i/(float)Rate);peak=Mathf.Max(peak,Mathf.Abs(d[i]));}
            if(peak>.95f)for(int i=0;i<n;i++)d[i]*=.95f/peak;
            var clip=AudioClip.Create(name,n,1,Rate,false);clip.SetData(d,0);return clip;
        }
        static float Env(float t,float attack,float decay)=>t<attack?t/attack:Mathf.Exp(-(t-attack)/decay*3f);
        static float Sin(float cycles)=>Mathf.Sin(cycles*Mathf.PI*2);
        static float Tri(float cycles){float p=cycles-Mathf.Floor(cycles);return 4*Mathf.Abs(p-.5f)-1;}
        static uint seed=12345;
        static float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return (seed/(float)uint.MaxValue)*2-1;}
        static float Bell(float t,float[] f,float[] a,float decay){
            float s=0;for(int i=0;i<f.Length;i++)s+=Sin(f[i]*t)*a[i]*Mathf.Exp(-t*decay*(1+i*.6f));
            return s*.5f*Mathf.Clamp01(t*3000);
        }
        // A soft circus cannon: a falling thump with a puff of air.
        static float Fire(float t){
            float ph=(150/9f)*(1-Mathf.Exp(-t*9))+45*t;
            return Sin(ph)*.9f*Env(t,.004f,.12f)+Noise()*.25f*Env(t,.002f,.05f);
        }
        static float Cash(float t){
            float s=Bell(t,new[]{2600f,4100f},new[]{.8f,.4f},18);
            if(t>.07f)s+=Bell(t-.07f,new[]{3100f,4800f},new[]{.7f,.35f},18);
            if(t>.12f){float u=t-.12f;s+=(Sin(1318.5f*u)+Sin(1975.5f*u)*.7f+Sin(2637f*u)*.3f)*.28f*Env(u,.004f,.32f);}
            return s;
        }
        static float Arp(float t,float[] notes,float step,float decay){
            float s=0;
            for(int i=0;i<notes.Length;i++){float u=t-i*step;if(u<0)break;s+=(Tri(notes[i]*u)*.6f+Sin(notes[i]*2*u)*.25f)*.4f*Env(u,.005f,decay);}
            return s;
        }
        static float Stage(float t){
            float s=Arp(t,new[]{392f,523.25f,659.25f,783.99f,1046.5f},.09f,.35f);
            if(t>.5f){float u=t-.5f;foreach(var f in new[]{523.25f,659.25f,783.99f,1046.5f})s+=(Tri(f*u)*.5f+Sin(f*2*u)*.2f)*.16f*Env(u,.02f,.9f);}
            return s;
        }
    }
}
