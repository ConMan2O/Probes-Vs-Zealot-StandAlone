using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Something earned: a skin, a frame for the portrait, a banner behind the profile, a title, or the colour a Zealot burns in. By level or by rank, never both.</summary>
public sealed class Reward {
    public enum Kind { Runner,Hunter,Frame,Banner,Title,Glow }
    public readonly string id,name;public readonly Kind kind;public readonly int level,rank;
    Reward(Kind kind,string id,string name,int level,int rank){this.kind=kind;this.id=id;this.name=name;this.level=level;this.rank=rank;}
    public bool Skin=>kind is Kind.Runner or Kind.Hunter;
    /// <summary>The body a look belongs to: "" for the knight and the standard Probe, "h.Harrow" for Harrow and all its chromas.</summary>
    public string Suit=>Skin?Array.Find(Suits(kind==Kind.Hunter),s=>id==s||id.StartsWith(s+"_"))??"":"";
    /// <summary>The same body in other colours.</summary>
    public bool Chroma=>Skin&&id!=Suit;
    /// <summary>The bodies of the Zealot or the Probe. Each one has its own chromas.</summary>
    public static string[] Suits(bool hunter)=>hunter?zealots:probes;
    static readonly string[] zealots={"","h.Harrow","h.Anvil","h.Oni"},probes={"","r.Strider","r.Orb","r.Beetle"};
    public static string SuitOf(string id)=>Find(id)?.Suit??"";
    public static string SuitName(bool hunter,string suit)=>suit!=""?suit.Substring(2):hunter?"Crimson":"Standard";
    public string Model=>(kind==Kind.Hunter?"Hunter_":"Runner_")+id.Substring(2);
    public string Art=>kind==Kind.Frame?"Career/frame_"+id.Substring(2):kind==Kind.Banner?"Career/banner_"+id.Substring(2):Skin?"Portraits/"+Model:"";
    /// <summary>False while its art is not in this build. Such a reward is neither shown nor announced. A skin is told by its small portrait: only worn models are loaded.</summary>
    public bool Ready=>kind is Kind.Title or Kind.Glow||Kit.Tex(Art)||Chroma&&Skins.Paint(Model)!=null;
    /// <summary>What a glow looks like.</summary>
    public Color Tone=Color.white;
    /// <summary>How to earn it, "Level 10" or "Rank B-".</summary>
    public string Price=>level>0?"Level "+level:"Rank "+Ladder.Name(rank);
    /// <summary>The same inside a sentence.</summary>
    public string Where=>level>0?"level "+level:"rank "+Ladder.Name(rank);
    public string Sort=>kind switch{Kind.Runner or Kind.Hunter=>Chroma?SuitName(kind==Kind.Hunter,Suit)+" chroma":kind==Kind.Hunter?"Zealot skin":"Probe skin",Kind.Frame=>"Portrait frame",Kind.Banner=>"Banner",Kind.Glow=>"Zealot glow",_=>"Title"};
    public static Reward Find(string id){foreach(var r in All)if(r.id==id)return r;return null;}

    static Reward P(string name,int level,int rank=-1)=>new(Kind.Runner,"r."+name,name,level,rank);
    static Reward Z(string name,int level,int rank=-1)=>new(Kind.Hunter,"h."+name,name,level,rank);
    static Reward C(string suit,string name,int level,int rank=-1)=>new(Kind.Hunter,"h."+suit+"_"+name,name,level,rank);
    static Reward D(string suit,string name,int level,int rank=-1)=>new(Kind.Runner,"r."+suit+"_"+name,name,level,rank);
    static Reward F(string key,string name,int level,int rank=-1)=>new(Kind.Frame,"f."+key,name,level,rank);
    static Reward B(string key,string name,int level,int rank=-1)=>new(Kind.Banner,"b."+key,name,level,rank);
    static Reward T(string name,int level,int rank=-1)=>new(Kind.Title,"t."+name,name,level,rank);
    static Reward G(string name,Color tone,int level,int rank=-1)=>new(Kind.Glow,"g."+name,name,level,rank){Tone=tone};
    // The order inside a kind is part of the network greeting: only ever add at the end of a kind.
    public static readonly Reward[] All={
        P("Rust",2),P("Arctic",8),P("Hazard",15),P("Nova",30),P("Scout",0,3),P("Stealth",0,6),P("Aegis",0,9),P("Paragon",0,12),P("Strider",1),P("Orb",1),P("Beetle",1),
        D("Strider","Jungle",1),D("Strider","Polar",1),D("Strider","Cinder",10),D("Strider","Cobalt",18),D("Strider","Brass",0,5),D("Strider","Phantom",0,11),
        D("Orb","Pearl",1),D("Orb","Redshift",1),D("Orb","Toxic",8),D("Orb","Solar",20),D("Orb","Amethyst",0,4),D("Orb","Umbra",0,10),
        D("Beetle","Scarab",1),D("Beetle","Ruby",1),D("Beetle","Moss",12),D("Beetle","Sapphire",21),D("Beetle","Moth",0,6),D("Beetle","Nightwing",0,12),
        Z("Ash",3),Z("Frost",10),Z("Warlord",25),Z("Phantom",0,3),Z("Obsidian",0,6),Z("Eclipse",0,9),Z("Sovereign",0,12),Z("Infinite",0,22),
        // Bodies of their own, not only colours.
        Z("Harrow",1),Z("Anvil",1),Z("Oni",1),
        C("Harrow","Bone",1),C("Harrow","Bloodmoon",1),C("Harrow","Grave",7),C("Harrow","Wraith",16),C("Harrow","Gilded",0,5),C("Harrow","Void",0,12),
        C("Anvil","Desert",1),C("Anvil","Arctic",1),C("Anvil","Hazard",9),C("Anvil","Magma",19),C("Anvil","Cobalt",0,4),C("Anvil","Titan",0,11),
        C("Oni","Ivory",1),C("Oni","Midnight",1),C("Oni","Jade",11),C("Oni","Shogun",22),C("Oni","Sakura",0,7),C("Oni","Ghost",0,13),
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
        foreach(var r in All)if(!p.Has(r.id)&&(r.level==0)==byRank&&r.Ready&&(best==null||(byRank?r.rank<best.rank:r.level<best.level)||(byRank?r.rank==best.rank:r.level==best.level)&&Worth(r)>Worth(best)))best=r;
        return best;
    }
    static int Worth(Reward r)=>r.kind==Kind.Runner?2:r.kind==Kind.Hunter?1:0;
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
    /// <summary>The body a hero's model stands on: "Hunter_Harrow" for "Hunter_Harrow_Bone~Jade", "Hunter" for "Hunter_Frost", "Runner_Orb" for "Runner_Orb_Pearl". Others keep their name.</summary>
    public static string Suit(string model){
        if(model==null||model==Plain(model)&&model is not("Hunter" or "Runner"))return model;
        if(suits.TryGetValue(model,out var suit))return suit;
        string body=Body(model),plain=suit=Plain(model);
        foreach(var s in Reward.Suits(plain=="Hunter"))if(s!=""&&(body+"_").StartsWith(plain+"_"+s.Substring(2)+"_"))suit=plain+"_"+s.Substring(2);
        return suits[model]=suit;
    }
    static readonly Dictionary<string,string> suits=new();

    /// <summary>The colours of a chroma: main armour, second armour, cloth, trim, and what burns.</summary>
    public sealed class Dye { public readonly Color[] tones;public readonly Color glow;public Dye(string a,string b,string c,string d,string glow){tones=new[]{Hex(a),Hex(b),Hex(c),Hex(d)};this.glow=Hex(glow);} }
    static Color Hex(string s){ColorUtility.TryParseHtmlString("#"+s,out var c);return c;}
    static readonly Dictionary<string,Dye> dyes=new(){
        {"Hunter_Harrow_Bone",new("a89c84","d8ccb0","2a2622","6e5a3c","ffb45a")},{"Hunter_Harrow_Bloodmoon",new("2a2426","6a1a1c","4a0c10","5c4038","ff2418")},
        {"Hunter_Harrow_Grave",new("3c4a58","8494a0","1c2834","5a6670","62b8ff")},{"Hunter_Harrow_Wraith",new("2c2636","5c4c78","241634","6e6480","a24cff")},
        {"Hunter_Harrow_Gilded",new("1e1c1c","b0803a","161416","d8a850","ffc048")},{"Hunter_Harrow_Void",new("121214","26262c","0c0c0f","4a4a54","f4f0ff")},
        {"Hunter_Anvil_Desert",new("a08658","5c4a34","4a3a28","8a6a40","ff8a30")},{"Hunter_Anvil_Arctic",new("b4c0c8","56646e","38444c","7c8a92","5cc4ff")},
        {"Hunter_Anvil_Hazard",new("c08a14","26262a","201e1c","5a5a5c","ffb020")},{"Hunter_Anvil_Magma",new("26201e","6a2014","1e1614","7a4a30","ff4a14")},
        {"Hunter_Anvil_Cobalt",new("20406e","48566a","1a2434","7a8698","48a0ff")},{"Hunter_Anvil_Titan",new("1a1a1e","b0843c","141416","dcb060","ffd070")},
        {"Hunter_Oni_Ivory",new("2c2c30","c8bca4","2a2624","7a1c1c","ff3418")},{"Hunter_Oni_Midnight",new("1c222c","20386a","141a26","8a96a8","3c90ff")},
        {"Hunter_Oni_Jade",new("20262a","1c5c44","141e1a","a08a54","2cff90")},{"Hunter_Oni_Shogun",new("242022","b8862e","3a0c10","7a1418","ff8a24")},
        {"Hunter_Oni_Sakura",new("2a262c","b0647c","2a1a26","d8b0bc","ff5a9c")},{"Hunter_Oni_Ghost",new("a8acb4","d4d6da","8c929c","5a6068","dcf0ff")},
        {"Runner_Strider_Jungle",new("5a6440","343c2c","1c1f1a","a07828","ffc23a")},{"Runner_Strider_Polar",new("c4ccd2","5a7486","2c343c","2a7ab0","62ccff")},
        {"Runner_Strider_Cinder",new("2c2a2c","6a2016","141214","c04a14","ff4a18")},{"Runner_Strider_Cobalt",new("26467a","7c8894","181e28","c0c8d0","6ab4ff")},
        {"Runner_Strider_Brass",new("a07a3c","4a3424","201a14","2c6a5c","ffcf6a")},{"Runner_Strider_Phantom",new("3a3448","6a5490","18141f","8a5ac8","b06aff")},
        {"Runner_Orb_Pearl",new("ccccc6","b08a48","2a2a2c","c8a050","7ae0ff")},{"Runner_Orb_Redshift",new("2a2628","7a1c1a","141214","b02a20","ff3422")},
        {"Runner_Orb_Toxic",new("3c4634","8a9440","1a1e18","6aa02c","9aff3a")},{"Runner_Orb_Solar",new("a8782c","2c2826","1a1614","e0a840","ffb63c")},
        {"Runner_Orb_Amethyst",new("4a3468","8c84a0","1c1626","9a6ad8","c07aff")},{"Runner_Orb_Umbra",new("161618","3c3c42","0c0c0e","8a8a92","f4f4ff")},
        {"Runner_Beetle_Scarab",new("a87e30","1e4a6a","1c1814","e0b050","4ad8ff")},{"Runner_Beetle_Ruby",new("6e1418","3a2224","181012","c89a4a","ff4a34")},
        {"Runner_Beetle_Moss",new("4e5a2a","6a5234","1c1c14","9a7c3c","c8ff5a")},{"Runner_Beetle_Sapphire",new("1c3c86","3a5670","121826","a8b4c4","58a4ff")},
        {"Runner_Beetle_Moth",new("b8a88e","6e5a48","2c2620","8a5a34","ffd890")},{"Runner_Beetle_Nightwing",new("1c1a22","3e2a5a","0e0c12","7a5aa8","a85cff")}
    };
    // Middle brightness of the four zones on each body, printed by ArtSource/zealots/zones.py and, for the Probes, by ArtSource/art-units/probe_kit.py.
    static readonly Dictionary<string,Vector4> middles=new(){{"Hunter_Harrow",new(.042f,.0452f,.0136f,.2517f)},{"Hunter_Anvil",new(.0399f,.045f,.0103f,.102f)},{"Hunter_Oni",new(.028f,.042f,.0182f,.036f)},
        {"Runner_Strider",new(.0772f,.0254f,.0192f,.0818f)},{"Runner_Orb",new(.022f,.1439f,.0176f,.0537f)},{"Runner_Beetle",new(.0412f,.0198f,.02f,.073f)}};
    /// <summary>How to paint this model, or null when it is no chroma or its zone map is not in this build.</summary>
    public static Dye Paint(string model)=>dyes.TryGetValue(Body(model),out var dye)&&Kit.Tex("Tex/"+Suit(model)+"_Zones")?dye:null;
    public static Vector4 Middle(string model)=>middles[Suit(model)];
    /// <summary>The colour a Zealot burns in without a glow of its own choice. Null is the usual fire.</summary>
    public static Color? Tone(string model)=>dyes.TryGetValue(Body(model),out var dye)?dye.glow:Suit(model) switch{"Hunter_Harrow"=>new Color(.20f,1,.58f),"Hunter_Oni"=>new Color(1,.15f,.07f),_=>null};
    /// <summary>The glow in the hangar's row that comes closest to what a look burns in by itself: "g.Blood" for the red ones.</summary>
    public static string Natural(string id){
        Color.RGBToHSV(Sample(id).glow,out float h,out float s,out _);string best="";float least=99;
        foreach(var r in Reward.Of(Reward.Kind.Glow)){
            Color.RGBToHSV(r.Tone,out float th,out float ts,out _);
            float turn=Mathf.Abs(h-th);turn=Mathf.Min(turn,1-turn);float far=turn*Mathf.Min(s,ts)*4+Mathf.Abs(s-ts);
            if(far<least){least=far;best=r.id;}
        }
        return best;
    }
    /// <summary>Two colours and a glow that stand for a look on its little sample.</summary>
    public static (Color main,Color second,Color glow) Sample(string id,bool hunter=true){
        if(string.IsNullOrEmpty(id))id=hunter?"h.":"r.";
        if(id.StartsWith("r.")&&dyes.TryGetValue("Runner_"+id.Substring(2),out var p))return(p.tones[0],p.tones[1],p.glow);
        if(dyes.TryGetValue("Hunter_"+id.Substring(2),out var d))return(d.tones[id.StartsWith("h.Oni")||id.StartsWith("h.Harrow")?1:0],id.StartsWith("h.Harrow")||id.StartsWith("h.Oni")?d.tones[2]:d.tones[1],d.glow);
        return id switch{
            "h.Harrow"=>(Hex("a8a494"),Hex("16201e"),Hex("34ff94")),"h.Anvil"=>(Hex("565a40"),Hex("4a4c50"),Hex("ff7a24")),"h.Oni"=>(Hex("7a1a18"),Hex("1c1b1e"),Hex("ff2c1c")),
            "h.Ash"=>(Hex("6a645d"),Hex("3d3935"),Hex("ff4a08")),"h.Frost"=>(Hex("8fa9bf"),Hex("2a6a9c"),Hex("1f9cff")),"h.Warlord"=>(Hex("7e1610"),Hex("3a3d42"),Hex("ff2a10")),"h.Phantom"=>(Hex("3a2f60"),Hex("5a1c9c"),Hex("8a2cff")),"h.Obsidian"=>(Hex("1e2c33"),Hex("0e6a34"),Hex("28ff5a")),"h.Eclipse"=>(Hex("1a1e36"),Hex("d0a848"),Hex("ffc24a")),"h.Sovereign"=>(Hex("c9983a"),Hex("6e0a1c"),Hex("ff9a10")),"h.Infinite"=>(Hex("e4ddd2"),Hex("b01868"),Hex("ff1f6b")),
            "r."=>(Hex("6a6c66"),Hex("1c4a54"),Hex("30c8e8")),"r.Strider"=>(Hex("77716a"),Hex("39434b"),Hex("ff9a30")),"r.Orb"=>(Hex("475360"),Hex("7d858b"),Hex("28b8ff")),"r.Beetle"=>(Hex("35494a"),Hex("7a5c2c"),Hex("38e0a8")),
            "r.Rust"=>(Hex("7a4426"),Hex("45544f"),Hex("ff8a24")),"r.Arctic"=>(Hex("aab3b7"),Hex("1f4560"),Hex("48bfff")),"r.Hazard"=>(Hex("b07e12"),Hex("26282b"),Hex("ff9a18")),"r.Nova"=>(Hex("3a3260"),Hex("7a2ca4"),Hex("ff48c8")),"r.Scout"=>(Hex("6d6647"),Hex("3d4a30"),Hex("58e860")),"r.Stealth"=>(Hex("30353e"),Hex("1a1d22"),Hex("7a4cff")),"r.Aegis"=>(Hex("324a66"),Hex("8b959b"),Hex("38b0ff")),"r.Paragon"=>(Hex("bdb6a4"),Hex("a8761f"),Hex("ffae30")),
            _=>(Hex("34363c"),Hex("5a1210"),Hex("ff3a1a"))};
    }
    public static string Model(bool hunter,string id){
        string plain=hunter?"Hunter":"Runner";
        if(string.IsNullOrEmpty(id)||id.Length<3)return plain;
        if(known.TryGetValue((hunter,id),out var model))return model;
        string name=plain+"_"+id.Substring(2);
        return known[(hunter,id)]=HuntArt.Exists(name)?name:Suit(name)!=name&&HuntArt.Exists(Suit(name))?Suit(name):plain;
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
        0=>Mathf.Clamp(level,1,Room),1=>Mathf.Clamp(points,0,Room),3=>Index(Reward.Kind.Glow,glow)|Index(Reward.Kind.Hunter,hunter)<<4,
        _=>Index(Reward.Kind.Runner,runner)|Index(Reward.Kind.Title,title)<<8|Index(Reward.Kind.Frame,frame)<<13|Index(Reward.Kind.Banner,banner)<<17};
    /// <summary>Takes one word in. False when it is not the expected part of a card.</summary>
    public bool Take(int i,int word){
        if((word&~Room)!=(Tag|i<<22))return false;
        int v=word&Room;
        if(i==0)level=Mathf.Max(1,v);
        else if(i==1)points=v;
        else if(i==3){glow=Id(Reward.Kind.Glow,v&15);hunter=Id(Reward.Kind.Hunter,v>>4&255);}
        else{runner=Id(Reward.Kind.Runner,v&255);title=Id(Reward.Kind.Title,v>>8&31);frame=Id(Reward.Kind.Frame,v>>13&15);banner=Id(Reward.Kind.Banner,v>>17&15);}
        return true;
    }
    /// <summary>A computer opponent close to the player, in a random skin.</summary>
    public static Card Rival(Profile p,System.Random dice){
        string Any(Reward.Kind kind){var all=Reward.Of(kind).FindAll(r=>r.Ready);int i=dice.Next(all.Count+1);return i==0?"":all[i-1].id;}
        return new Card{level=Mathf.Max(1,p.Level+dice.Next(-2,4)),points=Mathf.Max(0,p.points+dice.Next(-130,150)),runner=Any(Reward.Kind.Runner),hunter=Any(Reward.Kind.Hunter),title=Any(Reward.Kind.Title),frame=Any(Reward.Kind.Frame),banner=Any(Reward.Kind.Banner),glow=Any(Reward.Kind.Glow)};
    }
}
