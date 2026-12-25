using System;
using System.Collections.Generic;

/// <summary>The hunter's shop catalogue. Ids are stable: an item is bought with op 384+id.</summary>
public static class Arsenal
{
    public enum Kind { Blade, Gloves, Armor, Amulet, Regen, Boots, Ring }
    public sealed class Item
    {
        public int id, tier;
        public Kind kind;
        public string name;
        // Exactly one of these is non-zero. Both sell back in full.
        public int minerals, gas;
        // Blade: damage. Gloves: attack speed multiplier. Armor: fraction of damage taken.
        // Amulet: life. Regen: life per second. Boots: speed bonus. Ring: sight bonus.
        public float power;
        public bool swift;      // Blade with x5 attack speed built in; overrides gloves
        public float sight, detect, scan, scanWait;
        public string effect;
        public string Price => gas > 0 ? gas + " gas" : minerals.ToString("N0") + " min";
        /// <summary>Copies add up. Otherwise only the best one held counts.</summary>
        public bool Stacks => kind == Kind.Blade || kind == Kind.Amulet || kind == Kind.Regen && tier < 12;
    }

    public const int Slots = 6;             // slot 0 only takes boots and rings
    public const int FinalBlade = 16;
    public const float BaseLife = 500, LifeCap = 471000, DamageCap = 262135, BasePeriod = 1.5f;
    static readonly int[] first = new int[8];
    public static readonly Item[] Items = Build();

    /// <summary>Item of a category by tier (1-based), or null.</summary>
    public static Item Get(Kind kind, int tier)
    {
        int i = first[(int)kind] + tier - 1;
        return tier >= 1 && i < Items.Length && Items[i].kind == kind ? Items[i] : null;
    }
    public static int Count(Kind kind)
    {
        int n = 0;
        foreach (var item in Items) if (item.kind == kind) n++;
        return n;
    }

    static string Short(float n) => n >= 1000000 ? (n/1000000).ToString("0.##")+"M" : n >= 10000 ? (n/1000).ToString("0.##")+"k" : n.ToString("0.##");

    static Item[] Build()
    {
        var all = new List<Item>();
        Item Add(Kind kind, string name, int minerals, int gas, float power, string effect)
        {
            int tier = 1;
            foreach (var other in all) if (other.kind == kind) tier++;
            var item = new Item { id=all.Count, tier=tier, kind=kind, name=name, minerals=minerals, gas=gas, power=power, effect=effect };
            all.Add(item);
            return item;
        }
        void Blade(string name, int minerals, int gas, int damage, bool swift=false) =>
            Add(Kind.Blade,name,minerals,gas,damage,"+"+Short(damage)+" damage"+(swift?". Attacks x5 faster":"")).swift = swift;
        Blade("Copper Blade",100,0,2); Blade("Iron Blade",200,0,4); Blade("Steel Blade",400,0,8);
        Blade("Silver Blade",800,0,16); Blade("Golden Blade",1600,0,32); Blade("Platinum Blade",3200,0,64);
        Blade("Mithril Blade",6400,0,128); Blade("Diamond Blade",12800,0,256);
        Blade("Pro Blade",25600,0,256,true); Blade("Energizer Blade",0,1,1280,true);
        Blade("Pulverizer Blade",0,2,2560,true); Blade("Atomizer Blade",0,8,5120,true);
        Blade("Elucidator Blade",0,32,20480,true); Blade("Ultimate Blade",0,96,40960,true);
        Blade("Plutonium Blade",0,160,61440,true); Blade("Radiant Blade",0,512,81920,true);
        Blade("Final Blade",0,1536,260000,true);
        all[FinalBlade].effect = "+260k damage. Each hit adds another 260k and half the target's life";

        string[] gloves = {"Cloth","Leather","Hide","Scale","Bone","Electronic","Mega","Super"};
        float[] haste = {1.2f,1.4f,1.8f,2,2.5f,3,4,5};
        for (int i=0; i<8; i++) Add(Kind.Gloves,gloves[i]+" Gloves",100<<i,0,haste[i],"Attacks x"+haste[i].ToString("0.#")+" faster");

        string[] armor = {"Wooden","Reinforced Wooden","Iron","Steel","Silver","Gold","Platinum","Titanium",
            "Chromite","Pyrite","Tungsten","Nanocrystalline","Uranium","Rubidium"};
        float[] taken = {.87f,.8f,.73f,.64f,.55f,.46f,.37f,.28f,.08f,.04f,.02f,.01f,.005f,.0024f};
        int[] armorGas = {1,2,8,32,128,256};
        for (int i=0; i<14; i++) Add(Kind.Armor,armor[i]+" Armor",i<8?100<<i:0,i<8?0:armorGas[i-8],taken[i],
            "Blocks "+((1-taken[i])*100).ToString("0.##")+"% of damage");

        string[] amulet = {"Zircon","Amethyst","Topaz","Spinel","Sapphire","Emerald","Ruby","Corundum","Titanium","Obsidian","Diamond"};
        float[] life = {250,500,1000,2000,4000,8000,16000,32000,160000,320000,471000};
        int[] amuletGas = {1,2,8};
        for (int i=0; i<11; i++) Add(Kind.Amulet,amulet[i]+" Amulet",i<8?100<<i:0,i<8?0:amuletGas[i-8],life[i],
            "+"+Short(life[i])+" life");

        string[] potion = {"Minor","Lesser","Common","Greater","Superior","Major","Ultra","Extreme","Mega","Eternal","Ultimate","Final"};
        float[] regen = {6,12,24,48,96,192,384,768,3840,7680,20480,61440};
        int[] regenGas = {1,2,8,256};
        for (int i=0; i<12; i++) Add(Kind.Regen,potion[i]+" Regeneration",i<8?100<<i:0,i<8?0:regenGas[i-8],regen[i],
            "+"+Short(regen[i])+" life per second");

        void Boots(string name, int minerals, int gas, float speed, float sight=0, float scan=0, float wait=0)
        {
            var item = Add(Kind.Boots,name,minerals,gas,speed,"+"+speed.ToString("0.##")+" speed"+
                (scan>0?", +"+sight.ToString("0.#")+" sight, detects within 5, second scan (radius "+scan+", "+wait+"s)":""));
            item.sight=sight; item.scan=scan; item.scanWait=wait; item.detect=scan>0?5:0;
        }
        Boots("Basic Boots 1",200,0,1); Boots("Basic Boots 4",1600,0,1.3007f);
        Boots("Advanced Boots 1",3200,0,1.3984f); Boots("Advanced Boots 2",6400,0,1.5f); Boots("Advanced Boots 3",12800,0,1.6015f);
        Boots("Magic Boots 1",0,1,1.6992f,3.5f,13,30); Boots("Magic Boots 2",0,2,1.8007f,7,14,30);
        Boots("Magic Boots 3",0,8,2,7,15,30); Boots("Magic Boots 4",0,32,2.1015f,7,16,30);
        Boots("Legendary Boots 1",0,128,2.1992f,7,18,25); Boots("Legendary Boots 2",0,256,2.3007f,7,21,20);
        Boots("Legendary Boots 3",0,512,2.3007f,7,23,17);

        int[] ringCost = {200,800,1600,3200,6400,12800};
        for (int i=0; i<6; i++)
        {
            var item = Add(Kind.Ring,"Ring of Sight "+(i+2),ringCost[i],0,i+2,"+"+(i+2)+" sight, detects within "+(i+3)+(i==5?", second scan":""));
            item.sight=i+2; item.detect=i+3;
            if (i==5) { item.scan=13; item.scanWait=30; }
        }
        for (int i=all.Count-1; i>=0; i--) first[(int)all[i].kind]=i;
        return all.ToArray();
    }
}
