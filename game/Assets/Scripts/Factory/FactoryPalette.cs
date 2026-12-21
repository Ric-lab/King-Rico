using System.Collections.Generic;
using UnityEngine;

namespace KingRico.Factory {
    // The art bible of the coin factory: the single source of color. Every material of the diorama, the coins,
    // the labels and the HUD comes from here (editor builders save the KR/Toy ones as assets).
    public static class FactoryPalette {
        public static Color Hex(string h,float k=1){ColorUtility.TryParseHtmlString("#"+h,out var c);return new Color(c.r*k,c.g*k,c.b*k,c.a);}
        public struct Look{public string c,shade;public float spec,gloss,reflect,rim,grad;public Color emit;public bool vc;}
        static Look L(string c,string shade="9e8cdb",float spec=.2f,float gloss=40,float reflect=0,float rim=.25f,float grad=.35f,Color emit=default,bool vc=true)
            =>new Look{c=c,shade=shade,spec=spec,gloss=gloss,reflect=reflect,rim=rim,grad=grad,emit=emit,vc=vc};
        public static readonly Dictionary<string,Look> Looks=new(){
            ["KR_Porcelain"]=L("ded8ff","aca4e2",.18f,42,.04f,.12f,0,default,false),
            ["KR_Belt"]=L("9278de","aca4e2",.18f,42,.04f,.12f,0,default,false),
            ["KR_Ridge"]=L("c4b6ff","aca4e2",.18f,42,.04f,.12f,0,default,false),
            ["KR_Tower"]=L("ffdfc3","aca4e2",.18f,42,.04f,.12f,0,default,false),
            ["KR_Lip"]=L("fff2d8","aca4e2",.18f,42,.04f,.12f,0,default,false),
            ["KR_Base"]=L("494584","aca4e2",.18f,42,.04f,.12f,0,default,false),
            ["KR_Melt"]=L("ffbd24","aca4e2",.18f,42,.04f,.12f,0,Hex("ff8500",1.2f),false),
            ["KR_GunViolet"]=L("5524c5","8173bc",.38f,72,.28f,.08f,0,default,false),
            ["KR_GunRim"]=L("ffae16","8173bc",1.25f,72,.6f,.08f,0,default,false),
            ["KR_GunSteel"]=L("ced5fa","8173bc",1.25f,72,.68f,.08f,0,default,false),
            ["KR_GunShadow"]=L("271558","8173bc",.38f,72,.22f,.08f,0,default,false),
            ["KR_GunGuide"]=L("9072ff","8173bc",.38f,72,.28f,.08f,0,default,false),
            ["KR_GunPorcelain"]=L("f3eaff","8173bc",.38f,72,.12f,.08f,0,default,false),
            ["KR_GunBore"]=L("421e27","8173bc",.38f,72,.28f,.08f,0,default,false),
            ["KR_GunWall"]=L("182d68","8173bc",.025f,72,0f,.08f,0,default,false),
            ["KR_GunTrim"]=L("38519b","8173bc",.38f,72,.14f,.08f,0,default,false),
            ["KR_Floor"]=L("3f1e80","6a5aa8",.15f,30,0,.1f,0),
            ["KR_FloorAlt"]=L("4a2492","6a5aa8",.15f,30,0,.1f,0),
            ["KR_Grout"]=L("1f0d40","6a5aa8",0,8,0,0,0),
            ["KR_Wall"]=L("7330d8","8a7ad0",.1f,20,0,.15f,.45f),
            ["KR_WallAlt"]=L("5d23b8","8a7ad0",.1f,20,0,.15f,.45f),
            ["KR_Gold"]=L("ffc23a","c77a2a",1.1f,60,.55f,.4f,0),
            ["KR_Block"]=L("fdebd0","b4a6e0",.15f,24,0,.3f,.35f),
            ["KR_BlockTop"]=L("fff6e6","c4b8ec",.25f,40,0,.3f,0),
            ["KR_Plinth"]=L("7a3ff0","8a7ad0",.3f,40,0,.25f,0),
            // King Rico park: mowed lawn, hills, round trees, clouds and the cyclorama sky (KR/Sky in Unity).
            ["KR_Grass"]=L("6cc23a","7fa8c8",.12f,20,0,.12f,0),
            ["KR_GrassAlt"]=L("65ba36","7fa8c8",.12f,20,0,.12f,0),
            ["KR_Hill"]=L("4fa83a","8fb4d8",.1f,16,0,.25f,.3f),
            ["KR_Leaf"]=L("3f9e3a","8fb4d8",.2f,24,0,.3f,.45f),
            ["KR_LeafAlt"]=L("58b83e","8fb4d8",.2f,24,0,.3f,.45f),
            ["KR_Trunk"]=L("9a6438","b09ad0",.1f,16,0,.15f,0),
            ["KR_Cloud"]=L("ffffff","c2d8ff",.05f,10,0,.45f,.25f),
            ["KR_Cream"]=L("fff1d6","c4b8ec",.3f,40,0,.3f,0),
            ["KR_Violet"]=L("7a3ff0","8a7ad0",.3f,40,0,.25f,0),
            ["KR_Chest"]=L("d8343e","b07ab8",.5f,50,.1f,.35f,.25f),
            ["KR_ChestDark"]=L("5e1226","3a0a20",.15f,20,0,.05f,0),
            // Aged gold for the chest frame, so the bright coins read apart from it (GPT, #31).
            ["KR_ChestGold"]=L("cf9a34","8a4a1e",.6f,45,.3f,.25f,.2f),
            ["KR_Sky"]=L("8fd0ff"),
            ["KR_Blue"]=L("2f7bff","8da0f0",.4f,50,.1f,.3f,0),
            ["KR_BlueLight"]=L("74bbff","8da0f0",.6f,60,.1f,.3f,0),
            ["KR_BlueDark"]=L("1d56dc","8da0f0",.5f,50,.1f,.35f,0),
            ["KR_Dark"]=L("2d2448","8a7ad0",.4f,40,.1f,.2f,0),
            ["KR_Green"]=L("2fbf45","8fb0c8",.3f,40,0,.3f,0),
            ["KR_GreenLight"]=L("86e872","8fb0c8",.4f,50,0,.3f,0),
            ["KR_Metal"]=L("d9dde9","9aa0c8",1.4f,90,.8f,.4f,0),
            ["KR_Red"]=L("f0344f","b07ab8",.5f,50,.1f,.35f,0),
            ["KR_RedDark"]=L("b81d3b","b07ab8",.5f,50,.1f,.35f,0),
            ["KR_White"]=L("fff7ef","b9abea",.6f,60,.1f,.3f,0),
            ["KR_Cart"]=L("2fc24a","8fb0c8",.5f,50,.1f,.35f,.3f),
            ["KR_CartDark"]=L("17852c","8fb0c8",.4f,40,.1f,.3f,0),
            ["KR_Glow"]=L("6cff7a","ffffff",0,8,0,0,0,Hex("4dff66",2.6f)),
            ["KR_Slot"]=L("ebe2f6","b9abea",.1f,20,0,.2f,0),
            ["KR_SlotMark"]=L("c8b5ea","b9abea",.1f,20,0,.2f,0),
            // Light gold on the faces, amber on the edge, a paler crown (GPT, #31).
            ["KR_Coin"]=L("ffcc33","d47a1c",1.3f,70,.6f,.45f,0,Hex("5a2800",.45f),false),
            ["KR_CoinEdge"]=L("e8871a","a8420f",1.1f,60,.5f,.4f,0,Hex("4a1400",.4f),false),
            ["KR_CoinStar"]=L("ffe58a","d08a2a",1.4f,80,.7f,.5f,0,Hex("6a3800",.4f),false),
            // The same coins deep in the chest's heap, where neighbours block the light (contact occlusion).
            ["KR_CoinDeep"]=L("c98f1c","8a4210",.8f,60,.35f,.2f,0,Hex("3a1800",.3f),false),
            ["KR_CoinEdgeDeep"]=L("a85a10","6a2408",.6f,50,.25f,.15f,0,Hex("2a0c00",.3f),false),
            ["KR_CoinStarDeep"]=L("d6a84a","8a5018",.8f,70,.4f,.2f,0,Hex("3a2000",.3f),false),
            // Pilot piece line (?linha=1): lava, ores, steel bars and the four painted toy pieces.
            ["KR_Lava"]=L("ff4a12","c0200a",.3f,30,0,.2f,0,Hex("ff3000",.9f),false),
            ["KR_Basalt"]=L("381c56","624498",.055f,32,.025f,.075f,.1f,default,false),
            ["KR_SilverOre"]=L("ccddf6","666590",1.45f,88,.38f,.31f,0,default,false),
            ["KR_OreGold"]=L("efb854","ae6033",1.2f,66,.42f,.17f,0,Hex("e89321",.14f),false),
            ["KR_OreGlass"]=L("74dafe","3852ab",2.1f,110,.66f,.7f,0,default,false),
            ["KR_GemDepth"]=L("008562","075245",1f,70,.1f,.08f,0,default,false),
            ["KR_GemLight"]=L("83ffcc","25b98c",1f,70,.16f,.12f,0,default,false),
            ["KR_OreFleck"]=L("31ef8c","178063",1.1f,60,.14f,.12f,0,Hex("09bd52",.28f),false),
            ["KR_OreRaw"]=L("6f7f99","5a5a8a",.15f,20,0,.2f,.2f),
            ["KR_OreDirt"]=L("7a5236","5a3a4a",.05f,12,0,.1f,0),
            ["KR_OreClean"]=L("a9c8ee","8a9ad8",.7f,60,.3f,.4f,0),
            ["KR_Bar"]=L("c9d3e2","8a92c0",1.3f,80,.7f,.4f,0,default,false),
            ["KR_CoinRecess"]=L("65789e","3c496f",.55f,64,.16f,.12f,0,default,false),
            ["KR_BarStamp"]=L("536387","323857",.65f,60,.12f,.1f,0,default,false),
            ["KR_PieceRed"]=L("ff2f4a","b04a8a",.6f,60,.1f,.35f,0,default,false),
            ["KR_PieceYellow"]=L("ffc81a","c78a2a",.6f,60,.1f,.35f,0,default,false),
            ["KR_PieceBlue"]=L("1f86ff","6a7ae0",.6f,60,.1f,.35f,0,default,false),
            ["KR_PieceGreen"]=L("23d24a","6aa88a",.6f,60,.1f,.35f,0,default,false),
            ["KR_PieceDot"]=L("ffffff","c4b8ec",.5f,50,0,.3f,0,default,false),
        };
        public static Material Make(string name,Shader toy){
            if(!Looks.TryGetValue(name,out var l)){Debug.LogWarning("KR_NOMAT "+name);l=L("ff00ff");}
            var m=new Material(toy){name=name};
            m.SetColor("_BaseColor",Hex(l.c));m.SetColor("_ShadeColor",Hex(l.shade));
            m.SetFloat("_Spec",l.spec);m.SetFloat("_Gloss",l.gloss);m.SetFloat("_Reflect",l.reflect);
            m.SetColor("_RimColor",new Color(1,.9f,.8f,l.rim));m.SetFloat("_GradAmount",l.grad);
            if(name=="KR_Basalt")m.SetColor("_RimColor",new Color(.75f,.66f,1,l.rim));
            if(name=="KR_SilverOre")m.SetFloat("_SilverFilm",.74f);
            m.SetColor("_EmissionColor",l.emit);m.SetFloat("_UseVC",l.vc?1:0);
            return m;
        }
        // Flat toy plastic for labels and pills (no baked occlusion).
        public static Material Flat(string name,Shader toy,Color c,Color emit){
            var m=new Material(toy){name=name};m.SetColor("_BaseColor",c);m.SetColor("_ShadeColor",new Color(.85f,.85f,.9f));
            m.SetFloat("_Wrap",1);m.SetFloat("_UseVC",0);m.SetFloat("_Spec",.5f);m.SetColor("_EmissionColor",emit);m.SetColor("_RimColor",new Color(1,1,1,.2f));return m;
        }
        public static Material Glow(Shader glow,Color c,int shape,float soft=2){
            var m=new Material(glow);m.SetColor("_Color",c);m.SetFloat("_Shape",shape);m.SetFloat("_Softness",soft);return m;
        }
        public static string Clean(string n){int i=n.IndexOf('.');n=i>0?n.Substring(0,i):n;i=n.IndexOf(' ');return i>0?n.Substring(0,i):n;}

        // Studio environment for metals and coins: bright top, warm horizon, violet floor.
        public static Cubemap Environment(){
            const int size=64;var cube=new Cubemap(size,TextureFormat.RGBAHalf,true){name="Factory Environment"};
            foreach(CubemapFace f in System.Enum.GetValues(typeof(CubemapFace))){
                if(f==CubemapFace.Unknown)continue;
                var px=new Color[size*size];
                for(int y=0;y<size;y++)for(int x=0;x<size;x++){
                    float v=1-y/(size-1f);
                    px[y*size+x]=f==CubemapFace.PositiveY?Hex("fff6ec",2.2f):f==CubemapFace.NegativeY?Hex("3a1470",.5f):Color.Lerp(Hex("4a1a8a",.7f),Hex("ffe6c8",1.6f),Mathf.SmoothStep(0,1,v));
                }
                cube.SetPixels(px,f);
            }
            cube.Apply(true);return cube;
        }
    }
}
