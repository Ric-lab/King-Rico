namespace KingRico.Factory {
    // The rules of the pilot piece line (Ricardo and GPT, #31), with no visuals: LineGame draws what this says.
    // Every machine works in one shared cycle of 810 ms. A job starts on a cycle boundary and ends on the next
    // one (the claw's two jobs take one cycle each). At a boundary, finished jobs hand their goods on first, then
    // new jobs start from the end of the line back to its start, so a place freed this boundary can be used now.
    //   tap      -> queue (no tap is ever lost)
    //   crusher  1 raw -> 1 clean on the tray (12 places)
    //   claw     takes 2 cleans (pick cycle), carries them into the lava (carry cycle)
    //   lava     pours 1 bar onto the rack (4 places)
    //   oven     4 bars -> 1 piece (shuffled set of four: red square, yellow line, blue corner, green T)
    //   paint    colours the piece, which lands in its bin on the stock shelf
    public class LineSim {
        public const float Cycle=.81f;
        public const int TrayMax=12,RackMax=4,QueueMax=99;
        public int queue,tray,rack,made,cycles;
        public bool crushing,pouring,metal,moulding,painting;
        public int claw;            // 0 open over the tray, 1 picking a pair, 2 carrying it to the lava
        public int mouldShape,paintShape;
        public int[] stock=new int[4];
        public bool built;          // the Ferris wheel in the Park (costs one piece of each colour, as on the Web)
        public float t;             // time inside the current cycle
        public System.Action boundary;

        public bool Tap(){
            if(queue>=QueueMax)return false;
            bool start=Idle;
            queue++;
            if(start){t=0;Boundary();}
            return true;
        }
        // Keep a permutation across reloads. Legacy saves finish their ordered set first.
        int[] order={0,1,2,3};
        readonly System.Random draw=new System.Random();
        int NextShape(){
            if(made%4==0){
                for(int i=3;i>0;i--){
                    int j=draw.Next(i+1);
                    (order[i],order[j])=(order[j],order[i]);
                }
            }
            return order[made++%4];
        }
        public float Phase=>t/Cycle;
        // Nothing moves and nothing will until the next tap (a lone clean, or up to 3 bars, may wait).
        public bool Idle=>queue==0&&!crushing&&claw==0&&!metal&&!pouring&&!moulding&&!painting&&tray<2&&rack<RackMax;
        public bool CanBuild{get{if(built)return false;foreach(var k in stock)if(k<1)return false;return true;}}
        public bool Build(){if(!CanBuild)return false;for(int k=0;k<4;k++)stock[k]--;built=true;return true;}
        public int Wheel{get{int n=0;foreach(var k in stock)if(k>0)n++;return n;}}

        public void Advance(float dt){
            t+=dt;
            while(t>=Cycle){t-=Cycle;Boundary();}
        }
        void Boundary(){
            cycles++;
            // Finished jobs hand on their goods.
            if(painting){stock[paintShape]++;painting=false;}
            bool piece=moulding;moulding=false;
            if(pouring){pouring=false;rack++;}
            if(claw==2){claw=0;metal=true;}else if(claw==1)claw=2;
            if(crushing){crushing=false;tray++;}
            // New jobs, from the end of the line back to its start.
            if(piece){painting=true;paintShape=mouldShape;}
            if(rack>=RackMax){rack-=RackMax;moulding=true;mouldShape=NextShape();}
            if(metal&&rack<RackMax){metal=false;pouring=true;}
            if(claw==0&&tray>=2&&!metal){tray-=2;claw=1;}
            if(queue>0&&tray<TrayMax){queue--;crushing=true;}
            boundary?.Invoke();
        }

        // What is saved when the player leaves: jobs in progress are folded into where their goods would go.
        [System.Serializable] public class Saved{public int queue,tray,rack,made;public bool metal,built;public int[] order;public int[] stock=new int[4];}
        public Saved Save(){
            var s=new Saved{order=(int[])order.Clone(),queue=queue+(crushing?1:0),tray=tray+(claw==1?2:0),rack=rack+(pouring?1:0),made=made,metal=metal||claw==2,built=built,stock=(int[])stock.Clone()};
            if(moulding)s.stock[mouldShape]++;
            if(painting)s.stock[paintShape]++;
            return s;
        }
        public void Load(Saved s){
            if(s==null)return;
            queue=s.queue;tray=System.Math.Min(s.tray,TrayMax);rack=System.Math.Min(s.rack,RackMax);made=s.made;metal=s.metal;built=s.built;
            if(s.order!=null&&s.order.Length==4){
                int mask=0;
                foreach(int k in s.order)if(k>=0&&k<4)mask|=1<<k;
                if(mask==15)order=(int[])s.order.Clone();
            }
            if(s.stock!=null&&s.stock.Length==4)stock=(int[])s.stock.Clone();
        }
        public override string ToString()=>$"q={queue} tray={tray} claw={claw} metal={(metal?1:0)} pour={(pouring?1:0)} rack={rack} mould={(moulding?1:0)} paint={(painting?1:0)} stock={stock[0]},{stock[1]},{stock[2]},{stock[3]} made={made} wheel={(built?1:0)} idle={(Idle?1:0)}";
    }
}
