using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>Every rebindable action of the game. Digits select groups and Esc always goes back, so both stay fixed.</summary>
public static class Keys {
    [Flags] public enum Mod { None=0,Shift=1,Ctrl=2,Alt=4 }
    /// <summary>Card keys work in a match and in the shop, Match keys only outside it, Shop keys only inside.</summary>
    public enum Where { Card,Match,Shop }
    public sealed class Act {
        public string id,group,name;public Where where;
        public Key key,first;public Mod mod,firstMod;
        /// <summary>Watched while it is down, so it takes no modifier.</summary>
        public bool hold;
        public bool Changed=>key!=first||mod!=firstMod;
        public string label;
    }
    public static readonly List<Act> All=new();
    static readonly Dictionary<string,Act> byId=new();
    /// <summary>Action ids of the fifteen command card places, row by row.</summary>
    public static readonly string[] Card=new string[15];
    /// <summary>Goes up with every change, so labels know when to refresh.</summary>
    public static int Version{get;private set;}
    /// <summary>Set while the options wait for a new key, so the press does nothing else.</summary>
    public static bool Quiet;
    const string Pref="Nightfall.Keys";

    static readonly Key[] grid={Key.Q,Key.W,Key.E,Key.R,Key.T,Key.A,Key.S,Key.D,Key.F,Key.G,Key.Z,Key.X,Key.C,Key.V,Key.B};
    static readonly Key[] mirror={Key.Y,Key.U,Key.I,Key.O,Key.P,Key.H,Key.J,Key.K,Key.L,Key.Semicolon,Key.N,Key.M,Key.Comma,Key.Period,Key.Slash};
    public static readonly string[] Presets={"Grid (default)","Right hand grid"};
    public static readonly string[] PresetNotes={"Orders on Q to T, A to G and Z to B, for the mouse in your right hand.","Orders on Y to P, H to ; and N to /, for the mouse in your left hand."};
    // What moves out of the way when the card sits on the right of the keyboard.
    static readonly (string id,Key key)[] mirrored={("board",Key.G),("follow",Key.F),("teleport",Key.B),("alert",Key.C),("shelf1",Key.LeftBracket),("shelf2",Key.Quote),
        ("blade",Key.Q),("armour",Key.W),("boots",Key.E),("gloves",Key.R),("gas1",Key.A),("gas10",Key.S),("sell",Key.D)};

    static Keys(){
        void Add(string id,string group,string name,Key key,Where where=Where.Match,bool hold=false){
            var a=new Act{id=id,group=group,name=name,key=key,first=key,where=where,hold=hold};All.Add(a);byId[id]=a;
        }
        for(int i=0;i<15;i++)Add(Card[i]="card"+i,"Command card","Row "+(i/5+1)+", place "+(i%5+1),grid[i],Where.Card);
        Add("hero","Units","Select your unit and go to it",Key.F1);
        Add("pick","Units","Select your unit",Key.Backquote);
        Add("center","Units","Centre on your unit",Key.Space,Where.Match,true);
        Add("board","Units","Board or leave a vehicle",Key.U);
        Add("mercs","Units","Select all mercenaries",Key.F2);
        Add("idle","Units","Next idle worker, with Ctrl all",Key.F3);
        Add("cycle","Units","Next kind in the selection",Key.Tab);
        Add("left","Camera","Move left",Key.LeftArrow,Where.Match,true);
        Add("right","Camera","Move right",Key.RightArrow,Where.Match,true);
        Add("up","Camera","Move up",Key.UpArrow,Where.Match,true);
        Add("down","Camera","Move down",Key.DownArrow,Where.Match,true);
        Add("follow","Camera","Follow your unit",Key.Y);
        Add("reset","Camera","Reset the view",Key.Home);
        Add("alert","Camera","Go to the last alert",Key.L);
        Add("depot","Camera","Go to the next Depot",Key.F4);
        for(int i=0;i<4;i++)Add("place"+(i+1),"Camera","Saved place "+(i+1),Key.F5+i);
        Add("pause","Interface","Menu",Key.F10);
        Add("hide","Interface","Hide the interface",Key.F11);
        Add("bars","Interface","Show life bars",Key.LeftAlt,Where.Match,true);
        Add("debug","Interface","Debug menu",Key.F9);
        Add("teleport","Interface","Debug teleport",Key.J);
        Add("shelf1","Shop","Shelf, row 1, place 6",Key.Y,Where.Shop);
        Add("shelf2","Shop","Shelf, row 2, place 6",Key.H,Where.Shop);
        Add("blade","Shop","Buy the next blade",Key.U,Where.Shop);
        Add("armour","Shop","Buy the next armour",Key.I,Where.Shop);
        Add("boots","Shop","Buy the next boots",Key.O,Where.Shop);
        Add("gloves","Shop","Buy the next gloves",Key.P,Where.Shop);
        Add("gas1","Shop","Buy 1 gas",Key.J,Where.Shop);
        Add("gas10","Shop","Buy 10 gas",Key.K,Where.Shop);
        Add("sell","Shop","Sell everything",Key.N,Where.Shop);
        Unpack(PlayerPrefs.GetString(Pref,""));
    }
    public static Act Get(string id)=>byId[id];
    /// <summary>Id of the shelf place in the shop window, six columns wide. The sixth column has keys of its own.</summary>
    public static string Shelf(int i)=>i%6<5?Card[i/6*5+i%6]:i<6?"shelf1":"shelf2";

    // ---- reading
    static bool IsAlt(Key k)=>k is Key.LeftAlt or Key.RightAlt;
    static bool Pressed(Keyboard k,Key key)=>key!=Key.None&&(IsAlt(key)?k.altKey.wasPressedThisFrame:k[key].wasPressedThisFrame);
    static Mod Now(Keyboard k)=>(k.shiftKey.isPressed?Mod.Shift:0)|(k.ctrlKey.isPressed?Mod.Ctrl:0)|(k.altKey.isPressed?Mod.Alt:0);
    /// <summary>Would this action answer while these modifiers are held? A plain key gives way to a combination on the same key.</summary>
    static bool Answers(Act a,Mod held){
        if(a.mod!=0)return (held&a.mod)==a.mod;
        if(held!=0)foreach(var b in All)if(b.key==a.key&&b.mod!=0&&(held&b.mod)==b.mod&&Meet(a,b))return false;
        return true;
    }
    public static bool Down(string id){
        var k=Keyboard.current;var a=byId[id];
        return k!=null&&!Quiet&&Pressed(k,a.key)&&Answers(a,Now(k));
    }
    public static bool Held(string id){
        var k=Keyboard.current;var key=byId[id].key;
        return k!=null&&!Quiet&&key!=Key.None&&(IsAlt(key)?k.altKey.isPressed:k[key].isPressed);
    }
    /// <summary>True when a letter is bound to nothing that works in a match.</summary>
    public static bool Free(Key key){foreach(var a in All)if(a.key==key&&a.mod==0&&a.where!=Where.Shop)return false;return true;}

    // ---- names
    public static string Name(string id){
        var a=byId[id];
        return a.label??=(a.mod.HasFlag(Mod.Ctrl)?"Ctrl+":"")+(a.mod.HasFlag(Mod.Shift)?"Shift+":"")+(a.mod.HasFlag(Mod.Alt)?"Alt+":"")+Name(a.key);
    }
    /// <summary>Key name of a command card place, 0 to 14.</summary>
    public static string Slot(int i)=>Name(Card[i]);
    static readonly Dictionary<Key,string> names=new(){{Key.None,""},{Key.Backquote,"`"},{Key.Quote,"'"},{Key.Semicolon,";"},{Key.Comma,","},{Key.Period,"."},{Key.Slash,"/"},{Key.Backslash,"\\"},
        {Key.LeftBracket,"["},{Key.RightBracket,"]"},{Key.Minus,"-"},{Key.Equals,"="},{Key.LeftArrow,"Left"},{Key.RightArrow,"Right"},{Key.UpArrow,"Up"},{Key.DownArrow,"Down"},
        {Key.LeftAlt,"Alt"},{Key.RightAlt,"Alt"},{Key.LeftShift,"Shift"},{Key.RightShift,"Shift"},{Key.LeftCtrl,"Ctrl"},{Key.RightCtrl,"Ctrl"},{Key.PageUp,"Page Up"},{Key.PageDown,"Page Down"},
        {Key.CapsLock,"Caps"},{Key.NumpadEnter,"Num Enter"},{Key.NumpadPlus,"Num +"},{Key.NumpadMinus,"Num -"},{Key.NumpadMultiply,"Num *"},{Key.NumpadDivide,"Num /"},{Key.NumpadPeriod,"Num ."}};
    public static string Name(Key key){
        // Letters and marks follow the layout of the keyboard, so an AZERTY board shows what is printed on it.
        bool typed=key>=Key.A&&key<=Key.Z||key>=Key.Backquote&&key<=Key.Equals;
        if(typed&&Keyboard.current!=null){
            string shown=Keyboard.current[key].displayName;
            if(!string.IsNullOrEmpty(shown)&&shown.Length==1&&shown[0]>' ')return shown.ToUpperInvariant();
        }
        if(names.TryGetValue(key,out var n))return n;
        string s=key.ToString();
        return s.StartsWith("Numpad")?"Num "+s.Substring(6):s;
    }

    // ---- changing
    /// <summary>Can both be meant by the same press?</summary>
    static bool Meet(Act a,Act b)=>a!=b&&(a.where==b.where||a.where==Where.Card||b.where==Where.Card);
    static Act Clash(Act a,Key key,Mod mod){
        foreach(var b in All)if(Meet(a,b)&&key!=Key.None&&b.mod==mod&&(b.key==key||IsAlt(b.key)&&IsAlt(key)))return b;
        return null;
    }
    /// <summary>Why this key cannot be used, or "".</summary>
    public static string Refuse(Act a,Key key,Mod mod){
        if(key is Key.Escape)return "Esc always goes back";
        if(key>=Key.Digit1&&key<=Key.Digit0)return "Digits are kept for groups";
        if(key is Key.LeftMeta or Key.RightMeta or Key.ContextMenu or Key.PrintScreen or Key.None||key>=Key.OEM1&&key<=Key.OEM5)return "This key belongs to the system";
        if(key is Key.LeftShift or Key.RightShift or Key.LeftCtrl or Key.RightCtrl)return "Shift and Ctrl queue orders and save groups";
        if(IsAlt(key)&&!a.hold)return "Alt alone only works for keys you hold";
        if(mod!=0&&(a.hold||a.where!=Where.Match||a.id.StartsWith("place")))return "Choose a single key here";
        return "";
    }
    /// <summary>Binds a key. Whoever had it takes the old one, or stays without a key when that fits nowhere. Returns the others that changed.</summary>
    public static List<Act> Bind(string id,Key key,Mod mod=0){
        var moved=new List<Act>();var a=byId[id];
        if(Refuse(a,key,mod)!=""||a.key==key&&a.mod==mod)return moved;
        var old=a.key;var oldMod=a.mod;
        for(Act b;(b=Clash(a,key,mod))!=null;moved.Add(b)){b.key=Key.None;b.mod=0;}
        a.key=key;a.mod=mod;
        foreach(var b in moved)if(old!=Key.None&&Refuse(b,old,oldMod)==""&&Clash(b,old,oldMod)==null){b.key=old;b.mod=oldMod;}
        Changed();return moved;
    }
    public static List<Act> Reset(string id){var a=byId[id];return Bind(id,a.first,a.firstMod);}
    /// <summary>0 is the grid of the original, 1 its mirror on the right of the keyboard.</summary>
    public static void Preset(int n){
        foreach(var a in All){a.key=a.first;a.mod=a.firstMod;}
        if(n==1){
            for(int i=0;i<15;i++)byId[Card[i]].key=mirror[i];
            foreach(var (id,key) in mirrored)byId[id].key=key;
        }
        Changed();
    }
    /// <summary>Which preset the current table equals, or -1.</summary>
    public static int Match(){
        bool plain=true,other=true;
        foreach(var a in All){
            var want=a.first;
            for(int i=0;i<15;i++)if(a.id==Card[i])want=mirror[i];
            foreach(var (id,key) in mirrored)if(a.id==id)want=key;
            if(a.Changed)plain=false;
            if(a.key!=want||a.mod!=a.firstMod)other=false;
        }
        return plain?0:other?1:-1;
    }
    static void Changed(){foreach(var a in All)a.label=null;Version++;}

    // ---- saving
    public static void Save(){PlayerPrefs.SetString(Pref,Pack());PlayerPrefs.Save();}
    /// <summary>Only what differs from the defaults: "hero=F6;alert=2+K".</summary>
    public static string Pack(){
        var s=new StringBuilder();
        foreach(var a in All)if(a.Changed){if(s.Length>0)s.Append(';');s.Append(a.id).Append('=');if(a.mod!=0)s.Append((int)a.mod).Append('+');s.Append(a.key);}
        return s.ToString();
    }
    public static void Unpack(string text){
        foreach(var a in All){a.key=a.first;a.mod=a.firstMod;}
        foreach(var part in (text??"").Split(';')){
            int e=part.IndexOf('=');if(e<1||!byId.TryGetValue(part.Substring(0,e),out var a))continue;
            string value=part.Substring(e+1);int plus=value.IndexOf('+');int mod=0;
            if(plus>0){if(!int.TryParse(value.Substring(0,plus),out mod))continue;value=value.Substring(plus+1);}
            if(!Enum.TryParse(value,out Key key)||key!=Key.None&&Refuse(a,key,(Mod)mod)!="")continue;
            a.key=key;a.mod=(Mod)mod;
        }
        // A damaged or outdated entry must never leave one key with two meanings.
        foreach(var a in All)for(Act b;a.key!=Key.None&&(b=Clash(a,a.key,a.mod))!=null;){var loser=a.Changed?b:a;loser.key=Key.None;loser.mod=0;}
        Changed();
    }

    /// <summary>Checks the table and its rules, then restores it. "" when all is well.</summary>
    public static string SelfTest(){
        string before=Pack(),bad="";
        void Check(string what,bool good){if(!good)bad+=what+"; ";}
        bool Clean(){foreach(var a in All)if(a.key!=Key.None&&Clash(a,a.key,a.mod)!=null)return false;return true;}
        Preset(0);
        Check("defaults do not clash",Clean());Check("defaults pack to nothing",Pack()==""&&Match()==0);
        for(int i=0;i<15;i++)Check("card "+i,byId[Card[i]].key==grid[i]);
        var other=Bind(Card[0],Key.F1);
        Check("a taken key is swapped",byId[Card[0]].key==Key.F1&&byId["hero"].key==Key.Q&&other.Count==1&&other[0].id=="hero");
        Bind("alert",Key.K,Mod.Ctrl);
        Check("combination next to a plain key",byId["alert"].mod==Mod.Ctrl&&byId["gas10"].key==Key.K);
        string saved=Pack();Preset(0);Unpack(saved);
        Check("save and load",Pack()==saved&&byId[Card[0]].key==Key.F1&&byId["hero"].key==Key.Q&&byId["alert"].key==Key.K&&byId["alert"].mod==Mod.Ctrl);
        Reset(Card[0]);Check("reset swaps back",byId[Card[0]].key==Key.Q&&byId["hero"].key==Key.F1);
        Preset(0);Bind(Card[1],Key.Y);
        Check("one key for the camera and the shop",byId["follow"].key==Key.W&&byId["shelf1"].key==Key.W&&Clean());
        Preset(0);Bind("gas10",Key.B);Check("shop takes a card key",byId["gas10"].key==Key.B&&byId[Card[14]].key==Key.K&&Clean());
        Preset(0);Bind("blade",Key.Q);Check("no key fits, so none",byId[Card[0]].key==Key.None&&Clean());
        Preset(0);Check("Esc stays",Refuse(byId["hero"],Key.Escape,0)!=""&&Bind("hero",Key.Escape).Count==0&&byId["hero"].key==Key.F1);
        Check("digits stay",Refuse(byId["hero"],Key.Digit4,0)!="");
        Preset(1);Check("mirrored preset is clean",Clean()&&Match()==1);
        Unpack("hero=Escape;card0=nothing;x=Q;alert=;pause=F1;card2=Digit1");Check("damaged text is survived",Clean()&&byId["hero"].key!=Key.Escape&&byId[Card[0]].key==Key.Q);
        Unpack(before);return bad;
    }
}
