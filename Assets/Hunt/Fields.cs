using UnityEngine;

// A mineral field is a thing of its own: a click selects it and shows what is left, who digs there and what it brings in.
// Its card sends the Probe, idle miners or everything the Depots train.
public partial class Hunt {
    const int FieldProbe=-11,FieldIdle=-12,FieldRally=-13;
    // Room for six: one at each end, two in front and two behind.
    const int FieldRoom=6;
    int shownRock=-1;
    string FieldName=>rockPicked>=0&&d.Rich(rockPicked)?"Rich Mineral Field":"Mineral Field";
    string FieldNote=>FieldLeft()<=0?"Nothing is left here. Its miners have moved on.":
        red?"Miners work beside these fields. A field that is being cut means the "+ProbeName+" has been here.":
        "Right click it with miners to dig here, or with the "+ProbeName+" or a vehicle to go there."+(d.Rich(rockPicked)?" Rich ground pays more per load.":"");
    // What the hunter last saw of a field. Out of sight its numbers stand still.
    readonly System.Collections.Generic.Dictionary<int,double> veins=new();
    double FieldLeft(){
        if(!red)return d.Left(rockPicked);
        if(d.Seen(Route.At(rockPicked),true))veins[rockPicked]=d.Left(rockPicked);
        return veins.TryGetValue(rockPicked,out double known)?known:Duel.FieldSize;
    }
    void FieldInfo(){
        double left=FieldLeft();int crew=d.Crew(rockPicked,out float rate);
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
    // The crystals of a field light up and get a clean line around them. Nothing is painted on the ground.
    // 3 selected, 2 under the pointer, 1 where the selected units dig or are heading.
    readonly System.Collections.Generic.Dictionary<int,Renderer[]> crystals=new();
    readonly System.Collections.Generic.Dictionary<int,int> litNow=new(),litBefore=new();
    readonly System.Collections.Generic.Dictionary<Renderer,Material> stone=new();
    static readonly System.Collections.Generic.Dictionary<(Material,int),Material> bright=new();
    static readonly Material[] rims=new Material[4];
    Transform orchard;
    void LightField(int rock,int how){if(rock>=0&&(!litNow.TryGetValue(rock,out int now)||how>now))litNow[rock]=how;}
    void ShowFields(){
        if(!orchard){
            crystals.Clear();litBefore.Clear();stone.Clear();
            orchard=GameObject.Find("Minerals")?.transform;if(!orchard)return;
            for(int i=0;i<orchard.childCount;i++){
                var c=orchard.GetChild(i);int rock=d.FieldAt((int)c.position.x+256*(int)c.position.z);
                if(rock>=0)crystals[rock]=c.GetComponentsInChildren<Renderer>();
            }
        }
        foreach(var was in litBefore)if(!litNow.ContainsKey(was.Key))Dress(was.Key,0);
        foreach(var now in litNow)if(!litBefore.TryGetValue(now.Key,out int before)||before!=now.Value)Dress(now.Key,now.Value);
        litBefore.Clear();foreach(var now in litNow)litBefore[now.Key]=now.Value;
        void Dress(int rock,int how){
            if(!crystals.TryGetValue(rock,out var parts))return;
            foreach(var part in parts){
                if(!part)continue;
                if(!stone.TryGetValue(part,out var own))stone[part]=own=part.sharedMaterial;
                if(how==0){part.sharedMaterials=new[]{own};continue;}
                if(!bright.TryGetValue((own,how),out var glow)||!glow){
                    bright[(own,how)]=glow=new Material(own){name=own.name+" lit "+how};
                    float gain=how==3?1.42f:how==2?1.15f:1.05f;
                    foreach(var id in new[]{"_BaseColor","_EmissionColor","_Core","_Tip"})if(glow.HasProperty(id)){var c=glow.GetColor(id)*gain;c.a=1;glow.SetColor(id,c);}
                }
                if(!rims[how]){
                    rims[how]=new Material(Resources.Load<Shader>("Outline")){name="Field line "+how};
                    rims[how].SetColor("_Tint",how==3?new Color(.55f,1.05f,1.2f):how==2?new Color(.42f,.80f,.92f):new Color(.16f,.42f,.52f));
                    rims[how].SetFloat("_Width",how==3?2.2f:how==2?1.7f:1.3f);
                }
                part.sharedMaterials=new[]{glow,rims[how]};
            }
        }
    }
    void DrawFields(){
        litNow.Clear();
        if(!Scene){
            LightField(rockPicked,3);
            if(rockHover!=rockPicked)LightField(rockHover,2);
            if(!red)MarkWork();
        }
        ShowFields();
    }
    void MarkWork(){
        marked.Clear();
        foreach(var u in selection){
            if(!Own(u)||u.kind>=0)continue;
            int rock=u.kind==Duel.Miner?d.RockOf(u):u.path.Count>0&&u.goal>=0&&d.IsRock(u.goal)?d.FieldAt(u.goal):-1;
            if(rock>=0&&marked.Add(rock))LightField(rock,1);
        }
    }
}
