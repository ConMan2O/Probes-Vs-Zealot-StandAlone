using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Something earned: a skin, a frame for the portrait, a banner behind the profile, a title, or the colour a Zealot burns in. By level or by rank, never both.</summary>
public sealed class Reward {
    public enum Kind { Runner,Hunter,Frame,Banner,Title,Glow }
    public readonly string id,name;public readonly Kind kind;public readonly int level,rank;
    Reward(Kind kind,string id,string name,int level,int rank){this.kind=kind;this.id=id;this.name=name;this.level=level;this.rank=rank;}
    public bool Skin=>kind is Kind.Runner or Kind.Hunter;
    public string Model=>(kind==Kind.Hunter?"Hunter_":"Runner_")+id.Substring(2);
    public string Art=>kind==Kind.Frame?"Career/frame_"+id.Substring(2):kind==Kind.Banner?"Career/banner_"+id.Substring(2):Skin?"Portraits/"+Model:"";
    /// <summary>False while its art is not in this build. Such a reward is neither shown nor announced. A skin is told by its small portrait: only worn models are loaded.</summary>
    public bool Ready=>kind is Kind.Title or Kind.Glow||Kit.Tex(Art);
    /// <summary>What a glow looks like.</summary>
    public Color Tone=Color.white;
    /// <summary>How to earn it, "Level 10" or "Rank B-".</summary>
    public string Price=>level>0?"Level "+level:"Rank "+Ladder.Name(rank);
    /// <summary>The same inside a sentence.</summary>
    public string Where=>level>0?"level "+level:"rank "+Ladder.Name(rank);
    public string Sort=>kind switch{Kind.Runner=>"Probe skin",Kind.Hunter=>"Zealot skin",Kind.Frame=>"Portrait frame",Kind.Banner=>"Banner",Kind.Glow=>"Zealot glow",_=>"Title"};
    public static Reward Find(string id){foreach(var r in All)if(r.id==id)return r;return null;}

    static Reward P(string name,int level,int rank=-1)=>new(Kind.Runner,"r."+name,name,level,rank);
    static Reward Z(string name,int level,int rank=-1)=>new(Kind.Hunter,"h."+name,name,level,rank);
    static Reward F(string key,string name,int level,int rank=-1)=>new(Kind.Frame,"f."+key,name,level,rank);
    static Reward B(string key,string name,int level,int rank=-1)=>new(Kind.Banner,"b."+key,name,level,rank);
    static Reward T(string name,int level,int rank=-1)=>new(Kind.Title,"t."+name,name,level,rank);
    static Reward G(string name,Color tone,int level,int rank=-1)=>new(Kind.Glow,"g."+name,name,level,rank){Tone=tone};
    // The order inside a kind is part of the network greeting: only ever add at the end of a kind.
    public static readonly Reward[] All={
        P("Rust",2),P("Arctic",8),P("Hazard",15),P("Nova",30),P("Scout",0,3),P("Stealth",0,6),P("Aegis",0,9),P("Paragon",0,12),
        Z("Ash",3),Z("Frost",10),Z("Warlord",25),Z("Phantom",0,3),Z("Obsidian",0,6),Z("Eclipse",0,9),Z("Sovereign",0,12),Z("Infinite",0,22),
        // Bodies of their own, not only colours.
        Z("Harrow",1),Z("Anvil",1),Z("Oni",1),
        F("steel","Steel frame",5),F("brass","Brass frame",12),F("ice","Cold frame",18),F("fang","Fang frame",24),F("ember","Ember frame",35),F("night","Eclipse frame",0,12),
        B("dusk","Dusk",4),B("foundry","Foundry",9),B("glacier","Glacier",14),B("storm","Storm",20),B("rift","Rift",28),B("crown","Black sun",0,9),
        T("Survivor",3),T("Tracker",6),T("Night watch",7),T("Relentless",11),T("Saboteur",13),T("Veteran",16),T("Iron will",17),T("Shadow",19),T("Warden",21),T("Nemesis",22),T("Unbroken",23),T("Night terror",26),T("Architect",27),T("Dreadnought",29),
        T("Legend",40),T("Immortal",50),T("Ancient",75),T("Eternal",100),T("Challenger",0,6),T("Champion",0,12),T("Beyond",0,22),T("Endless",0,112),
        G("Blood",new(1,.10f,.06f),1),G("Gold",new(1,.66f,.16f),1),G("Jade",new(.12f,1,.42f),1),G("Azure",new(.14f,.52f,1),1),G("Violet",new(.56f,.20f,1),1),G("Frostfire",new(.52f,.92f,1),6),G("Rift",new(1,.14f,.62f),13),G("Daybreak",new(1,.94f,.82f),0,9)
    };
    static readonly Dictionary<Kind,List<Reward>> groups=new();
    public static List<Reward> Of(Kind kind){
        if(!groups.TryGetValue(kind,out var all)){all=new();foreach(var r in All)if(r.kind==kind)all.Add(r);groups[kind]=all;}
        return all;
    }
    /// <summary>The next one by level, or by rank. Null when all are earned.</summary>
    public static Reward Next(Profile p,bool byRank){
        Reward best=null;
        foreach(var r in All)if(!p.Has(r.id)&&(r.level==0)==byRank&&r.Ready&&(best==null||(byRank?r.rank<best.rank:r.level<best.level)||(byRank?r.rank==best.rank:r.level==best.level)&&!best.Skin&&r.Skin))best=r;
        return best;
    }
}

/// <summary>Which model a unit wears. Looks only: the simulation knows nothing of it.</summary>
public static class Skins {
    /// <summary>Model file for a skin such as "r.Rust". Falls back to the plain hero while there is no such file.</summary>
    public static string Model(bool hunter,string id,string glow){
        string model=Model(hunter,id);
        if(!hunter||string.IsNullOrEmpty(glow)||glow.Length<3)return model;
        if(lit.TryGetValue((model,glow),out var full))return full;
        return lit[(model,glow)]=Reward.Find(glow)?.kind==Reward.Kind.Glow?model+"~"+glow.Substring(2):model;
    }
    static readonly Dictionary<(string,string),string> lit=new();
    /// <summary>"Hunter_Frost~Jade" is the model "Hunter_Frost" that burns in jade.</summary>
    public static string Body(string model){int at=model.IndexOf('~');return at<0?model:model.Substring(0,at);}
    public static string Model(bool hunter,string id){
        string plain=hunter?"Hunter":"Runner";
        if(string.IsNullOrEmpty(id)||id.Length<3)return plain;
        if(known.TryGetValue((hunter,id),out var model))return model;
        string name=plain+"_"+id.Substring(2);
        return known[(hunter,id)]=HuntArt.Exists(name)?name:plain;
    }
    // Asked every frame for both heroes.
    static readonly Dictionary<(bool,string),string> known=new();
    /// <summary>"Hunter" for "Hunter_Frost". Other models keep their name.</summary>
    public static string Plain(string model)=>model.StartsWith("Hunter")?"Hunter":model.StartsWith("Runner")?"Runner":model;
}

/// <summary>What one player shows the other: level, rank and what they wear. Four numbers on the wire, checked on arrival.</summary>
public struct Card {
    public int level,points;public string runner,hunter,title,frame,banner,glow;
    public string Skin(bool red)=>red?hunter:runner;
    public static Card Of(Profile p)=>new(){level=p.Level,points=p.points,runner=p.runnerSkin,hunter=p.hunterSkin,title=p.title,frame=p.frame,banner=p.banner,glow=p.glow};
    public const int Words=4;
    const int Tag=0x5b<<24,Room=(1<<22)-1;
    static int Index(Reward.Kind kind,string id)=>Reward.Of(kind).FindIndex(r=>r.id==id)+1;
    static string Id(Reward.Kind kind,int i){var all=Reward.Of(kind);return i>0&&i<=all.Count?all[i-1].id:"";}
    public int Word(int i)=>Tag|i<<22|i switch{
        0=>Mathf.Clamp(level,1,Room),1=>Mathf.Clamp(points,0,Room),3=>Index(Reward.Kind.Glow,glow),
        _=>Index(Reward.Kind.Runner,runner)|Index(Reward.Kind.Hunter,hunter)<<4|Index(Reward.Kind.Title,title)<<8|Index(Reward.Kind.Frame,frame)<<13|Index(Reward.Kind.Banner,banner)<<17};
    /// <summary>Takes one word in. False when it is not the expected part of a card.</summary>
    public bool Take(int i,int word){
        if((word&~Room)!=(Tag|i<<22))return false;
        int v=word&Room;
        if(i==0)level=Mathf.Max(1,v);
        else if(i==1)points=v;
        else if(i==3)glow=Id(Reward.Kind.Glow,v&15);
        else{runner=Id(Reward.Kind.Runner,v&15);hunter=Id(Reward.Kind.Hunter,v>>4&15);title=Id(Reward.Kind.Title,v>>8&31);frame=Id(Reward.Kind.Frame,v>>13&15);banner=Id(Reward.Kind.Banner,v>>17&15);}
        return true;
    }
    /// <summary>A computer opponent close to the player, in a random skin.</summary>
    public static Card Rival(Profile p,System.Random dice){
        string Any(Reward.Kind kind){var all=Reward.Of(kind).FindAll(r=>r.Ready);int i=dice.Next(all.Count+1);return i==0?"":all[i-1].id;}
        return new Card{level=Mathf.Max(1,p.Level+dice.Next(-2,4)),points=Mathf.Max(0,p.points+dice.Next(-130,150)),runner=Any(Reward.Kind.Runner),hunter=Any(Reward.Kind.Hunter),title=Any(Reward.Kind.Title),frame=Any(Reward.Kind.Frame),banner=Any(Reward.Kind.Banner),glow=Any(Reward.Kind.Glow)};
    }
}
