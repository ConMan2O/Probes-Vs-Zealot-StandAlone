using UnityEngine;

// Construction pages: which blueprint sits on which slot.
public partial class Hunt {
    const int GoBack=2100,Blue=2200,OpenOp=2000;
    // Turrets and walls each keep a row, the same letters on every page.
    static readonly int[] BasicSlots={Blue,Blue+1,Blue+2,Blue+3,Blue+4, Blue+7,Blue+5,Blue+6,Blue+8,0, 0,OpenOp+(int)Page.Advanced,0,0,GoBack};
    static readonly int[] AdvancedSlots={Blue+17,Blue+18,Blue+19,Blue+20,Blue+21, Blue+11,Blue+12,Blue+13,Blue+14,Blue+15, OpenOp+(int)Page.Build,Blue+16,0,0,GoBack};
    int[] Slots=>page==Page.Advanced?AdvancedSlots:BasicSlots;
    void Blueprint(int id){
        string reason=d.Requirement(id);
        if(reason!=""){Refuse(reason);return;}
        if(!selection.Contains(me)&&Duel.Plans[id].kind!=9){selection.Clear();selection.Add(me);}
        boarding=null;page=Page.Main;dirty=true;mode=Duel.PlanBase+id;Sound.Mode();
    }
    static string PlanIcon(int id){
        var plan=Duel.Plans[id];
        string path=ModelIcon(PlanModel(id),plan.kind);
        // Tiers that share a model have a picture of their own.
        if(Kit.Tex(path+"_"+plan.tier))path+="_"+plan.tier;
        return path;
    }
    void PlanSlot(int slot,int id)=>
        Slot(slot,Blue+id,PlanIcon(id),d.Requirement(id),mode==Duel.PlanBase+id,"",Duel.Plans[id].tier>1||Duel.Plans[id].kind==9?Kit.Int(Duel.Grade(Duel.Plans[id].kind,Duel.Plans[id].tier)):"");
    void GridCard(){
        var slots=Slots;
        for(int i=0;i<Slotted;i++){
            int op=slots[i];if(op==0)continue;
            if(op>=Blue)PlanSlot(i,op-Blue);
            else Slot(i,op,PageIcon(op));
        }
    }
}
