// Base game rules of King Rico V2: bets, the idle tape and the 8 paylines.
// The WebGL build settles rounds with the Circus v9 engine (Plugins/Rico.jslib); the editor
// and the tests use Evaluate, checked against the web preview by Editor/V9.cs.
public static class RicoRules {
    public static readonly int[] Stakes={100,250,500,1000,2500,5000,10000,25000,50000,100000,250000,500000,1000000};
    // Symbols shown on the tape while it runs, and drawn at random by the editor.
    public static readonly int[] Tape={0,10,2,8,12,6,0,11,5,13,14};
    // Cells of each payline in the 3 x 3 grid (index = row * 3 + column).
    public static readonly int[,] Paths={{0,1,2},{3,4,5},{6,7,8},{0,4,8},{2,4,6},{0,3,6},{1,4,7},{2,5,8}};
    static readonly int[] Rates={7,0,5,0,0,0,10,0,15,0,3,0,0,0,0};

    // Base win in cents for `cost`; `mask` marks the cells of every matched line.
    public static int Evaluate(int[] grid,int cost,out int mask){
        mask=0;int total=0,paid=0;
        for(int i=0;i<8;i++){
            int k=grid[Paths[i,0]];
            if(k!=grid[Paths[i,1]]||k!=grid[Paths[i,2]])continue;
            if(Rates[k]>0){total+=Rates[k]*(i<3?2:i<5?3:1);paid++;}
            for(int j=0;j<3;j++)mask|=1<<Paths[i,j];
        }
        return (int)(((long)cost*total*(paid==8?10:1)+5)/10);
    }
}
