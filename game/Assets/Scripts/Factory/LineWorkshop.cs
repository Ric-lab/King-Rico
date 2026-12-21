using UnityEngine;
using UnityEngine.UI;
using TMPro;
using static KingRico.Factory.FactoryPalette;

namespace KingRico.Factory {
    public partial class LineGame {
        RectTransform shopPanel,clockFill;
        TextMeshProUGUI balance,blastText,buyText,title,priceText;
        readonly TextMeshProUGUI[] offers=new TextMeshProUGUI[5];
        readonly Image[,] steps=new Image[5,5];
        readonly Image[] cards=new Image[5];
        static readonly string[] labels={"Ritmo da fase","Motor","Dinamite","Recarga","Valor da ficha"};
        LineSim.Workshop W=>sim.shop;
        int lastSeconds=-1,lastStage;
        static readonly Vector2 Middle=new Vector2(.5f,.5f);
        RectTransform Button(RectTransform parent,string name,Vector2 anchor,Vector2 pos,Vector2 size,string tint,System.Action action){
            hud.Panel(name+" Base",parent,anchor,pos+Vector2.down*12,size,Hex("29164d")).GetComponent<Image>().raycastTarget=false;
            var b=hud.Panel(name,parent,anchor,pos,size,Hex(tint));
            b.gameObject.AddComponent<HoldButton>().onPress=action;
            return b;
        }
        void WorkshopUI(RectTransform safe){
            sim.Stage();lastStage=W.stage;
            var top=new Vector2(1,1);
            var purse=Button(safe,"Fichas",top,new Vector2(-201,-90),new Vector2(360,106),"133856",ToggleShop);
            balance=hud.Text(purse,36,Hex("81ffff"),default,true);
            var buy=Button(safe,"Oficina",new Vector2(0,0),new Vector2(155,180),new Vector2(260,164),"6031ae",ToggleShop);
            buyText=hud.Text(buy,36,Color.white);
            var blast=Button(safe,"Dinamite",new Vector2(1,0),new Vector2(-155,180),new Vector2(260,164),"ce4028",Blast);
            blastText=hud.Text(blast,36,Color.white);
            var clock=Button(safe,"Gerador",new Vector2(.5f,0),new Vector2(0,342),new Vector2(456,92),"114c88",ToggleShop);
            clockFill=hud.Panel("Tempo",clock,new Vector2(0,.5f),new Vector2(6,0),new Vector2(10,78),Hex("207fd1"));
            clockFill.pivot=new Vector2(0,.5f);
            priceText=hud.Text(clock,36,Color.white);
            shopPanel=hud.Panel("Loja",hud.root,Middle,Vector2.zero,new Vector2(4000,4000),new Color(.03f,.02f,.14f,.72f));
            shopPanel.gameObject.AddComponent<HoldButton>().onPress=ToggleShop;
            var panel=hud.Panel("Oficina",shopPanel,Middle,Vector2.zero,new Vector2(980,1370),Hex("452077"));
            panel.gameObject.AddComponent<HoldButton>();
            title=hud.Text(panel,50,Color.white,new Vector2(-55,584));
            var x=Button(panel,"Fechar",Middle,new Vector2(397,590),new Vector2(112,112),"e0394b",ToggleShop);
            hud.Text(x,55,Color.white).text="X";
            for(int i=0;i<5;i++){
                int id=i;
                float y=i==0?394:142-(i-1)*178;
                var row=hud.Panel(labels[i],panel,Middle,new Vector2(0,y),new Vector2(902,155),Hex(i==0?"20518c":"34175f"));
                var txt=hud.Text(row,38,Color.white,new Vector2(47,15),true);
                for(int j=0;j<5;j++){
                    var pip=hud.Panel("Nível",row,Middle,new Vector2(-365+j*85,-50),new Vector2(75,15),Hex("78569f"));
                    steps[i,j]=pip.GetComponent<Image>();
                }
                txt.alignment=TextAlignmentOptions.MidlineLeft;
                offers[i]=txt;
                var b=Button(row,"Comprar",Middle,new Vector2(298,4),new Vector2(253,106),"18865a",()=>Buy(id));
                cards[i]=b.GetComponent<Image>();
                hud.Text(b,36,Color.white);
            }
            hud.Text(panel,37,Hex("ffdd79"),new Vector2(0,280),true).text="PERMANENTES";
            hud.Text(panel,32,Hex("c2f9ff"),new Vector2(0,-553),true).text="A cada 5 toques, o vagão coleta fichas.\nSó o ritmo da fase reinicia na troca de fase.";
            shopPanel.gameObject.SetActive(false);
            MakeCart();
        }
        void ToggleShop(){
            shopPanel.gameObject.SetActive(!shopPanel.gameObject.activeSelf);
            RefreshShop();
        }
        void Buy(int n){
            if(!W.Buy(n)){snd.Play(snd.deny,.4f);return;}
            snd.Play(snd.buy,.8f);Vibrate("12");Save();RefreshShop();
        }
        void RefreshShop(){
            balance.text=$"Fichas {W.tokens}   {W.clicks}/5";
            buyText.text=$"OFICINA\nFase {W.stage}";
            priceText.text=$"AUTO  {W.Interval:0.00} s  +";
            lastSeconds=Mathf.CeilToInt(W.cooldown);
            blastText.text=lastSeconds>0?$"RECARGA\n{lastSeconds} s":$"DINAMITE\n+{W.Batch}";
            if(!shopPanel.gameObject.activeSelf)return;
            title.text=W.tokens==1?"OFICINA    1 ficha":$"OFICINA    {W.tokens} fichas";
            for(int i=0;i<5;i++){
                int level=W.Level(i);
                for(int j=0;j<5;j++)steps[i,j].color=Hex(j<level?"ffd450":"73599c");
                string detail=i==0?$"{W.Interval:0.00} s  (-0,12 s)":i==1?"-0,07 s por nível":i==2?$"+{W.Batch} minérios":i==3?$"{W.Fuse} s  (-3 s)":$"{1+W.bonus} por coleta";
                offers[i].text=$"{labels[i]}   {level}/5\n<size=32><color=#96EBFF>{detail}</color></size>";
                cards[i].color=Hex(level<5&&W.tokens>=W.Cost(i)?"159663":"575278");
                cards[i].GetComponentInChildren<TextMeshProUGUI>().text=level==5?"MAX":W.Cost(i)==1?"1 ficha":$"{W.Cost(i)} fichas";
            }
        }
        void Blast(){
            if(!sim.Blast()){snd.Play(snd.deny,.4f);return;}
            for(int i=0;i<18;i++)Spark(muzzle,i%2==0?sparkMat:lavaSpark,Random.insideUnitSphere*3,.4f);
            impulse=2;snd.Play(snd.thump,1,.65f);Vibrate("25,30,45");Hud();Save();
        }

        // The stock bins ride together. The cart docks under the paint booth for every delivery.
        Transform cart,token;
        Vector3 along,origin;
        float cartDistance,tokenAge=-1;
        Transform Rod(string name,Vector3 a,Vector3 b,float radius,string material,Transform parent=null){
            var rod=Cylinder(name,Mat(material));
            rod.position=(a+b)*.5f;
            rod.rotation=Quaternion.FromToRotation(Vector3.up,b-a);
            rod.localScale=new Vector3(radius,(b-a).magnitude*.5f,radius);
            if(parent!=null)rod.SetParent(parent,true);
            return rod;
        }
        void MakeCart(){
            cart=Find("L_M7_stock");
            along=(bin[3]-bin[0]).normalized;
            var front=Vector3.Cross(along,Vector3.up);
            if(Vector3.Dot(front,cam.transform.forward)>0)front=-front;
            origin=(bin[0]+bin[3])*.5f;
            origin.y=.055f;
            foreach(int sign in new[]{-1,1}){
                Vector3 railAt=origin+front*.43f*sign;
                Rod("Trilho",railAt-along*1.65f,railAt+along*2.35f,.055f,"KR_Metal");
                foreach(int end in new[]{-1,1}){
                    var c=origin+along*.91f*end+Vector3.up*.215f+front*sign*.54f;
                    Rod("Roda",c-front*.11f,c+front*.11f,.22f,"KR_Dark",cart);
                    Rod("Aro",c-front*.12f,c+front*.12f,.16f,"KR_Gold",cart);
                    Rod("Eixo",c-front*.14f,c+front*.14f,.085f,"KR_Violet",cart);
                }
            }
            for(int i=-3;i<=5;i++){
                var c=origin+along*i*.44f-Vector3.up*.025f;
                Rod("Dormente",c-front*.55f,c+front*.55f,.045f,"KR_Dark");
            }
            // A short overhead guide leaves the front of the furnaces unobstructed.
            var gantry=Find("L_M3_claw");
            foreach(Transform part in gantry)if(part.name.StartsWith("KR_"))part.gameObject.SetActive(false);
            var a=carRest-rail.normalized*.73f+Vector3.up*.19f;
            var b=carRest+rail+rail.normalized*1.07f+Vector3.up*.19f;
            Rod("Guia",a,b,.075f,"KR_Dark");
            Rod("Faixa",a+Vector3.up*.05f,b+Vector3.up*.05f,.049f,"KR_Gold");
            foreach(var end in new[]{a,b}){
                // Posts sit behind the machines. A short return joins each post to the travel rail.
                var back=Vector3.ProjectOnPlane(cam.transform.forward,Vector3.up).normalized;
                var post=end+back*.72f;
                Rod("Retorno",end,post,.064f,"KR_Gold");
                var foot=post;foot.y=0;
                Rod("Suporte",foot,post,.064f,"KR_Violet");
                Rod("Sapata",foot,foot+Vector3.up*.26f,.14f,"KR_Gold");
                Rod("Batente",end-Vector3.up*.12f,end+Vector3.up*.12f,.12f,"KR_Gold");
            }
            token=Rod("Ficha",Vector3.zero,Vector3.up*.11f,.27f,"KR_BlueLight");
            Rod("Núcleo",Vector3.down*.008f,Vector3.up*.12f,.205f,"KR_Violet",token);
            Rod("Estampa",Vector3.down*.015f,Vector3.up*.13f,.10f,"KR_BlueLight",token);
            token.gameObject.SetActive(false);
        }
        void WorkshopStep(float dt){
            sim.Auto(dt);
            clockFill.sizeDelta=new Vector2(18+426*Mathf.Clamp01(1-W.spawnLeft/W.Interval),78);
            if(lastSeconds!=Mathf.CeilToInt(W.cooldown))RefreshShop();
            if(W.pending>0&&tokenAge<0){tokenAge=0;token.gameObject.SetActive(true);}
            if(tokenAge>=0)tokenAge+=dt;
            float target=sim.painting||tokenAge>=0?.73f:0;
            float travel=Mathf.MoveTowards(cartDistance,target,dt*2.5f);
            var shift=along*(travel-cartDistance);
            cartDistance=travel;cart.position+=shift;
            for(int i=0;i<4;i++){
                bin[i]+=shift;
                foreach(var piece in binItems[i])piece.position+=shift;
            }
            if(tokenAge<0)return;
            float u=Seg(tokenAge,0,.85f);
            token.position=Arc(plate,(bin[1]+bin[2])*.5f+Vector3.up*.23f,u,1.45f);
            token.rotation=Quaternion.AngleAxis(540*u,Vector3.up)*Quaternion.FromToRotation(Vector3.up,cam.transform.forward);
            if(u>=1){
                for(int i=0;i<9;i++)Spark(token.position,sprayMat[2],Random.insideUnitSphere*1.7f+Vector3.up,.32f);
                W.Collect();token.gameObject.SetActive(false);tokenAge=-1;
                snd.Play(snd.cash,.65f);RefreshShop();Save();
            }
        }
    }
}
