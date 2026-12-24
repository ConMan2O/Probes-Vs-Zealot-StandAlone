using UnityEngine;

/// <summary>What just happened in the simulation. Presentation only: rules never read it.</summary>
public enum Fx : byte {
    None, Built, UpgradeStarted, UpgradeDone, UpgradeCancelled, Shot, Hit, Destroyed, Income,
    PickedUp, Ability, Raid, Warning, Spawned, Salvaged, Repaired, Hired, Killed, Purchased,
    Trade, Heal, Teleport, DropSpawned, Denied, Victory
}

public partial class Duel {
    public struct Event {
        public int serial;      // 0,1,2... over the whole match
        public float time;      // simulation time of the step that raised it
        public Fx type;
        public bool red;        // true: caused by / belongs to the hunter side
        public Vector2 p;       // where it happened (source of a shot)
        public Vector2 to;      // impact point / destination; equals p when unused
        public Unit unit;       // subject, may be null
        public Unit other;      // target or attacker, may be null
        public float value;     // damage, amount, tier: see SIM_API docs
        public int id;          // ability, plan, item or warning id
    }
    // Ring buffer with one cursor per reader, so view, vfx, audio and hud can all read it.
    const int FeedSize=2048;
    readonly Event[] feed=new Event[FeedSize];
    /// <summary>Number of events raised so far; also the serial of the next one.</summary>
    public int eventCount;
    public void Raise(Fx type,Vector2 p,Unit unit=null,float value=0,int id=0,bool red=false,Vector2? to=null,Unit other=null){
        feed[eventCount%FeedSize]=new Event{serial=eventCount,time=time,type=type,red=red,p=p,to=to??p,unit=unit,other=other,value=value,id=id};
        eventCount++;
    }
    /// <summary>Usage: while(duel.Next(ref cursor,out var e)){...}. Keep one int cursor per consumer, reset to 0 on a new Duel.</summary>
    public bool Next(ref int cursor,out Event e){
        if(cursor<eventCount-FeedSize)cursor=eventCount-FeedSize;
        if(cursor>=eventCount){e=default;return false;}
        e=feed[cursor++%FeedSize];
        return true;
    }
}
