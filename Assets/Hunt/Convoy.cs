using UnityEngine;
public partial class Duel {
    public readonly bool trainMode;
    public int GasRate(int level)=>Rules.GeneratorIncome(level);
    public static int Capacity(int tier)=>tier==1?5:tier==2?10:16;
    public int SeatsUsed(Unit vehicle){
        int n=ride==vehicle?1:0;
        foreach(var w in workers)if(w.carrier==vehicle)n++;
        return n;
    }
    public bool Mining(Unit w)=>w.carrier==null&&!w.held;
    public Unit NearestVehicle(Vector2 p){
        Unit best=null;float distance=float.MaxValue;
        foreach(var v in forces)if(v.kind==Transport&&Sight(p,v.p,3)){
            float n=Vector2.Distance(p,v.p)+(SeatsUsed(v)>=Capacity(v.level)?4:0);
            if(n<distance){distance=n;best=v;}
        }
        return best;
    }
    Unit scout;
    bool CargoOrder(int op,int id,bool later){
        if(op==182){
            scout=workers.Find(w=>w.id==id&&w.carrier==null);
            return scout!=null;
        }
        if(op==183){
            var w=scout;scout=null;
            if(w==null||w.hp<=0||w.carrier!=null)return false;
            // A queued order waits for the one before it.
            if(later&&(w.path.Count>0||w.pending.Count>0)){if(w.pending.Count<32)w.pending.Enqueue((1,id));return true;}
            w.pending.Clear();Post(w,id);
            return true;
        }
        var v=Force(id);
        if(op==181){
            foreach(var w in workers)if(w.id==id&&w.carrier==null){
                var bus=NearestVehicle(w.p);
                if(bus==null){refusal="Move a transport within 3";return false;}
                if(SeatsUsed(bus)>=Capacity(bus.level)){refusal="Transport full";return false;}
                w.carrier=bus;w.p=bus.p;w.leap=false;w.path.Clear();w.held=false;w.screenUntil=0;
                jobs[w].vein=-1;return true;
            }
            return false;
        }
        if(op==180){
            foreach(var w in workers)if(w.id==id&&w.carrier==null){
                w.held=!w.held;Stay(w);w.pending.Clear();jobs[w].vein=-1;jobs[w].idle=0;
                return true;
            }
            return false;
        }
        if(v==null||v.kind!=Transport)return false;
        if(op==179)return Disembark(v,false);
        int free=Capacity(v.level)-SeatsUsed(v);
        if(free<=0){refusal="Transport full";return false;}
        int count=0;
        // Load cheap miners first. Never substitute an expensive miner for a screen.
        foreach(var w in workers){
            if(w.level!=1||w.carrier!=null||!Sight(v.p,w.p,5))continue;
            w.carrier=v;w.p=v.p;w.leap=false;w.path.Clear();w.held=false;w.screenUntil=0;
            jobs[w].vein=-1;
            if(++count>=Mathf.Min(5,free))break;
        }
        if(count==0)refusal="Bring Simple Miners within 5";
        return count>0;
    }
    /// <summary>One miner gets out beside its vehicle, and starts to work when minerals are right there.</summary>
    bool StepOut(int id){
        refusal="";
        var w=workers.Find(m=>m.id==id&&m.carrier!=null);
        if(w==null)return false;
        var v=w.carrier;
        PutDown(w,v,NearbyBank(DropCell(v),1)<0);
        Raise(Fx.Ability,w.p,w,0,176,false,w.p,v);
        return true;
    }
    /// <summary>Free ground right beside a vehicle, on the side of its rally point. The vehicle may be moving.</summary>
    int DropCell(Unit v){
        int here=Route.Cell(v.p),best=-1;float near=float.MaxValue;
        Vector2 aim=v.rally<0?v.p:Route.At(RallyGoal(v));
        foreach(int c in Spread(here,49)){
            Vector2 at=Route.At(c);float far=Vector2.Distance(at,v.p);
            if(!Open(c)||far<1.2f||far>3||!Route.Clear(v.p,at,false,blocks))continue;
            float score=v.rally<0?0:(at-aim).magnitude;
            if(score>=near)continue;
            bool taken=false;foreach(var m in workers)taken|=m.carrier==null&&Route.Cell(m.p)==c;
            if(taken)continue;
            near=score;best=c;
        }
        return best<0?here:best;
    }
    void PutDown(Unit w,Unit v,bool held){
        int c=DropCell(v);
        w.pending.Clear();w.carrier=null;w.screenUntil=0;w.path.Clear();w.p=Open(c)?Route.At(c):v.p;w.held=held;
        jobs[w].vein=-1;jobs[w].idle=0;
        if(v.rally>=0)March(w,v,w.id);
    }
    bool Disembark(Unit v,bool wreck){
        int count=0;
        foreach(var w in workers)if(w.carrier==v){
            // Wreck survivors stay between strikes. A deliberate drop spreads out and heads for the rally point.
            if(wreck){w.carrier=null;w.p=v.p;w.held=true;w.screenUntil=time+4;}
            else PutDown(w,v,true);
            count++;
        }
        if(count==0)refusal="No miners aboard";
        return count>0;
    }
    Unit Screen(float range){
        foreach(var w in workers)if(w.screenUntil>time&&w.hp>0&&Visible(w,true)&&!Warded(w)&&Sight(hunter.p,w.p,range))return w;
        return null;
    }
}