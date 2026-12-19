// The same rounds through RicoEconomy.cs, in the format of ref.cjs. Usage: eco.dll N SEED OUT
using System;using System.IO;using System.Linq;using System.Text;
static class P{
 static void Main(string[] a){
  int n=int.Parse(a[0]);uint seed=uint.Parse(a[1]);
  Func<double> rnd=()=>{seed=unchecked(seed*1664525u+1013904223u);return seed/4294967296.0;};
  var e=new RicoEconomy(505000,rnd);var sb=new StringBuilder();long[] st={100,250,500,1000,10};
  for(int i=1;i<=n;i++){
   long stake=e.CloverFreeBet!=0?e.CloverFreeBet:st[i%5];
   if(e.Cost(stake)>e.Balance)e.Balance+=500000;
   var r=e.Round(stake);
   string J<T>(System.Collections.Generic.IEnumerable<T> v,string s="")=>string.Join(s,v);
   string dice=r.Dice==null?"-":r.Dice.Value+"/"+r.Dice.Index+"/"+J(r.Dice.Faces);
   string def=r.Defense==null?"-":r.Defense.Cell+"/"+r.Defense.Replacement+"/"+J(r.Defense.Before);
   string fe=r.Feature==null?"-":r.Feature.Sym+"/"+J(r.Feature.Grid,":")+"/"+r.Feature.Rounds.Count+"/"+r.Feature.Res.WinUnits;
   string wh=r.Wheel==null?"-":r.Wheel.Multiplier+"/"+r.Wheel.Index+"/"+r.Wheel.WinUnits;
   sb.Append(string.Join(",",new object[]{i,J(r.Grid," "),r.Cost,r.Net,r.WinUnits,r.Shields,r.Peaches,e.BankUnits,r.CloverFreeBet,r.Spins,r.Balance,
    r.Villain,dice,r.Stolen,def,fe,wh,r.CedarAward,r.FreeSpinAward?1:0,J(r.WheelLines),J(r.Res.Lines),J(r.Res.Cells)})).Append('\n');
  }
  File.WriteAllText(a[2],sb.ToString());
 }
}
