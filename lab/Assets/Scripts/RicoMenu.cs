using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using static RicoLayout;

// The gear's Menu (ui/menu.js MenuPanel with the park.css polish) and the paytable it opens
// (the `pays` overlay of Fortune Circus.dc.html), as in the web preview V-26 at 390 x 844.
// While either is open the game clock and every sound stop (pauseGame), like the web.
// Levels OFF / 50% / 100% for music, effects and vibration are kept on this device (PlayerPrefs).
public sealed class RicoMenu : RicoPart {
    // Touch actions (RicoTap): close, fullscreen, paytable, back from the paytable, then the
    // levels as 10 + row * 3 + level (rows: music, effects, vibration).
    public const int Close=0,Full=1,Pays=2,ClosePays=3,Level=10;

    [SerializeField] GameObject menu,pays;
    [SerializeField] RectTransform panel,lower;
    [SerializeField] Image shade,paysShade,blocker;
    // CSS plates drawn by Rico/UIPlate: each image, its plate size (design px) and its look.
    [SerializeField] Image[] plates;
    [SerializeField] Vector2[] plateSizes;
    [SerializeField] int[] plateLooks;
    // The selected pill and the label of each level button (row * 3 + level).
    [SerializeField] Image[] pills=new Image[9];
    [SerializeField] TMP_Text[] levelTexts=new TMP_Text[9];
    [SerializeField] GameObject fullRow;
    [SerializeField] TMP_Text fullLabel;

    // Plate looks; the radial ones hold their CSS ellipse as fractions (center of the half size,
    // radii of the full size) and get it in px when sized.
    static readonly Color Clear=new Color(0,0,0,0);
    static Look Flat(Color c,float radius)=>new Look{top=c,mid=c,bot=c,stop=.5f,edge=Clear,lip=Clear,radius=radius};
    static readonly Look[] Looks={
        // 0 box-shadow 0 0 0 2px #7a4208 and the drop shadow 0 24px 56px of the dialog.
        new Look{top=Hex("7a4208"),mid=Hex("7a4208"),bot=Hex("7a4208"),stop=.5f,edge=Hex("7a4208"),lip=Clear,radius=26,shade=.84f},
        // 1 .kr-menu-dialog: radial-gradient(130% 60% at 50% 0%, #5f1796, #360959 48%, #220439), 3 px #f7ca4f, (the inset top light is left out: the plate shine runs down the sides).
        new Look{top=Hex("5f1796"),mid=Hex("360959"),bot=Hex("220439"),stop=.48f,edge=Hex("f7ca4f"),lip=Clear,radius=24,border=3,radial=2,ellipse=new Vector4(0,-1,1.3f,.6f)},
        // 2 .kr-menu-header: linear-gradient(180deg, rgba(255,222,118,.14), transparent).
        new Look{top=Hex("ffde76",.14f),mid=Hex("ffde76",.07f),bot=Hex("ffde76",0),stop=.5f,edge=Clear,lip=Clear,radius=21},
        // 3 .kr-menu-close: red round button, 2 px #ffd86b, lip 3 px #520719.
        new Look{top=Hex("d9385a"),mid=Hex("b32545"),bot=Hex("8c1230"),stop=.5f,edge=Hex("ffd86b"),lip=Hex("520719"),radius=22,border=2,lipH=3,shine=.45f,shade=.45f,mode=1},
        // 4 .kr-menu-levels: rgba(16,3,30,.58).
        Flat(new Color(16/255f,3/255f,30/255f,.58f),17),
        // 5 selected level: linear-gradient(#fff2a4, #ffd04a 45%, #e59412), lip 2.5 px #8a4a05.
        new Look{top=Hex("fff2a4"),mid=Hex("ffd04a"),bot=Hex("e59412"),stop=.45f,edge=Hex("fff2a4"),lip=Hex("8a4a05"),radius=14,lipH=2.5f,shine=.78f,shade=.35f},
        // 6 .kr-menu-progress: rgba(14,2,28,.45), 1 px rgba(255,214,96,.24).
        new Look{top=new Color(14/255f,2/255f,28/255f,.45f),mid=new Color(14/255f,2/255f,28/255f,.45f),bot=new Color(14/255f,2/255f,28/255f,.45f),stop=.5f,edge=Hex("ffd660",.24f),lip=Clear,radius=16,border=1,ring=1},
        // 7 paytable tile: linear-gradient(rgba(255,255,255,.12), .04), inset 1.5 px rgba(255,210,87,.35), radius 14 (x .8609).
        new Look{top=new Color(1,1,1,.12f),mid=new Color(1,1,1,.08f),bot=new Color(1,1,1,.04f),stop=.5f,edge=Hex("ffd257",.35f),lip=Clear,radius=12.05f,border=1.29f,ring=1},
        // 8 directions tile: linear-gradient(rgba(255,210,87,.16), rgba(255,255,255,.05)), inset rgba(255,210,87,.5).
        new Look{top=Hex("ffd257",.16f),mid=new Color(1,.9f,.6f,.105f),bot=new Color(1,1,1,.05f),stop=.5f,edge=Hex("ffd257",.5f),lip=Clear,radius=12.05f,border=1.29f,ring=1},
        // 9 OK: linear-gradient(#ffe27a, #f0a018), box-shadow 0 4px 0 #8a4a05.
        new Look{top=Hex("ffe27a"),mid=Hex("f8c149"),bot=Hex("f0a018"),stop=.5f,edge=Hex("ffe27a"),lip=Hex("8a4a05"),radius=99,lipH=3.44f},
        // 10 .kr-menu-shade: radial-gradient(110% 70% at 50% 18%, rgba(46,10,74,.84), rgba(10,2,22,.88)).
        new Look{top=new Color(46/255f,10/255f,74/255f,.84f),mid=new Color(28/255f,6/255f,48/255f,.86f),bot=new Color(10/255f,2/255f,22/255f,.88f),stop=.5f,edge=Clear,lip=Clear,radial=2,ellipse=new Vector4(0,-.64f,1.1f,.7f)},
        // 11 pays overlay: radial-gradient(120% 80% at 50% 30%, rgba(70,14,100,.97), rgba(12,2,24,.98)).
        new Look{top=new Color(70/255f,14/255f,100/255f,.97f),mid=new Color(41/255f,8/255f,62/255f,.975f),bot=new Color(12/255f,2/255f,24/255f,.98f),stop=.5f,edge=Clear,lip=Clear,radial=2,ellipse=new Vector4(0,-.4f,1.2f,.8f)},
    };
    public const int ShadeLook=10,PaysLook=11;

    const string MusicKey="rico.music",EffectsKey="rico.effects",VibrationKey="rico.vibration";
    readonly int[] levels={1,2,2};
    bool canFull;float lowerShift=-1;Vector2 shadeSize;
    public bool Open=>menu.activeSelf;
    public bool PaysOpen=>pays.activeSelf;
    public int Levels(int row)=>levels[row];

    public override void Bind(RicoGame owner){
        base.Bind(owner);
        for(int i=0;i<plates.Length;i++)Size(plates[i],plateLooks[i],plateSizes[i]);
        levels[0]=PlayerPrefs.GetInt(MusicKey,1);levels[1]=PlayerPrefs.GetInt(EffectsKey,2);levels[2]=PlayerPrefs.GetInt(VibrationKey,2);
        for(int r=0;r<3;r++)levels[r]=Mathf.Clamp(levels[r],0,2);
        game.Sound.Levels(levels[0],levels[1],levels[2]);
#if UNITY_WEBGL && !UNITY_EDITOR
        canFull=RicoCanFullscreen()==1;
#else
        canFull=true;
#endif
        menu.SetActive(false);pays.SetActive(false);shadeSize=Vector2.zero;
        Refresh();
    }
#if UNITY_WEBGL && !UNITY_EDITOR
    [System.Runtime.InteropServices.DllImport("__Internal")]
    static extern int RicoCanFullscreen();
#endif
    // Each plate gets its own material copy on first sizing, then is resized in place.
    readonly System.Collections.Generic.Dictionary<Image,Material> owned=new System.Collections.Generic.Dictionary<Image,Material>();
    void Size(Image img,int look,Vector2 size){
        var l=Looks[look];
        if(l.radial>1)l.ellipse=new Vector4(l.ellipse.x*size.x/2,l.ellipse.y*size.y/2,l.ellipse.z*size.x,l.ellipse.w*size.y);
        if(!owned.TryGetValue(img,out var m)){owned[img]=img.material=RicoHud.PlateMaterial(img.material,l,size.x,size.y);return;}
        m.SetVector("_Size",new Vector4(size.x,size.y,0,0));
        m.SetVector("_Ellipse",l.ellipse);
    }

    // The gear: opens the menu and pauses the game (pauseGame), with the sfxClick tap.
    public void Show(){
        if(Open||PaysOpen)return;
        menu.SetActive(true);Refresh();Pause(true);game.Sound.Tap(RicoSound.Press);
    }
    void Pause(bool on){
        Time.timeScale=on?0:1;
        AudioListener.pause=on;
    }
    public void Tap(int action){
        if(action==Close){menu.SetActive(false);Pause(false);game.Sound.Tap();return;}
        if(action==Pays){menu.SetActive(false);pays.SetActive(true);game.Sound.Tap();return;}
        if(action==ClosePays){pays.SetActive(false);menu.SetActive(true);Refresh();game.Sound.Tap();return;}
        if(action==Full){Screen.fullScreen=!Screen.fullScreen;game.Sound.Tap();return;}
        int row=(action-Level)/3,level=(action-Level)%3;
        if(row<0||row>2)return;
        levels[row]=level;
        PlayerPrefs.SetInt(row==0?MusicKey:row==1?EffectsKey:VibrationKey,level);PlayerPrefs.Save();
        game.Sound.Levels(levels[0],levels[1],levels[2]);
        Refresh();
        // The new level is heard (effects) or felt (hap 'preview', 35 ms) at once.
        if(row==2){if(level>0)game.Sound.Hap(RicoSound.Preview);}
        else game.Sound.Tap();
    }
    void Refresh(){
        var on=Hex("4a1a00");var off=Hex("e8d4ff");
        for(int r=0;r<3;r++)for(int i=0;i<3;i++){
            RicoUI.Show(pills[r*3+i],levels[r]==i);
            levelTexts[r*3+i].color=levels[r]==i?on:off;
        }
        fullLabel.text=FullLabel;
    }

    static string FullLabel=>!Application.isEditor&&Screen.fullScreen?"Sair da tela cheia":"Tela cheia";
    // Each frame: the shades cover the whole view; the dialog keeps 72 px from the top of the view
    // (top: max(72px, ...)) and closes up when the fullscreen row is not offered (iPhone).
    public void Paint(float viewW,float viewH){
        if(!Open&&!PaysOpen)return;
        var view=new Vector2(viewW,viewH);
        if(view!=shadeSize){
            shadeSize=view;
            foreach(var (img,look) in new[]{(shade,ShadeLook),(paysShade,PaysLook)}){
                RicoUI.Place(img,Width/2f,Height/2f,viewW+48,viewH+48);
                Size(img,look,view);
            }
        }
        if(!Open)return;
        RicoUI.Frame(panel,0,-(viewH-Height)/2,Width,Height);
        float shift=canFull?0:66;
        if(shift!=lowerShift){
            lowerShift=shift;
            RicoUI.Show(fullRow,canFull);
            RicoUI.Frame(lower,0,-shift,Width,Height);
            // The ring (plate 0), the dialog (plate 1) and its touch blocker shorten with it.
            RicoUI.Place(blocker,Width/2f,72+(plateSizes[1].y-shift)/2,plateSizes[1].x,plateSizes[1].y-shift);
            for(int i=0;i<2;i++){
                var s=plateSizes[i]-new Vector2(0,shift);var r=plates[i].rectTransform;
                RicoUI.Place(r,Width/2f,72-(i==0?2:0)+s.y/2,s.x+48,s.y+48);
                Size(plates[i],plateLooks[i],s);
            }
        }
        if(fullLabel.text!=FullLabel)fullLabel.text=FullLabel;
    }
}
