using System.Collections.Generic;
using UnityEngine;

// Every texture, font and material the game draws, referenced from the project instead of Resources.
// Editor/RicoBuilder.cs fills it from Assets/Art (textures from Tools/bake-art.sh and Art/bake.txt).
[CreateAssetMenu(menuName="King Rico/Art")]
public sealed class RicoArt : ScriptableObject {
    [System.Serializable]
    public struct Piece {
        public string key;
        public Texture2D texture;
        public bool placed;   // the piece has a web rectangle (spot)
        public Rect spot;     // x, y (down), w, h in design pixels
    }
    public Font font;
    public Material sprite,plate;
    public Piece[] pieces=new Piece[0];

    Dictionary<string,Piece> table;
    Dictionary<string,Piece> Table{get{
        if(table==null){table=new Dictionary<string,Piece>();foreach(var p in pieces)table[p.key]=p;}
        return table;
    }}
    public Texture2D Texture(string key)=>Table.TryGetValue(key,out var p)?p.texture:null;
    public bool TrySpot(string key,out Rect spot){spot=default;if(!Table.TryGetValue(key,out var p)||!p.placed)return false;spot=p.spot;return true;}
    public int Spots{get{int n=0;foreach(var p in pieces)if(p.placed)n++;return n;}}
    void OnValidate(){table=null;}
}
