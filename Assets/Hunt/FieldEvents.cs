using System.Collections.Generic;
using UnityEngine;

public partial class Duel {
    // Time bands and capped per-tier contributions from TurretBuffTracker.
    // The Final Turret does not count.
    static readonly int[] contribution={1,1,2,3,4,5,6,7,8,9,25,50,75,0};
    static readonly int[] expiry={5,5,7,10,13,15};
    static readonly int[] bands={3,5,7,10,13,15,21};
    static readonly int[,] thresholds={
        {1,2,3,4,5,6,7,8},{2,3,5,7,9,11,13,16},{4,5,9,13,17,20,22,24},
        {6,7,13,19,25,31,37,40},{7,9,15,22,29,36,43,48},{8,9,17,25,33,41,49,56},
        {9,10,19,28,37,46,55,64},{11,12,23,34,45,56,67,72}
    };
    readonly int[] counts=new int[14];
    public int points,stacks,goal;
    /// <summary>Speed of the economy from turret stacks and the cloak field.</summary>
    public float GasMultiplier=>(1+.035f*stacks)*(ninja?1.1f:1);
    public void Score(){
        int band=0;
        while(band<bands.Length&&time>=60*bands[band])band++;
        System.Array.Clear(counts,0,counts.Length);
        points=0;
        foreach(var u in buildings.Values){
            if(u.kind!=2||u.build>0)continue;
            int i=u.level-1;
            if(i<expiry.Length&&time>=expiry[i]*60)continue;
            if(++counts[i]<=8)points+=contribution[i];
        }
        int before=stacks;
        stacks=0;
        while(stacks<8&&points>=thresholds[band,stacks])stacks++;
        goal=thresholds[band,7];
        if(stacks!=before)Warn(Alert.Stacks,runner.p,stacks);
    }

    public enum Alert { Released, ScoreTable, GoldOpen, PalletWorth, CloakOn, CloakOff, Doom, Stacks, SalvageAll, SupplyBlocked, Surge }
    public static readonly string[] Warnings={
        "The hunter is loose","Turret score table raised","Gold ground is open","",
        "Cloak field active","Cloak field lost","Doom comes to the hunter","Turret bonus changed","Salvaging the base","Supply blocked","The Generator is being upgraded"
    };
    void Warn(Alert id,Vector2 p,float value=0)=>Raise(Fx.Warning,p,null,value,(int)id);

    /// <summary>Centre of the 24 by 24 region around a point.</summary>
    public const float RegionSize=24;
    static Vector2 Region(Vector2 p)=>new((Mathf.Floor(p.x/RegionSize)+.5f)*RegionSize,(Mathf.Floor(p.y/RegionSize)+.5f)*RegionSize);
    /// <summary>Pallet left by a generator above tier 1, salvaged or destroyed. Only the hunter can collect it.</summary>
    public class Drop { public Vector2 p; public float until; public int value,level; }
    public readonly List<Drop> drops=new();
    static readonly int[] pallet={1000,6000,30000,120000,400000};
    public const float PalletLife=90;
    /// <summary>What the hunter gets for the pallet of a generator with this many milestones, 1-5.</summary>
    public static int PalletWorth(int milestones)=>pallet[milestones-1];
    public float lastHit=-99,lastPickup=-99;
    public int gained;
    public Vector2 raid;
    float raidCue=-99;
    void DropPallet(Vector2 p,int level){
        drops.Add(new Drop{p=p,until=time+PalletLife,level=level,value=pallet[level-1]});
        Raise(Fx.DropSpawned,p,null,PalletWorth(level),level);
    }
    bool Passed(float moment)=>time>=moment&&time-dt<moment;
    void FieldStep(){
        Score();
        if(ninja&&(points>0||!ninjaOn)){ninja=false;Warn(Alert.CloakOff,runner.p);}
        if(Passed(Rules.HeadStart))Warn(Alert.Released,spawn);
        foreach(int minute in bands)if(Passed(minute*60))Warn(Alert.ScoreTable,runner.p,goal);
        if(home==centers[3]&&Passed(GoldOpens))Warn(Alert.GoldOpen,runner.p);
        for(int i=drops.Count-1;i>=0;i--){
            var drop=drops[i];
            if(time>=drop.until){drops.RemoveAt(i);continue;}
            if(!active||Vector2.Distance(hunter.p,drop.p)>1)continue;
            gained=drop.value;lastPickup=time;
            HunterEarn(gained,0,drop.p);
            Raise(Fx.PickedUp,drop.p,hunter,gained,drop.level,true);
            drops.RemoveAt(i);
        }
    }
}
