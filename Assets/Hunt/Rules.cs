using System;

/// <summary>One duel's economy. Building levels start at one, gear starts unequipped.</summary>
public sealed partial class Rules
{
    public const float HeadStart = 40f, BurstTime = 40f, BurstBonus = 2f;
    public const float RunnerSpeed = 3f;
    public const int MaxLevel = 8;
    /// <summary>The runner's gas. Double: late incomes vanish in a float.</summary>
    public double minerals=30;

    public bool Spend(int cost)
    {
        if (cost < 0 || minerals < cost) return false;
        minerals -= cost;
        return true;
    }

    // Everything a structure of each tier has cost. Placing one directly charges
    // the total, an upgrade charges the difference to the tier below.
    static readonly int[][] gasTotal = {
        new[]{0,1500,11500,71500,371500,1871500},
        new[]{4,12,28,60,124,252,508,1020,2044,4092,8188,16380,32764,65532,131068,262140,524284,1524284},
        new[]{8,32,64,128,256,512,1024,2048,4096,8192,8192,8192,1008192,0},
        new[]{64,320,1344}
    };
    static readonly int[][] oreTotal = {
        new[]{0,30,180,1680,13680,263680},
        new[]{0,0,0,0,0,0,0,0,0,0,32,96,224,480,996,2016,4040,504040},
        new[]{0,0,0,0,0,0,16,48,112,240,10480,30960,780960,20000000},
        new[]{0,0,0}
    };
    static readonly int[] limits={6,18,13,3};
    /// <summary>Highest tier reachable by upgrading. The Final Turret (14) can only be placed directly.</summary>
    public static int Limit(int kind)=>kind>=0&&kind<4?limits[kind]:1;
    static int Table(int[][] table,int kind,int level)=>kind>=0&&kind<4&&level>=1&&level<=table[kind].Length?table[kind][level-1]:0;
    public static int TotalGas(int kind,int level)=>Table(gasTotal,kind,level);
    public static int TotalOre(int kind,int level)=>Table(oreTotal,kind,level);
    /// <summary>Gas to go from the previous tier to this one.</summary>
    public static int Cost(int kind,int level)=>level<1||level>Limit(kind)||kind<0||kind>3?int.MaxValue:TotalGas(kind,level)-TotalGas(kind,level-1);
    /// <summary>Minerals to go from the previous tier to this one.</summary>
    public static int OreCost(int kind,int level)=>level<1||level>Limit(kind)?0:TotalOre(kind,level)-TotalOre(kind,level-1);

    /// <summary>Seconds to reach this tier from the one below.</summary>
    public static float UpgradeTime(int kind,int level)=>kind switch{
        1=>level<=5?3:level<=10?4:level<=15?5:level==16?6:level==17?8:10,
        2=>4,
        3=>3,
        0=>generatorTime[level-1],
        _=>5
    };
    // The Generator is placed once and grows in five milestones. Its last tier matches the best mine.
    static readonly int[] generatorGas={32,128,512,2048,8192,32768},generatorLife={400,2500,15000,80000,300000,1000000};
    static readonly float[] generatorTime={5,10,15,20,30,40},generatorMend={10,12,15,20,25,30};
    public static int GeneratorIncome(int level)=>generatorGas[level-1];
    static readonly float[] wallMend={6,9,20,14,14,14,14,14,14,14,14,14,14,14,14,3,4,6};
    /// <summary>Seconds a runner needs to repair the structure from nothing.</summary>
    public static float RepairTime(int kind,int level)=>kind==1?wallMend[level-1]:kind==0?generatorMend[level-1]:10;

    static readonly float[] wallArmour={1,1,1,1,1,.98f,.96f,.94f,.98f,.9f,.88f,.86f,.84f,.8f,.8f,.5f,.4f,.25f};
    /// <summary>Fraction of damage that gets through.</summary>
    public static float Armour(int kind,int level)=>kind switch{
        1=>wallArmour[level-1],
        _=>1
    };
    public static int Shield(int tier)=>tier==17?277680:tier==18?500000:0;
    /// <summary>Shield points per second, starting five seconds after the last hit.</summary>
    public static int ShieldRegen(int tier)=>tier==17?25000:tier==18?50000:0;
    public static int Reach(int tier)=>tier switch{6 or 7 or 8 or 9=>7,10=>8,11=>9,12=>10,13=>11,_=>6};
    public static float Period(int tier)=>tier==14?.1f:tier==13?.2f:1;

    static readonly int[] wallLife={25,40,100,170,210,320,640,1280,2560,5120,10240,20480,40960,81920,163840,350000,400000,500000};
    public static int HP(int kind, int level)
    {
        switch (kind)
        {
            case 0: return generatorLife[level-1];
            case 1: return wallLife[level-1];
            case 2: return level==14?100000:Math.Min(40,10+10*level);
            default: throw new ArgumentOutOfRangeException(nameof(kind));
        }
    }

    /// <summary>Gas per second of an automated mine.</summary>
    public static int Income(int level) => 1 << (level - 1);
    /// <summary>Damage per shot, including the doubled output of the last two tiers. A Final Turret shot lands twenty impacts.</summary>
    public static int TowerDamage(int level) => level switch{9=>400,10=>700,11=>40960,12=>160000,13=>524270,14=>10485400,_=>1 << (level-1)};
}
