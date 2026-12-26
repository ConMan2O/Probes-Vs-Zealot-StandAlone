using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

// The command card: five columns by three rows on QWERT, ASDFG and ZXCVB. Abilities and products sit on top,
// orders in the middle, construction and housekeeping at the bottom. One slot table drives the buttons,
// the hotkeys and the tooltips, so a shown key always works and never means two things.
public partial class Hunt {
    enum Page { Main,Abilities,Build,Advanced,Shop }
    Page page;
    bool dirty=true;
    static readonly string[] pageNames={"Commands","Choose powers","Build","Advanced build","Shop"};
    const int Columns=5,Slotted=15;
    sealed class Cmd { public int op;public string icon,key="",need="",badge="",corner="";public bool on;public string act; }
    readonly Cmd[] cmds=new Cmd[Slotted];
    readonly Tile[] cards=new Tile[Slotted];
    VisualElement cardBox,cardTag;
    Txt cardTitle,hintText;
    int armedOp;float armedUntil;
    void BuildCard(){
        cardBox=new VisualElement().Skin("inset_"+Faction,32).Pin(barBox,float.NaN,BarRim,BarRim,BarRim,CardWide);
        cardBox.name=Side;
        // Only a page behind the first one needs a name.
        cardTag=new VisualElement().Ghost().Skin("tag",18).Pin(matchLayer,float.NaN,float.NaN,BarRim,BarHigh,200,30);
        cardTitle=Kit.Text(cardTag,"",12,0,180,15,amber,TextAnchor.MiddleLeft,true,30);
        for(int i=0;i<Slotted;i++){
            cmds[i]=new Cmd();
            var t=cards[i]=new Tile(70).At(cardBox,10.5f+i%Columns*75,10+i/Columns*75,70,70);
            t.index=i;t.click=c=>Press(cmds[c.index]);t.alternate=c=>Alternate(cmds[c.index]);t.tip=(c,tip)=>Describe(cmds[c.index],tip);
        }
        hintText=new Txt(20,amber,TextAnchor.MiddleCenter,true).Pin(matchLayer,0,float.NaN,0,BarHigh+22,float.NaN,30);
        BuildShop();BuildPowers();
    }
    void Slot(int i,int op,string icon,string need="",bool on=false,string badge="",string corner="",string act=null){
        var c=cmds[i];
        c.op=op;c.icon=icon;c.need=need;c.on=on;c.badge=badge;c.corner=corner;
        c.act=act??(op==GoBack?null:Keys.Card[i]);c.key=c.act==null?"Esc":Keys.Name(c.act);
    }
    static string PageIcon(int op)=>"Icons/"+(op==GoBack?"back":op==OpenOp+(int)Page.Advanced?"advanced":op==OpenOp+(int)Page.Abilities?"learn":op==OpenOp+(int)Page.Shop?"shop":"build");
    static readonly string[] powerIcons={"prison","chrono","cloak","speed","teleport","blink","forcefield","psishield","blink2"};
    static string PowerIcon(int power)=>"Icons/"+powerIcons[power];
    static string TrainIcon(int op)=>"Icons/"+(op<=90?"miner"+(op-81):op<=94?"merc"+(op-91):op switch{157=>"merc4",153=>"constructor",154=>"car",155=>"vehicle",156=>"train",158 or 159=>"speedup",160=>"blink",_=>"detect"});

    void FillCard(){
        foreach(var c in cmds)c.op=0;
        var u=selected;
        if(u==null)page=Page.Main;
        if(u==null&&rockPicked>=0){if(!red)FieldCard();return;}
        switch(page){
            case Page.Build:case Page.Advanced:GridCard();return;
            case Page.Abilities:
                for(int i=0;i<4;i++)PowerCard(i,Duel.PrimaryChoices[i]);
                for(int i=0;i<5;i++)PowerCard(Columns+i,Duel.SecondaryChoices[i]);
                Slot(10,LearnAgain,"Icons/learn",d.primary>=0&&d.secondary>=0?"Both powers are chosen":"");
                Slot(14,GoBack,PageIcon(GoBack));return;
            case Page.Shop:
                string[] keys={"blade","armour","boots","gloves"};int[] quick={0,1,2,3};string[] names={"blade","armor","boots","gloves"};
                for(int i=0;i<4;i++){
                    var next=d.rules.Next(quick[i]);
                    Slot(i,10+i,next==null?"Icons/"+names[i]+"1":ItemIcon(next),next==null?"Best tier owned":ShopNeed(next.id),false,"","",keys[i]);
                }
                Slot(5,201,"Icons/vespene",!d.AtShop?"Return to the shop":d.rules.credits<Rules.GasPrice?"Need minerals":"",false,"1","","gas1");
                Slot(6,202,"Icons/vespene",!d.AtShop?"Return to the shop":d.rules.credits<10d*Rules.GasPrice?"Need minerals":"",false,"10","","gas10");
                bool any=false;foreach(int id in d.rules.bag)any|=id>=0;
                Slot(7,200,"Icons/sell",!d.AtShop?"Return to the shop":any?"":"Bag is empty",false,"","","sell");
                Slot(14,GoBack,PageIcon(GoBack));return;
        }
        if(!Own(u))return;
        if(u==d.hunter)HunterCard();
        else if(u==d.runner)RunnerCard();
        else if(u.kind==Duel.Miner){
            Slot(5,1,"Icons/move","",mode==1);
            Slot(7,180,u.held?"Icons/miner":"Icons/hold","",u.held);
            Slot(14,186,"Icons/dismantle","",armedOp==186&&Time.unscaledTime<armedUntil);
            Slot(9,181,"Icons/board",d.NearestVehicle(u.p)==null?"Bring a vehicle within 3":"");
        }
        else if(u.kind<0)ForceCard(u);
        else BuildingCard(u);
    }
    void PowerCard(int slot,int power){
        bool primary=Duel.IsPrimary(power);int have=primary?d.primary:d.secondary;
        Slot(slot,Duel.Learn+power,PowerIcon(power),have>=0&&have!=power?"You already chose "+Duel.Powers[have]:"",have==power);
    }
    /// <summary>Middle row, the same for everything that moves: A main order, S stop, D hold, F patrol, G board or move.</summary>
    void OrderRow(Duel.Unit u,bool fights,string need=""){
        if(fights){
            Slot(5,15,"Icons/attack",need,mode==15||u.action==15||u.action==20);
            Slot(9,1,"Icons/move",need,mode==1);
        }else Slot(5,1,"Icons/move",need,mode==1);
        Slot(6,17,"Icons/stop",need);
        Slot(7,18,"Icons/hold",need,u.action==18);
        Slot(8,16,"Icons/patrol",need,mode==16||u.action==16);
    }
    void BuildRow(string need){
        Slot(10,OpenOp+(int)Page.Build,"Icons/build",need);
        Slot(11,OpenOp+(int)Page.Advanced,"Icons/advanced",need);
    }
    void RunnerCard(){
        if(d.ride!=null){ForceCard(d.ride);return;}
        for(int i=0;i<2;i++){
            int pick=i==0?d.primary:d.secondary;
            if(pick<0)Slot(i,OpenOp+(int)Page.Abilities,i==0?"Icons/learn_control":"Icons/learn_mobility");
            else Slot(i,70+i,PowerIcon(pick),PowerNeed(i),mode==70+i||i==1&&d.cloak>0||i==0&&pick<2&&(pick==0?d.autoPrison:d.autoBoost),pick==5||pick==8?Kit.Int(d.charges):"");
        }
        Slot(2,6,"Icons/repair","",mode==6||me.action==6);
        Slot(3,152,"Icons/autorepair","",d.autoRepair);
        if(d.primary is 0 or 1)Slot(4,72,"Icons/auto","",d.primary==0?d.autoPrison:d.autoBoost);
        OrderRow(me,false);
        var near=d.NearestVehicle(me.p)??Vehicle;
        if(near!=null)Slot(9,175,"Icons/board",d.SeatsUsed(near)>=Duel.Capacity(near.level)?"Transport full":"");
        BuildRow("");
        Slot(13,d.salvage>0?75:74,d.salvage>0?"Icons/cancel":"Icons/salvage",d.buildings.Count==0?"Nothing to salvage":"",d.salvage>0,d.salvage>0?Mathf.CeilToInt(d.salvage).ToString():"");
    }
    string PowerNeed(int row){
        int pick=row==0?d.primary:d.secondary;float cd=row==0?d.primaryCD:d.secondaryCD;
        if(d.ride!=null)return "Leave the transport first";
        if(d.channel>0)return "Teleporting";
        if(pick==5||pick==8)return d.charges>0?"":"No charges";
        if(pick==3)return "";
        if(cd>0)return "Recharging";
        if(pick==0){
            if(!d.active||!d.Visible(d.hunter,false))return "Needs a visible "+HunterName;
            if(!Duel.Sight(me.p,d.hunter.p,8))return HunterName+" is out of range";
            if(d.immune>0)return HunterName+" is immune";
        }
        return "";
    }
    string HunterNeed(float cd)=>!d.active?"Available when released":cd>0?"Recharging":d.prison>0?"Imprisoned":"";
    void HunterCard(){
        string held=d.active?"":"Released at "+Kit.Clock(Rules.HeadStart);
        Slot(0,70,"Icons/scan",HunterNeed(d.scanCD),mode==70);
        Slot(1,71,"Icons/recall",HunterNeed(d.returnCD));
        Slot(2,72,"Icons/stealth",HunterNeed(d.stealthCD),d.stealth>0&&!d.steady);
        Slot(3,Duel.Shadow,"Icons/shadow",d.shadows<=0?"No charges":HunterNeed(d.shadowCD),d.stealth>0&&d.steady,Kit.Int(d.shadows));
        Slot(4,Duel.BootScan,"Icons/scan2",d.rules.Scan2Radius<=0?"Requires Magic Boots or the Ring of Sight 7":HunterNeed(d.scan2CD),mode==Duel.BootScan);
        OrderRow(me,true,held);
        Slot(14,OpenOp+(int)Page.Shop,"Icons/shop");
    }
    void ForceCard(Duel.Unit u){
        OrderRow(u,u.kind==Duel.Merc);
        if(u.kind==Duel.Merc){
            Slot(0,173,"Icons/blink",!d.tech[2]?"Requires Mercenary Blink":u.skill>0?"Recharging":"",mode==173);
            Slot(1,174,u.held?"Icons/freefire":"Icons/holdfire","",u.held);
            if(d.secondary==4)Slot(2,177,"Icons/teleport",u.skill>0?"Recharging":"",mode==177);
        }else if(u.kind==Duel.Transport){
            Slot(0,173,"Icons/blink2",u.skill>0?"Recharging":"",mode==173);
            int seats=d.SeatsUsed(u);bool full=seats>=Duel.Capacity(u.level);
            Slot(1,178,"Icons/miner",full?"Transport full":"",false,seats+"/"+Duel.Capacity(u.level));
            Slot(2,179,"Icons/leave",seats==(d.ride==u?1:0)?"No miners aboard":"");
            Slot(13,185,"Icons/rally","",mode==185);
            if(d.ride==u)Slot(9,176,"Icons/leave");
            else Slot(9,175,"Icons/board",d.ride!=null?"Already on board":full?"Transport full":"");
        }else{
            // Automated Miner: every mine is one key away.
            for(int i=0;i<5;i++)PlanSlot(i,Duel.MinePlans[i]);
        }
    }
    void BuildingCard(Duel.Unit u){
        if(u.build>0){Slot(13,165,"Icons/cancel");return;}
        int kind=u.kind;
        if(Rules.Limit(kind)>1)Slot(0,5,"Icons/upgrade",d.UpgradeNeed(u),u.upgrade>0,u.level<Rules.Limit(kind)?Kit.Int(u.level+1):"");
        switch(kind){
            case 0:
                Slot(1,148,"Icons/cloak","",d.ninjaOn);
                Slot(2,151,"Icons/sacrifice",d.SacrificeNeed());break;
            case 2:
                Slot(1,162,u.held?"Icons/freefire":"Icons/holdfire","",u.held);
                Slot(2,164,"Icons/holdfire","",false,"All");break;
            case 3:
                for(int i=0;i<3;i++){
                    bool busy=i>0&&d.marketCD>0;
                    string lot=Duel.Lots[i]>=1000?Duel.Lots[i]/1000+"k":Duel.Lots[i].ToString();
                    Slot(1+i,76+i,"Icons/buyore",busy?"Market is busy":d.rules.minerals<d.BuyPrice(i)?"Need gas":"",false,lot,"Buy");
                    Slot(6+i,79+i,"Icons/vespene",busy?"Market is busy":d.ore<Duel.Lots[i]?"Need minerals":"",false,lot,"Sell");
                }break;
            case 4:
                // The source card: miners by tier, the Automated Miner on T, vehicles below.
                for(int i=0;i<9;i++)Slot(i<4?i:i+1,82+i,TrainIcon(82+i),d.TrainNeed(82+i),false,"",Kit.Int(i+1));
                Slot(4,153,TrainIcon(153),d.TrainNeed(153));
                for(int i=0;i<3;i++)Slot(10+i,154+i,TrainIcon(154+i),d.TrainNeed(154+i));break;
            case 5:Slot(0,91,"Icons/doom",d.doom>0?"Doom is coming":d.ore<Duel.DoomPrice?"Need "+Duel.DoomPrice.ToString("N0")+" minerals":"",d.doom>0);break;
            case 7:
                for(int i=0;i<4;i++){
                    int op=i<3?92+i:157;Slot(i,op,TrainIcon(op),d.TrainNeed(op));
                    Slot(Columns+i,158+i,TrainIcon(158+i),d.TrainNeed(158+i),d.tech[i]);
                }
                Slot(10,185,"Icons/rally","",mode==185);break;
        }
        // V undoes or mends, B takes the structure down.
        if(u.upgrade>0)Slot(13,19,"Icons/cancel");
        else if(u.queue.Count>0)Slot(13,163,"Icons/cancel","",false,Kit.Int(u.queue.Count));
        else if(kind==4&&!Hurt(u))Slot(13,185,"Icons/rally","",mode==185);
        else Slot(13,6,"Icons/repair",Hurt(u)?"":"Not damaged",d.mending==u);
        bool Armed(int op)=>armedOp==op&&Time.unscaledTime<armedUntil;
        bool returns=kind<=4&&!u.sacred;
        if(returns)Slot(14,150,"Icons/salvage","",Armed(150));
        else Slot(14,7,"Icons/dismantle","",Armed(7));
        // A salvaged generator leaves minerals for the hunter, one you destroy yourself does not.
        if(kind==0&&u.level>1)Slot(12,7,"Icons/dismantle","",Armed(7));
    }
    void Cooldown(Cmd c,out float left,out float total){
        left=0;total=1;var u=selected;
        switch(c.op){
            case 70:if(red){left=d.scanCD;total=d.rules.ScanDelay;}else{left=d.primaryCD;total=Duel.Recharge[d.primary];}break;
            case 71:if(red){left=d.returnCD;total=180;}else{if((d.secondary==5||d.secondary==8)&&d.charges>0)break;left=d.secondaryCD;total=Mathf.Max(1,Duel.Recharge[d.secondary]);}break;
            case 72:if(red){left=d.stealthCD;total=55;}break;
            case Duel.Shadow:if(d.shadows>0){left=d.shadowCD;total=30;}else{left=d.shadowWait;total=Duel.ShadowRefill;}break;
            case Duel.BootScan:left=d.scan2CD;total=d.rules.Scan2Delay;break;
            case 173:case 177:if(!red&&u==me&&d.ride!=null)u=d.ride;if(u!=null){left=u.skill;total=u.kind==Duel.Merc&&u.skill<=Duel.MercBlinkDelay?Duel.MercBlinkDelay:Duel.TransportBlinkDelay;}break;
            case 5:if(u!=null&&u.upgrade>0){left=u.upgrade;total=u.upgradeTime;}break;
            case 91:left=d.doom;total=2;break;
        }
    }
    void TickCard(){
        if(owner!=selected){owner=selected;armedOp=0;if(page!=Page.Main){page=Page.Main;mode=0;}dirty=true;}
        if(d.winner!=0)page=Page.Main;
        cardTag.Show(page!=Page.Main&&shopBox?.Shown()!=true&&powerBox?.Shown()!=true);
        if(slow||dirty){
            dirty=false;FillCard();
            // A new page flows in from the side it was opened: quick, and usable from the first frame.
            string face=page+"|"+(selected==null?rockPicked>=0?"rock":"":selected.kind+"/"+(selected.kind==Duel.Transport?0:selected.level));
            if(face!=cardFace){
                bool deeper=page!=Page.Main;cardFace=face;
                for(int i=0;i<Slotted;i++)cards[i].Arrive((i%Columns+i/Columns)*.012f,deeper?14:0,deeper?0:9);
            }
            cardTitle.Set(pageNames[(int)page]);
            for(int i=0;i<Slotted;i++){
                var c=cmds[i];
                if(c.op==0){cards[i].Empty();continue;}
                cards[i].Put(c.icon,c.key=="Esc"?"Esc":c.key,c.need!="",c.on,c.badge,c.corner);
            }
        }
        float beat=.4f+.4f*Mathf.Sin(Time.unscaledTime*5);
        for(int i=0;i<Slotted;i++){
            var c=cmds[i];if(c.op==0)continue;
            Cooldown(c,out float left,out float total);
            cards[i].Wait(left,total);
            cards[i].Pulse(c.op==OpenOp+(int)Page.Abilities||c.op==armedOp&&Time.unscaledTime<armedUntil||red&&!d.active&&c.op==OpenOp+(int)Page.Shop||!red&&c.op==OpenOp+(int)Page.Build&&d.buildings.Count==0?beat:0);
        }
        string hint=Time.unscaledTime<messageUntil?message:ModeHint();
        hintText.Set(hint,Time.unscaledTime<messageUntil&&messageBad?fire:amber);
    }
    Duel.Unit owner;string cardFace;
    string ModeHint()=>mode switch{
        0=>"",1=>"Choose where to move",15=>"Choose where to attack-move",16=>"Choose a patrol point",6=>"Choose a damaged structure",185=>"Choose the rally point",
        70=>red?"Choose where to scan":d.primary==6?"Choose ground within 6":"Choose a structure or unit",
        71=>d.secondary==4?"Choose a structure to teleport to":"Choose a landing site",
        173=>"Choose where to blink",177=>"Choose a structure to recall to",Duel.BootScan=>"Choose where to scan",
        _=>Duel.Planned(mode)?"Place "+Duel.Plans[mode-Duel.PlanBase].title+"     Shift places several":""
    };
    string message="";float messageUntil;bool messageBad;
    void Tell(string text){message=text;messageUntil=Time.unscaledTime+2.2f;messageBad=false;}
    void Refuse(string text){message=text;messageUntil=Time.unscaledTime+2.2f;messageBad=true;Sound.Error();Lacking(text);}
    /// <summary>What is missing answers for itself: its number in the top bar flares up red.</summary>
    void Lacking(string text){
        text=text.ToLowerInvariant();
        int at=text.Contains("mineral")?red?0:1:text.Contains("gas")?red?1:0:!red&&text.Contains("supply")?3:-1;
        if(at<0||resources[at]==null)return;
        var t=resources[at];
        Motion.Play(t,6,.7f,p=>{
            t.style.color=Color.Lerp(fire,at==3&&d.Used>=d.Supply?fire:Color.white,p*p);
            t.style.translate=new Translate(Mathf.Sin(p*22)*4*(1-p)*(1-p),0);
        },0,null,false);
    }

    static readonly (Key,int[])[] Familiar={(Key.M,new[]{1}),(Key.H,new[]{18,180}),(Key.P,new[]{16}),(Key.B,new[]{OpenOp+(int)Page.Build})};
    void CardKeys(Keyboard k){
        if(page==Page.Shop&&ShopKeys(k))return;
        foreach(var c in cmds)if(c.op!=0&&c.act!=null&&Keys.Down(c.act)){Press(c);return;}
        // Familiar extras on letters that are bound to nothing else.
        foreach(var (key,ops) in Familiar)if(k[key].wasPressedThisFrame&&Keys.Free(key))
            foreach(var c in cmds)if(c.op!=0&&System.Array.IndexOf(ops,c.op)>=0){Press(c);return;}
        // The vehicle key also upgrades a selected structure. On foot and out of reach it walks to the vehicle and boards.
        if(red||!Keys.Down("board"))return;
        foreach(var c in cmds)if(c.op is 5 or 175 or 176 or 181){Press(c);return;}
        if(selection.Contains(me))BoardKey();
    }
    void OpenPage(Page next){
        if(next==Page.Shop&&selected!=me)SelectHero(false);
        if(next==Page.Abilities&&selected!=me)SelectHero(false);
        owner=selected;
        mode=0;dragging=false;page=next;dirty=true;Sound.Open();
    }
    void Back(){
        page=Page.Main;mode=0;dirty=true;Sound.Close();
    }
    /// <summary>Used by the console tiles, which are not part of the card.</summary>
    void Command(int op){foreach(var c in cmds)if(c.op==op){Press(c);return;}Press(new Cmd{op=op});}
    void Alternate(Cmd c){
        // Right click toggles autocast, as on every classic command card.
        if(!red&&c.op==70&&d.primary is 0 or 1){Issue(72);Sound.Toggle();dirty=true;}
        else if(c.op==6&&selected==me){Issue(152);Sound.Toggle();dirty=true;}
    }
    void Press(Cmd c){
        int op=c.op;
        if(op==0)return;
        dirty=true;
        if(c.need!=""){Refuse(c.need);return;}
        if(op<0){FieldOrder(op);return;}
        if(op>=Blue){Blueprint(op-Blue);return;}
        if(op==GoBack){Back();return;}
        if(op==LearnAgain){
            if(d.primary<0)Issue(Duel.Learn+LastPick(0));
            if(d.secondary<0)Issue(Duel.Learn+LastPick(1));
            Sound.Learn();Back();return;
        }
        if(op>=OpenOp){OpenPage((Page)(op-OpenOp));return;}
        if(op>=Duel.Learn&&op<Duel.Learn+Duel.Powers.Length){
            Issue(op);Sound.Learn();
            PlayerPrefs.SetInt("Nightfall.Power"+(Duel.IsPrimary(op-Duel.Learn)?0:1),op-Duel.Learn);
            bool other=Duel.IsPrimary(op-Duel.Learn)?d.secondary>=0:d.primary>=0;
            if(other)Back();return;
        }
        if(op is 7 or 150 or 151 or 91 or 186&&!(armedOp==op&&Time.unscaledTime<armedUntil)){
            armedOp=op;armedUntil=Time.unscaledTime+2.5f;Sound.Mode();
            Tell(op==186?"Press again to dismiss, nothing is refunded":op==7?"Press again to destroy without a refund":op==150?"Press again to salvage for a full refund":op==151?"Press again to sacrifice the generator":"Press again to call Doom");return;
        }
        armedOp=0;
        if(QuickCast(op))return;
        bool building=selected!=null&&selected.kind>=0;
        switch(op){
            case 1:case 15:case 16:case 185:case 173:case 177:case Duel.BootScan:mode=op;Sound.Mode();return;
            case 6 when !building:mode=6;Sound.Mode();return;
            case 6:Issue(6,Route.Cell(selected.p));Sound.Ack(false);return;
            case 17:case 18:mode=0;Drive(op);return;
            case 70:case 71:
                if(!red){
                    int pick=op==70?d.primary:d.secondary;
                    if(pick==3){Tell("High Speed is always active");return;}
                    if(pick==0||pick==2){Issue(op,Route.Cell(me.p));Sound.Ack(false,true);return;}
                }else if(op==71){Issue(71);Sound.Ack(true);return;}
                mode=op;Sound.Mode();return;
            case 174:SendSquad();Issue(174);Sound.Toggle();return;
            case 178:case 179:{var vehicle=!red&&selected==me?d.ride:selected;if(vehicle!=null)Issue(op,vehicle.id);Sound.Click();return;}
            case 186:
                foreach(var w in new System.Collections.Generic.List<Duel.Unit>(selection))if(w.kind==Duel.Miner)Issue(186,w.id);
                Sound.Click();return;
            case 180:case 181:
                foreach(var w in selection)if(w.kind==Duel.Miner)Issue(op,w.id);
                Sound.Click();return;
            case 175:Board(selected.kind==Duel.Transport?selected:d.NearestVehicle(me.p)??Vehicle);return;
            case 148:case 152:case 164:case 72:Issue(op);Sound.Toggle();return;
            case 74:case 75:Issue(op);Sound.Click();return;
        }
        Sound.Click();
        if(!building){Issue(op);return;}
        if(op>=82&&op<=94||op>=153&&op<=161){
            // The producer with the shortest queue takes the order.
            Duel.Unit best=null;
            foreach(var u in selection)if(u.kind==selected.kind&&u.build<=0&&(best==null||u.queue.Count<best.queue.Count))best=u;
            if(best!=null)Issue(op,Route.Cell(best.p));
            return;
        }
        if(op is 5 or 7 or 19 or 150 or 162 or 163 or 165){
            foreach(var u in selection)if(u.kind>=0&&(op!=5||u.kind==selected.kind))Issue(op,Route.Cell(u.p));
            return;
        }
        Issue(op,Route.Cell(selected.p));
    }

    const int LearnAgain=2150;
    /// <summary>Power taken in the last match, Void Prison and Cloak at first.</summary>
    static int LastPick(int row){
        int pick=PlayerPrefs.GetInt("Nightfall.Power"+row,row*2);
        return System.Array.IndexOf(row==0?Duel.PrimaryChoices:Duel.SecondaryChoices,pick)>=0?pick:row*2;
    }

    // ---- tooltips
    static readonly string[] powerText={
        "Imprisons the {h} for 4 seconds when it is within 8 and in sight.",
        "A structure, a miner or you work and move 70% faster for 11 seconds.",
        "Invisible and 2.5 times as fast for 10 seconds. Nearby detection still finds you.",
        "Permanently 60% faster.",
        "After a 2 second channel you appear beside a structure or unit up to 80 away.",
        "Jumps up to 6 to ground you can see. Four charges.",
        "Raises a 3 by 3 barrier for 6 seconds. Nothing walks through it.",
        "A structure or unit within 12 cannot be damaged for 8.5 seconds.",
        "Jumps up to 8, even without sight of the landing spot. Two charges."
    };
    void PowerTip(int power,Tip t,string key){
        t.title=Duel.Powers[power];t.key=key;t.body=powerText[power].Replace("{h}",HunterName);
        if(Duel.Recharge[power]>0)t.Row(power==5||power==8?"Charge returns in":"Recharge",Duel.Recharge[power]+"s");
        if(Duel.CastRange[power]>0)t.Row("Range",Duel.CastRange[power].ToString("0"));
        if(Duel.Span[power]>0&&power!=4)t.Row("Duration",Duel.Span[power]+"s");
    }
    void UpgradeTip(Duel.Unit b,Tip t){
        int next=b.level+1;
        if(next>Rules.Limit(b.kind)){t.title="Highest tier";return;}
        t.title="Upgrade to tier "+next;t.gas=Rules.Cost(b.kind,next);t.ore=Rules.OreCost(b.kind,next);
        t.seconds=Rules.UpgradeTime(b.kind,next)/d.Pace(b);
        if(b.kind<3)t.Row("Life",Kit.Compact(Rules.HP(b.kind,b.level)),Kit.Compact(Rules.HP(b.kind,next)));
        if(b.kind==0)t.Row("Gas per second",Kit.Compact(d.GasRate(b.level)),Kit.Compact(d.GasRate(next)));
        if(b.kind==0){
            t.Row("Bonus for all mines","+"+Mathf.RoundToInt(100*Duel.MineBonus(b.level))+"%","+"+Mathf.RoundToInt(100*Duel.MineBonus(next))+"%");
            t.Row("Pallet for the "+HunterName,b.level>1?Kit.Compact(Duel.PalletWorth(b.level-1)):"0",Kit.Compact(Duel.PalletWorth(next-1)));
            t.body="The "+HunterName+" learns the region when you start.";
        }
        if(b.kind==2){
            t.Row("Damage",Kit.Compact(Rules.TowerDamage(b.level)),Kit.Compact(Rules.TowerDamage(next)));
            if(Rules.Reach(b.level)!=Rules.Reach(next))t.Row("Range",Rules.Reach(b.level).ToString(),Rules.Reach(next).ToString());
            if(Rules.Period(b.level)!=Rules.Period(next))t.Row("Attack interval",Rules.Period(b.level)+"s",Rules.Period(next)+"s");
        }
        if(b.kind<2&&Rules.Armour(b.kind,b.level)!=Rules.Armour(b.kind,next))t.Row("Damage blocked",Blocked(Rules.Armour(b.kind,b.level)),Blocked(Rules.Armour(b.kind,next)));
        if(Rules.Shield(next)>0&&b.kind==1)t.Row("Shield",Kit.Compact(Rules.Shield(b.level)),Kit.Compact(Rules.Shield(next)));
        if(b.kind==3)t.body=next==2?"The Underground Market unlocks turrets 5 and 6.":"The Global Market unlocks turrets 7 to 10.";
        int same=0;foreach(var u in selection)if(u.kind==b.kind)same++;
        if(same>1)t.note="Applies to all "+same+" selected, one after another while you can pay.";
    }
    void Describe(Cmd c,Tip t){
        int op=c.op;if(op==0)return;
        t.key=c.key;t.need=c.need;
        if(op<0){FieldTip(op,t);return;}
        var u=selected;
        if(op>=Blue){
            var plan=Duel.Plans[op-Blue];
            t.title=plan.title;t.body=plan.detail;t.gas=plan.gas;t.ore=plan.ore;t.seconds=plan.kind==9?0:plan.time;
            t.Row("Size",Duel.Width(op-Blue)+" by "+Duel.Width(op-Blue));t.Row("Life",Kit.Compact(plan.kind==0?Rules.HP(0,d.FirstTier):plan.life));
            if(plan.kind==0){
                t.Row("Gas per second",Kit.Compact(d.GasRate(d.FirstTier)));
                if(d.fallen>2)t.body="Your lost Generator returns one tier lower, at tier "+d.FirstTier+".";
            }
            if(plan.kind==2){t.Row("Damage",Kit.Compact(Rules.TowerDamage(plan.tier)));t.Row("Attack interval",Rules.Period(plan.tier)+"s");t.Row("Range",Rules.Reach(plan.tier).ToString());}
            if(plan.kind==1&&Rules.Shield(plan.tier)>0)t.Row("Shield",Kit.Compact(Rules.Shield(plan.tier)));
            t.note=plan.kind==9?"Uses up the Automated Miner. With several selected, Shift gives each one a site.":"Hold Shift to place several.";return;
        }
        if(op>=Duel.Learn&&op<Duel.Learn+Duel.Powers.Length){PowerTip(op-Duel.Learn,t,c.key);t.note=c.on?"Chosen.":"Permanent choice. One from each row.";return;}
        if(op!=91&&op<=94&&op>=82||op>=153&&op<=161){
            var offer=Duel.Offer(op);t.title=offer.name;t.gas=offer.gas;t.ore=offer.ore;t.seconds=offer.time;
            if(op<=90){t.body="Mines on its own from the closest field.";t.Row("Minerals per second",Kit.Rate(Duel.Yields[op-82]));t.Row("Supply","1");if(op==90)t.note="Twice as big. Its jet pack jumps cliffs of one level on the way. Only one at a time.";}
            else if(offer.damage>0){
                t.body="Fights on its own when the "+HunterName+" comes near. Each other mercenary within 6 lowers its damage by 5%, down to a quarter.";
                t.Row("Damage",Kit.Compact(offer.damage));t.Row("Attack interval",offer.period+"s");t.Row("Range",offer.range.ToString("0"));t.Row("Life",Kit.Compact(offer.life));
                if(offer.shield>0)t.Row("Shield",Kit.Compact(offer.shield));t.Row("Speed",offer.speed.ToString("0.##"));
            }else if(op==153)t.body="The only unit that can build automated mines. Select it and pick a mine. Each one builds a single mine and is used up.";
            else if(op<=156){t.body="Seats "+Duel.Capacity(op-153)+". Blink 8 every 60s. "+Keys.Slot(1)+" loads nearby Simple Miners.";t.Row("Life",Kit.Compact(offer.life));t.Row("Speed",offer.speed.ToString("0.#"));}
            else t.body=op switch{158=>"Mercenaries move 1 faster.",159=>"Mercenaries move another 1 faster.",160=>"Mercenaries can blink 8 every 30 seconds.",_=>"Striders reveal cloaked enemies within 12."};
            return;
        }
        if(op>=76&&op<=81){
            int lot=(op-76)%3;bool buying=op<79;
            t.title=(buying?"Buy ":"Sell ")+Duel.Lots[lot].ToString("N0")+" minerals";
            if(buying)t.gas=d.BuyPrice(lot);else{t.ore=Duel.Lots[lot];t.Row("You receive",d.SellPrice(lot).ToString("N0")+" gas");}
            t.body=buying?"Every purchase raises the price.":"Every sale lowers the price.";return;
        }
        if(op>=10&&op<=13){
            var item=d.rules.Next(op-10);
            if(item==null){t.title="Best tier owned";return;}
            ItemTip(item,t);t.key=c.key;t.need=c.need;return;
        }
        switch(op){
            case 1:t.title="Move";t.body="Right click does the same. Hold Shift to queue waypoints.";break;
            case 15:t.title="Attack-move";t.body="Moves and attacks everything on the way.";break;
            case 16:t.title="Patrol";t.body="Walks back and forth between here and a point.";break;
            case 17:t.title="Stop";break;
            case 18:t.title="Hold position";t.body="Stays in place and does not chase.";break;
            case 6:t.title="Repair";t.body="Walks to a damaged structure or transport and repairs it. Free.";t.note=u==me?"Right click a damaged structure to repair it at once.":null;break;
            case 152:t.title="Automatic repair";t.body="An idle "+ProbeName+" repairs damage within 5 by itself.";t.Row("Now",d.autoRepair?"On":"Off");break;
            case 5:UpgradeTip(u,t);break;
            case 7:t.title="Destroy";t.body="Removes the structure at once without a refund.";t.note="Press twice.";break;
            case 150:t.title="Salvage";t.body="Removes the structure and returns everything it cost.";t.note="Press twice.";
                var worth=Duel.Worth(u);t.Row("Gas",Kit.Compact(worth.gas));if(worth.ore>0)t.Row("Minerals",Kit.Compact(worth.ore));
                if(u.kind==0&&u.level>1)t.note="Press twice. Leaves a pallet worth "+Kit.Compact(Duel.PalletWorth(u.level-1))+" minerals for the "+HunterName+".";break;
            case 74:t.title="Salvage the base";t.body="After 5 seconds returns the full cost of generators, walls, turrets, markets and depots. Final Walls and Turrets 13 and 14 stay. An upgraded Generator drops a pallet for the "+HunterName+". You can cancel.";break;
            case 75:t.title="Cancel salvage";break;
            case 19:t.title="Cancel upgrade";t.body="Full refund.";break;
            case 163:t.title="Cancel last order";t.body="Full refund.";break;
            case 165:t.title="Cancel construction";t.body="Full refund.";break;
            case 148:t.title="Cloak field";t.body="Starts when a structure or upgrade finishes after 1:00 while no turret scores points. All units and structures are cloaked and work 10% faster.";t.Row("Now",d.ninja?"Active":d.ninjaOn?"Waiting for conditions":"Off");break;
            case 151:t.title="Sacrifice";t.body="Uses up the generator to turn your one Power Wall 2 into a wall with 500k life, 500k shield and 70% less damage taken. You can never build a generator again.";t.note="Press twice.";break;
            case 162:t.title=u.held?"Free fire":"Hold fire";t.body="Held turrets do not shoot and stay unnoticed longer.";break;
            case 164:t.title="All turrets: hold or free fire";break;
            case 91:t.title="Invocation of Doom";t.ore=Duel.DoomPrice;t.body="The "+HunterName+" dies 2 seconds later. You win.";t.note="Press twice.";break;
            case 70:
                if(red){t.title="Scan";t.body="Shows an area and everything cloaked in it for 12 seconds.";t.Row("Radius",d.rules.ScanRadius.ToString("0"));t.Row("Recharge",d.rules.ScanDelay+"s");}
                else{PowerTip(d.primary,t,c.key);if(d.primary<2)t.note="Right click toggles autocast. Now "+((d.primary==0?d.autoPrison:d.autoBoost)?"on.":"off.");}break;
            case 71:
                if(red){t.title="Recall";t.body="Returns you to the shop at once.";t.Row("Recharge","180s");}else PowerTip(d.secondary,t,c.key);break;
            case 72:
                if(red){t.title="Cloak";t.body="Invisible and 50% faster for 12 seconds. Attacking ends it.";t.Row("Recharge","55s");}
                else{t.title="Autocast "+Duel.Powers[d.primary];t.body=d.primary==0?"Imprisons the "+HunterName+" by itself when it comes within 3.":"Boosts generators and mines within 7 by itself.";}break;
            case Duel.Shadow:t.title="Shadow Strikes";t.body="Invisible for 15 seconds. Attacks do not end it.";t.Row("Charges",d.shadows+" / "+Duel.MaxShadows);if(d.shadows<Duel.MaxShadows)t.Row("Next charge",Kit.Clock(d.shadowWait));break;
            case Duel.BootScan:t.title="Second scan";t.body="Granted by Magic Boots and the Ring of Sight 7.";if(d.rules.Scan2Radius>0){t.Row("Radius",d.rules.Scan2Radius.ToString("0"));t.Row("Recharge",d.rules.Scan2Delay+"s");}break;
            case 173:t.title="Blink";t.body=u==me||u.kind==Duel.Transport?"Jumps up to 8 with everyone aboard.":"Jumps up to 8 in the chosen direction.";if(u==me||u.kind==Duel.Transport)t.Row("Recharge",Duel.TransportBlinkDelay+"s");break;
            case 177:t.title="Recall mercenaries";t.body="Teleports the selected mercenaries beside a structure or unit.";t.Row("Recharge","60s");break;
            case 174:t.title=u.held?"Free fire":"Hold fire";t.body="Held mercenaries do not shoot.";break;
            case 175:t.title="Board transport";t.body="From further away the "+ProbeName+" walks there and boards by itself. Inside you are hidden and cannot be hit until the transport is destroyed.";break;
            case 178:t.title="Load Simple Miners";t.body="Load up to five within 5. They stop mining while aboard and draw attacks for up to 4s after a wreck.";break;
            case 179:t.title="Drop miners";t.body="Unloads every miner at once. They walk to the rally point, or stay here as scouts without one.";break;
            case 180:t.title=u.held?"Resume mining":"Hold position";t.body="Toggle between scouting and working at the nearest mineral field."+(Duel.Jets(u)?" Its jet pack jumps cliffs of one level on the way.":"");t.note="Right click a mineral field to work there.";break;
            case 186:t.title="Dismiss";t.body="Sends the miner away and frees its place for a better one. No refund.";t.note="Press twice.";break;
            case 185 when u.kind==Duel.Transport:t.title="Rally point";t.body="Miners you drop walk straight to this place, also while the vehicle keeps moving. On a mineral field they start mining. Shift adds further stops.";t.note="Click the vehicle itself to remove it.";break;
            case 185:t.title="Rally point";t.body="New units go straight to this place. Miners sent to minerals start mining there. Shift adds further stops, visited one after the other.";t.note="Right click also sets it. Click the building itself to remove it.";break;
            case 181:t.title="Board nearest vehicle";t.body="Loads selected miners within 3 of a transport.";break;
            case 176:t.title="Leave transport";break;
            case 200:t.title="Sell everything";t.body="Returns the full price of all equipment.";break;
            case 201:case 202:t.title=op==201?"Buy 1 gas":"Buy 10 gas";t.ore=op==201?Rules.GasPrice:10d*Rules.GasPrice;t.body="Gas buys the strongest equipment. It cannot be turned back.";break;
            case LearnAgain:t.title="Same as last match";t.body="Learns "+Duel.Powers[LastPick(0)]+" and "+Duel.Powers[LastPick(1)]+" in one step.";break;
            case GoBack:t.title="Back";break;
            default:
                if(op>=OpenOp){
                    var next=(Page)(op-OpenOp);
                    t.title=pageNames[(int)next];
                    t.body=next switch{Page.Build=>"Structures you can place.",Page.Advanced=>"High tiers of turrets and walls, placed directly.",
                        Page.Abilities=>"Pick one control power and one mobility power for the match.",
                        Page.Shop=>"Weapons, armour and more. Buying needs you within 7 of the shop.",_=>null};
                }break;
        }
    }

    // ---- shop window
    static readonly Arsenal.Kind[] shopKinds={Arsenal.Kind.Blade,Arsenal.Kind.Gloves,Arsenal.Kind.Armor,Arsenal.Kind.Amulet,Arsenal.Kind.Regen,Arsenal.Kind.Boots,Arsenal.Kind.Ring};
    static readonly string[] shopNames={"Blades","Gloves","Armor","Amulets","Potions","Boots","Rings"};
    VisualElement shopBox,powerBox;
    readonly Tile[] shelf=new Tile[17],satchel=new Tile[6];
    readonly Push[] shelfTabs=new Push[7];
    Txt shopNote,shopWorth;
    int shelfKind;
    readonly List<Arsenal.Item> shown=new();
    void BuildShop(){
        shopBox=null;if(!red)return;
        shopBox=new VisualElement().Skin("menu",56).Solid().Pin(windowLayer,float.NaN,float.NaN,BarRim,BarHigh+6,560,506);shopBox.name=Side;
        Kit.Text(shopBox,"Equipment",24,13,200,24,Color.white,TextAnchor.MiddleLeft,true,34);
        shopNote=Kit.Text(shopBox,"",210,13,280,15,steel,TextAnchor.MiddleRight,false,34);
        var close=new Tile(34).At(shopBox,508,14,34,34);close.Put("Icons/cancel");close.click=_=>Back();
        for(int i=0;i<7;i++){
            int n=i;
            shelfTabs[i]=new Push(shopNames[i],()=>ShowShelf(n),14).Center().At(shopBox,18+i*75,56,73,34);
            shelfTabs[i].tip=t=>{t.title=shopNames[n];t.key=(n+1).ToString();t.body=shopKinds[n] switch{
                Arsenal.Kind.Blade=>"Damage of all blades adds up. From the Pro Blade on they attack 5 times as fast.",Arsenal.Kind.Gloves=>"Attack speed. Only the best pair counts and fast blades replace it.",
                Arsenal.Kind.Armor=>"Blocks a share of all damage. Only the best counts.",Arsenal.Kind.Amulet=>"Life. All amulets add up.",Arsenal.Kind.Regen=>"Life per second. Potions add up.",
                Arsenal.Kind.Boots=>"Speed. Magic boots add sight, detection and a second scan.",_=>"Sight and detection of cloaked units. Fits the boots slot."};};
        }
        for(int i=0;i<17;i++){
            var t=shelf[i]=new Tile(80).At(shopBox,24+i%6*87,104+i/6*87,80,80);t.index=i;
            t.click=x=>Buy(x.index);t.tip=(x,tip)=>{if(x.index<shown.Count){ItemTip(shown[x.index],tip);tip.key=Keys.Name(Keys.Shelf(x.index));tip.need=ShopNeed(shown[x.index].id);}};
        }
        new VisualElement().Ghost().Image("Panels/divider",steel.Fade(.4f)).At(shopBox,24,372,512,1);
        Kit.Text(shopBox,"Your bag",26,378,160,15,steel,TextAnchor.MiddleLeft,false,26);
        shopWorth=Kit.Text(shopBox,"",250,378,284,15,steel,TextAnchor.MiddleRight,false,26);
        for(int i=0;i<6;i++){
            var t=satchel[i]=new Tile(76).At(shopBox,24+i*87,408,76,76);t.index=i;t.tip=BagTip;t.click=SellSlot;t.alternate=SellSlot;
        }
        shopBox.Show(false);ShowShelf(0,false);
    }
    void ShowShelf(int kind,bool cue=true){
        shelfKind=kind;shown.Clear();
        foreach(var item in Arsenal.Items)if(item.kind==shopKinds[kind])shown.Add(item);
        for(int i=0;i<7;i++)shelfTabs[i].On(i==kind);
        if(cue)Sound.Toggle();
        FillShelf();
    }
    string ShopNeed(int id)=>d.AtShop?d.rules.Refuse(id):"Return to the shop";
    void Buy(int i){
        if(i>=shown.Count)return;
        string need=ShopNeed(shown[i].id);
        if(need!=""){Refuse(need);return;}
        Issue(Duel.ItemOp+shown[i].id);
    }
    bool ShopKeys(Keyboard k){
        for(int i=0;i<shown.Count;i++)if(Keys.Down(Keys.Shelf(i))){Buy(i);return true;}
        return false;
    }
    void FillShelf(){
        for(int i=0;i<17;i++){
            shelf[i].Show(i<shown.Count);
            if(i>=shown.Count)continue;
            var item=shown[i];bool owned=System.Array.IndexOf(d.rules.bag,item.id)>=0;
            shelf[i].Put(ItemIcon(item),Keys.Name(Keys.Shelf(i)),ShopNeed(item.id)!="",owned,"",item.gas>0?item.gas+" gas":Kit.Compact(item.minerals));
        }
    }
    void ItemTip(Arsenal.Item item,Tip t){
        var r=d.rules;
        t.title=item.name;t.gas=item.gas;t.ore=item.minerals;t.body=item.effect+".";
        // What the purchase would do to the live numbers.
        switch(item.kind){
            case Arsenal.Kind.Blade:t.Row("Damage",Kit.Compact(r.Damage),Kit.Compact(Mathf.Min(Arsenal.DamageCap,r.Damage+item.power+Mathf.Floor(item.power*.25f*r.pace))));if(item.swift)t.Row("Attack interval",r.Interval.ToString("0.##")+"s",(item.id==Arsenal.FinalBlade?.06f:.3f).ToString("0.##")+"s");break;
            case Arsenal.Kind.Gloves:if(r.weapon<9)t.Row("Attack interval",r.Interval.ToString("0.##")+"s",(Arsenal.BasePeriod/Mathf.Max(item.power,r.gloves>0?Arsenal.Get(Arsenal.Kind.Gloves,r.gloves).power:1)).ToString("0.##")+"s");break;
            case Arsenal.Kind.Armor:t.Row("Damage blocked",Blocked(r.Taken),Blocked(Mathf.Min(r.Taken,item.power)));break;
            case Arsenal.Kind.Amulet:t.Row("Life",Kit.Compact(r.MaxHP),Kit.Compact(Mathf.Min(Arsenal.LifeCap,r.MaxHP+item.power)));break;
            case Arsenal.Kind.Regen:t.Row("Life per second",Kit.Rate(r.Regen),Kit.Rate(item.tier==12&&r.Tier(Arsenal.Kind.Regen)<12?item.power:r.Regen+item.power));break;
            case Arsenal.Kind.Boots:{var old=Arsenal.Get(Arsenal.Kind.Boots,r.boots);t.Row("Speed",r.Speed.ToString("0.##"),(r.Speed-(old?.power??0)+Mathf.Max(item.power,old?.power??0)).ToString("0.##"));break;}
            case Arsenal.Kind.Ring:{var old=Arsenal.Get(Arsenal.Kind.Ring,r.Tier(Arsenal.Kind.Ring));t.Row("Sight",r.Sight.ToString("0.#"),(r.Sight-(old?.sight??1)+Mathf.Max(item.sight,old?.sight??0)).ToString("0.#"));t.Row("Detects within",r.Detect.ToString("0.#"),Mathf.Max(r.Detect,item.detect).ToString("0.#"));break;}
        }
        t.note=item.kind==Arsenal.Kind.Regen&&item.tier==12?"Replaces all lesser potions. Several of these add up.":item.Stacks?"Several add up. Sells for the full price.":"Only the best one counts. Trades in the old piece at full price.";
    }

    // ---- power choice window
    readonly VisualElement[] powerRows=new VisualElement[9];
    readonly Tile[] powerPicks=new Tile[9];
    static int PowerSlot(int i)=>i<4?i:Columns+i-4;
    void BuildPowers(){
        powerBox=null;if(red)return;
        powerBox=new VisualElement().Skin("menu",56).Solid().Pin(windowLayer,float.NaN,float.NaN,BarRim,BarHigh+6,820,438);powerBox.name=Side;
        Kit.Text(powerBox,"Choose your powers",26,14,400,25,Color.white,TextAnchor.MiddleLeft,true,36);
        Kit.Text(powerBox,"One from each side, for the whole match",380,14,370,15,steel,TextAnchor.MiddleRight,false,36);
        var close=new Tile(34).At(powerBox,766,15,34,34);close.Put("Icons/cancel");close.click=_=>Back();
        Kit.Text(powerBox,"Control",30,56,300,17,amber,TextAnchor.MiddleLeft,true,28);
        Kit.Text(powerBox,"Mobility",424,56,300,17,amber,TextAnchor.MiddleLeft,true,28);
        for(int i=0;i<9;i++){
            int n=i,power=i<4?Duel.PrimaryChoices[i]:Duel.SecondaryChoices[i-4];
            var row=powerRows[i]=new VisualElement().At(powerBox,i<4?26:420,86+(i<4?i:i-4)*67,376,64);
            var t=powerPicks[i]=new Tile(60).At(row,0,2,60,60);t.index=PowerSlot(i);t.click=x=>Press(cmds[x.index]);
            t.tip=(x,tip)=>Describe(cmds[x.index],tip);
            Kit.Text(row,Duel.Powers[power],72,3,300,17,Color.white,TextAnchor.MiddleLeft,true,22);
            var text=Kit.Text(row,powerText[power].Replace("{h}",HunterName),72,25,300,14,new Color(.72f,.8f,.85f),TextAnchor.UpperLeft,false,38);text.style.whiteSpace=WhiteSpace.Normal;
        }
        var again=new Push("Same as last match",()=>Command(LearnAgain),17,"recall").At(powerBox,26,372,300,42);
        again.Set("Same as last match",Keys.Slot(10));again.tip=t=>{Describe(cmds[10],t);};
        powerBox.Show(false);
    }
    void TickWindows(){
        shopBox?.Show(page==Page.Shop);powerBox?.Show(page==Page.Abilities);
        if(!slow)return;
        if(page==Page.Shop&&shopBox!=null){
            shopNote.Set(d.AtShop?"In range of the shop":"Return to the shop to trade",d.AtShop?mint:fire);
            shopWorth.Set("Everything you own: "+Kit.Compact(d.rules.Wealth)+" minerals");
            FillShelf();
            for(int i=0;i<6;i++){
                int id=d.rules.bag[i];
                if(id<0)satchel[i].Empty();
                else{var item=Arsenal.Items[id];satchel[i].Put(ItemIcon(item),"",false,false,"",Kit.Int(item.tier));}
            }
        }
        if(page==Page.Abilities&&powerBox!=null)for(int i=0;i<9;i++){
            var c=cmds[PowerSlot(i)];if(c.op<Duel.Learn)continue;
            powerPicks[i].Put(c.icon,c.key,c.need!="",c.on);
            powerRows[i].style.opacity=c.need!=""?.42f:1;
        }
    }
}
