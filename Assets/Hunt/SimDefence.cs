using UnityEngine;

// Damage to the runner's side, and mending it.
public partial class Duel {
    /// <summary>All damage to runner units and structures. Returns life and shield actually lost.</summary>
    public float HurtField(Unit victim,float damage,Unit attacker=null,bool spell=false){
        if(winner!=0||victim==null||victim.carrier!=null||victim==hunter||victim.hp<=0||damage<=0||Warded(victim)||victim==runner&&ride!=null)return 0;
        if(!spell&&victim.kind>=0)damage*=victim.sacred?.3f:Rules.Armour(victim.kind,victim.level);
        victim.lastHurt=time;
        float absorbed=Mathf.Min(victim.shield,damage),cut=Mathf.Min(victim.hp,damage-absorbed);
        victim.shield-=absorbed;
        victim.hp-=cut;
        if(victim.hp<.001f)victim.hp=0;
        raid=victim.p;lastHit=time;
        Raise(Fx.Hit,victim.p,victim,absorbed+cut,victim.kind,true,attacker?.p,attacker);
        if(time-raidCue>=3){raidCue=time;Raise(Fx.Raid,victim.p,victim,0,victim.kind,true);}
        if(victim.hp>0)return absorbed+cut;
        if(victim.kind>=0){
            Raise(Fx.Destroyed,victim.p,victim,victim.level,victim.kind,true,null,attacker);
            Remove(victim);
            if(victim.kind==0){
                fallen=victim.level;
                if(victim.level>1)DropPallet(victim.p,victim.level-1);
            }
            return absorbed+cut;
        }
        Raise(Fx.Killed,victim.p,victim,victim.level,victim.kind,true,null,attacker);
        if(victim==runner)Win(2);
        else if(victim.kind==Miner)KillWorker(victim);
        else{
            forces.Remove(victim);squad.Remove(victim);
            if(victim.kind==Transport)Disembark(victim,true);
            if(ride==victim){
                // The wreck throws its passenger out.
                int cell=Route.Cell(victim.p);
                if(!Open(cell)){int free=Landing(cell);if(free>=0)cell=free;}
                runner.p=Route.At(cell);ride=null;
            }
        }
        return absorbed+cut;
    }

    /// <summary>What the runner is repairing right now, null when nothing.</summary>
    public Unit mending;
    public bool autoRepair=true;
    const float MendReach=1.75f;
    Unit patient;
    bool bidden;
    /// <summary>Asked for by the player, not begun by itself.</summary>
    public bool Bidden=>bidden;
    float mendScan,mendCue,mended;
    static bool Damaged(Unit u)=>u!=null&&u.hp>0&&u.build<=0&&(u.hp<MaxLife(u)||u.shield<MaxShield(u));
    static bool Mendable(Unit u)=>u!=null&&u.kind!=Runner&&u.kind!=Hunter&&u.kind!=Miner;
    void StartMending(int cell){
        var target=Ally(cell);
        if(ride!=null||channel>0){Deny(6);return;}
        if(!Mendable(target)||!Damaged(target)){Deny(6,"Nothing to repair");return;}
        if(runner.action==6&&patient==target){runner.pending.Clear();bidden=true;return;}
        runner.pending.Clear();bidden=true;
        Tend(target);
    }
    void Tend(Unit target){
        patient=target;
        runner.action=6;runner.goal=Route.Cell(target.p);
        if(Near(runner.p,target,MendReach))runner.path.Clear();
        else runner.path=Route.Find(runner.p,runner.goal,blocks);
    }
    // Repairs are free. A full repair takes the structure's own repair time.
    // Stops the repair and keeps what was ordered after it.
    void Rest(){runner.path.Clear();runner.action=17;runner.goal=runner.target=-1;bidden=false;}
    void Mend(){
        mending=null;
        if(time-runner.lastHurt>=5)runner.hp=Mathf.Min(10,runner.hp+dt);
        if(runner.action!=6){
            patient=null;
            if(!autoRepair||channel>0||runner.pending.Count>0||runner.path.Count>0||runner.action!=0&&runner.action!=17)return;
            if((mendScan-=dt)>0)return;
            mendScan=.5f;
            Unit best=null;float near=25;
            void Weigh(Unit u){
                float far=(u.p-runner.p).sqrMagnitude;
                if(far>=near||!Damaged(u)||!Sight(runner.p,u.p,5))return;
                near=far;best=u;
            }
            foreach(var b in buildings.Values)Weigh(b);
            foreach(var u in forces)if(u.kind==Transport)Weigh(u);
            if(best==null)return;
            bidden=false;Tend(best);
            // Autocast never sends the runner on a detour around its own walls.
            Vector2 last=runner.p;
            float distance=0;
            foreach(int point in runner.path){
                var next=Waypoint(runner,point);
                distance+=Vector2.Distance(last,next);
                last=next;
            }
            if(distance>8){Halt(runner,17);return;}
        }
        if(!Damaged(patient)||patient.kind>=0&&!buildings.ContainsKey(Route.Cell(patient.p))){
            Rest();patient=null;return;
        }
        if(!Near(runner.p,patient,MendReach)){
            if(runner.path.Count==0){
                if((mendScan-=dt)>0)return;
                mendScan=.5f;Tend(patient);
                if(runner.path.Count==0)Rest();
            }
            return;
        }
        runner.path.Clear();
        mending=patient;
        float share=dt*(ninja?1.1f:1)*Rate(runner)/(patient.kind>=0?patient.sacred?6:Rules.RepairTime(patient.kind,patient.level):10);
        float before=patient.hp+patient.shield;
        patient.hp=Mathf.Min(MaxLife(patient),patient.hp+MaxLife(patient)*share);
        patient.shield=Mathf.Min(MaxShield(patient),patient.shield+MaxShield(patient)*share);
        mended+=patient.hp+patient.shield-before;
        if((mendCue-=dt)<=0||!Damaged(patient)){
            mendCue=1;
            Raise(Fx.Repaired,patient.p,patient,mended);mended=0;
        }
    }
}
