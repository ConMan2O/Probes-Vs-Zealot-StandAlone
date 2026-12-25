using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>The player's career on this computer: one small JSON file, written whole or not at all, with a copy of the last good one.</summary>
[Serializable] public sealed class Profile {
    public const int Version=1;
    public int version=Version;
    public long experience;
    public int points,peak;
    /// <summary>Wins and losses, Probe first, Zealot second.</summary>
    public int[] wins=new int[2],losses=new int[2];
    public int streak,bestStreak;
    public double seconds;
    public string runnerSkin="",hunterSkin="",title="",frame="",banner="",glow="";
    /// <summary>Rewards already earned. Later changes to the list of rewards never take one back.</summary>
    public List<string> owned=new();
    /// <summary>Rewards the player has looked at.</summary>
    public List<string> seen=new();

    public int Level=>Ladder.Level(experience);
    public int Rank=>Ladder.Rank(points);
    public int Played=>wins[0]+wins[1]+losses[0]+losses[1];
    public bool Has(string id)=>owned.Contains(id);

    /// <summary>What a match changed, for the screen after it.</summary>
    public sealed class Gain { public bool counted,won;public string note="";public long from,to;public int pointsFrom,pointsTo,streak;public Ladder.Foe foe;public readonly List<Reward> rewards=new(); }
    /// <summary>Books one finished match. The caller makes sure that it happens once.</summary>
    public Gain Book(Ladder.Match m,bool hunter){
        var g=new Gain{from=experience,to=experience,pointsFrom=points,pointsTo=points,won=m.won,foe=m.foe,streak=streak};
        if(!Ladder.Counts(m)){g.note="Too short to count";return g;}
        int side=hunter?1:0;g.counted=true;
        if(m.won){wins[side]++;streak++;bestStreak=Math.Max(bestStreak,streak);}else{losses[side]++;streak=0;}
        m.streak=g.streak=streak;seconds+=m.seconds;
        int change=Ladder.Points(m,points);
        if(m.won&&change==0)g.note=(m.foe==Ladder.Foe.Easy?"Easy":"Normal")+" opponents lead up to "+Ladder.Name(Ladder.Roof(m.foe));
        experience+=Ladder.Experience(m);points=Mathf.Clamp(points+change,0,Ladder.TopPoints);peak=Math.Max(peak,points);
        g.to=experience;g.pointsTo=points;
        g.rewards.AddRange(Collect());return g;
    }
    /// <summary>Hands over everything that level and highest rank have earned. Returns what is new.</summary>
    public List<Reward> Collect(){
        var fresh=new List<Reward>();int level=Level,rank=Ladder.Rank(peak);
        foreach(var r in Reward.All)if((r.level>0?level>=r.level:rank>=r.rank)&&!owned.Contains(r.id)){owned.Add(r.id);if(r.Ready)fresh.Add(r);}
        return fresh;
    }
    /// <summary>Repairs anything a damaged or edited file could contain.</summary>
    Profile Sound(){
        static int[] Pair(int[] a)=>a!=null&&a.Length==2?new[]{Math.Max(0,a[0]),Math.Max(0,a[1])}:new int[2];
        experience=Math.Max(0,Math.Min(experience,Ladder.Start(Ladder.TopLevel)));points=Mathf.Clamp(points,0,Ladder.TopPoints);peak=Mathf.Clamp(Math.Max(peak,points),0,Ladder.TopPoints);
        wins=Pair(wins);losses=Pair(losses);streak=Math.Max(0,streak);bestStreak=Math.Max(streak,bestStreak);
        if(double.IsNaN(seconds)||seconds<0)seconds=0;
        owned??=new();seen??=new();runnerSkin??="";hunterSkin??="";title??="";frame??="";banner??="";glow??="";
        Collect();
        // Only things that are owned can be worn.
        if(!Has(runnerSkin))runnerSkin="";if(!Has(hunterSkin))hunterSkin="";if(!Has(title))title="";if(!Has(frame))frame="";if(!Has(banner))banner="";if(!Has(glow))glow="";
        return this;
    }

    // ---- the file
    static string folder;
    /// <summary>Where the career is kept. Test builds never see the real one.</summary>
    public static string Folder{
        get{
            if(folder!=null)return folder;
            folder=Application.persistentDataPath;
#if NIGHTFALL_PAIR_TESTS
            folder=Path.Combine(folder,"tests"+Environment.GetEnvironmentVariable("NF_PAIR")+Environment.GetEnvironmentVariable("NF_LANE")+(uint)Animator.StringToHash(Application.dataPath));
            if(Environment.GetEnvironmentVariable("NF_KEEP")!="1"&&Directory.Exists(folder))Directory.Delete(folder,true);
#endif
            return folder;
        }
        set{folder=value;mine=null;}
    }
    static string File1=>Path.Combine(Folder,"career.json");
    static string File2=>Path.Combine(Folder,"career.backup.json");
    static Profile mine;
    public static Profile Mine=>mine??=Load();
    static Profile Read(string path){
        try{
            if(!File.Exists(path))return null;
            string text=null;
            // Another program may hold the file for a moment. That is not damage.
            for(int i=0;text==null;i++)try{text=File.ReadAllText(path);}catch(IOException) when(i<5){System.Threading.Thread.Sleep(60);}
            if(!text.Contains("\"version\""))return null;
            var p=JsonUtility.FromJson<Profile>(text);
            return p==null||p.version<1?null:p.Sound();
        }catch(Exception){return null;}
    }
    /// <summary>Reads the file, or the copy when the file is damaged, or starts a new career.</summary>
    public static Profile Load(){
        var p=Read(File1);
        if(p==null){
            // A damaged file is put aside, never overwritten.
            try{if(File.Exists(File1)){string aside=Path.Combine(Folder,"career.damaged.json");File.Delete(aside);File.Move(File1,aside);}}catch(Exception){}
            p=Read(File2)??new Profile().Sound();
        }
        return mine=p;
    }
    public bool Save(){
        version=Math.Max(version,Version);
        try{
            Directory.CreateDirectory(Folder);string next=File1+".new";
            using(var s=new FileStream(next,FileMode.Create,FileAccess.Write))using(var w=new StreamWriter(s)){w.Write(JsonUtility.ToJson(this,true));w.Flush();s.Flush(true);}
            if(File.Exists(File1))File.Replace(next,File1,File2);else File.Move(next,File1);
            return true;
        }catch(Exception e){Debug.LogWarning("Career not saved: "+e.Message);return false;}
    }
    /// <summary>Changes the career as it stands on disk now, so a second window of the game never undoes the first.</summary>
    public static T Change<T>(Func<Profile,T> change){
        var last=mine;var p=Load();
        // Without a readable file the career in memory is the better one.
        if(last!=null&&last.experience>p.experience)mine=p=last;
        var r=change(p);p.Save();return r;
    }
}
