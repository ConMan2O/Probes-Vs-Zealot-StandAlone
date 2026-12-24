using UnityEngine;

// A mineral field is a thing of its own: a click selects it and shows what is left, who digs there and what it brings in.
// Its card sends the Probe, idle miners or everything the Depots train.
public partial class Hunt {
    const int FieldProbe=-11,FieldIdle=-12,FieldRally=-13;
    // Room for six: one at each end, two in front and two behind.
    const int FieldRoom=6;
    int shownRock=-1;
    string FieldName=>rockPicked>=0&&d.Rich(rockPicked)?"Rich Mineral Field":"Mineral Field";
    string FieldNote=>d.Left(rockPicked)<=0?"Nothing is left here. Its miners have moved on.":
        red?"Miners work beside these fields. A field that is being cut means the "+ProbeName+" has been here.":
        "Right click it with miners to dig here, or with the "+ProbeName+" or a vehicle to go there."+(d.Rich(rockPicked)?" Rich ground pays more per load.":"");
    void FieldInfo(){
        double left=d.Left(rockPicked);int crew=d.Crew(rockPicked,out float rate);
        nameText.Set(FieldName);kindText.Set("Resource");
        lifeBar.Set((float)(left/Duel.FieldSize),d.Rich(rockPicked)?new Color(.95f,.75f,.28f):new Color(.28f,.68f,1));
        lifeBar.text.Set(System.Math.Ceiling(left).ToString("N0")+" minerals left");
        shieldBar.Show(false);workBar.Show(false);
        stateText.Show(true);stateText.style.top=74;
        // The other side only knows what is public.
        stateText.Set(red?"":left<=0?"Used up":crew==0?"Nobody digs here":crew==1?"1 miner digs here":crew+" miners dig here",crew>0?mint:amber);
        for(int i=0;i<6;i++)facts[i].zone.Show(false);
        if(!red){
            Fact(0,"miner","Miners at this field",crew+" / "+FieldRoom);
            Fact(1,"minerals","Minerals per second",Kit.Rate(rate),sky);
            if(rate>0)Fact(2,"clock","Lasts for another",Lasting(left/rate));
        }
        divide.Show(true);
        sidePower.Show(false);sideBag.Show(false);sideQueue.Show(false);sideMarket.Show(false);sideText.Show(true);
        sideNote.Set(FieldNote);
    }
    static string Lasting(double seconds)=>seconds>=360000?"99h +":seconds>=3600?(int)(seconds/3600)+"h":seconds>=60?(int)(seconds/60)+"m":(int)seconds+"s";
    void FieldCard(){
        bool empty=d.Left(rockPicked)<=0;string gone=empty?"Nothing is left here":"";
        Slot(0,FieldProbe,"Icons/runner");
        FindIdle();int idle=0;foreach(var u in idlers)if(u.kind==Duel.Miner)idle++;
        Slot(1,FieldIdle,"Icons/miner",empty?gone:idle==0?"No idle miners":"",false,idle>0?Kit.Int(idle):"");
        int depots=0;foreach(var b in d.buildings.Values)if(b.kind==4)depots++;
        Slot(2,FieldRally,"Icons/rally",empty?gone:depots==0?"Requires a Depot":"");
    }
    void FieldOrder(int op){
        int rock=rockPicked;if(rock<0)return;
        switch(op){
            case FieldProbe:Issue(1,rock);Tell(ProbeName+" is on its way to this field");break;
            case FieldIdle:
                FindIdle();
                foreach(var u in idlers)if(u.kind==Duel.Miner){Issue(182,u.id);Issue(183,rock);}
                Tell("Idle miners sent to this field");break;
            case FieldRally:
                foreach(var b in d.buildings.Values)if(b.kind==4){Issue(184,Route.Cell(b.p));Issue(185,rock);}
                Tell("New miners will go to this field");break;
        }
        Point(rock,false);Sound.Click();
    }
    void FieldTip(int op,Tip t){
        t.title=op==FieldProbe?"Send the "+ProbeName:op==FieldIdle?"Send idle miners":"Rally Depots here";
        t.body=op==FieldProbe?"Moves the "+ProbeName+" beside this field.":op==FieldIdle?"Every miner without work digs here. When it is full they take the fields next to it.":"Every Depot sends its new miners to this field.";
    }
    readonly System.Collections.Generic.HashSet<int> marked=new();
    // A ring on the selected field, and on every field the selected units dig at or are on their way to.
    void DrawFields(){
        if(Scene)return;
        if(rockPicked>=0){
            var p=Duel.Rock(rockPicked);
            fx.Draw(Vfx.Mark.Disc,Pos(p),Lit(new Color(.2f,.8f,1,.28f)),1.5f,0,.4f);
            fx.Draw(Vfx.Mark.Select,Pos(p),Lit(new Color(.45f,1,1)),1.5f,.15f);
        }
        if(red)return;
        marked.Clear();
        foreach(var u in selection){
            if(!Own(u)||u.kind>=0)continue;
            int rock=u.kind==Duel.Miner?d.RockOf(u):u.path.Count>0&&u.goal>=0&&d.IsRock(u.goal)?d.FieldAt(u.goal):-1;
            if(rock>=0&&marked.Add(rock)&&rock!=rockHover)Ring(Duel.Rock(rock),1.18f,new Color(.35f,.85f,1,.8f),.06f);
        }
    }
}
