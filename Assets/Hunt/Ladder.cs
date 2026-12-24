using System;

/// <summary>Pure arithmetic of levels and ranks. No state, no saving, nothing here touches a match.
/// Level comes from experience and never drops. Rank comes from winning and losing. The two never mix.</summary>
public static class Ladder {
    // ---- level
    /// <summary>Experience from this level to the next: about one match at first, four from level 27 on.</summary>
    public static int Cost(int level)=>Math.Min(200+50*(Math.Max(1,level)-1),1500);
    const int SteadyLevel=27,SteadyCost=1500;
    /// <summary>Level, and how far into it, for any amount of experience.</summary>
    public static int Level(long xp,out int into){
        xp=Math.Max(0,xp);int level=1;
        while(level<SteadyLevel){int c=Cost(level);if(xp<c){into=(int)xp;return level;}xp-=c;level++;}
        long more=Math.Min(xp/SteadyCost,TopLevel-SteadyLevel);
        into=(int)Math.Min(SteadyCost-1,xp-more*SteadyCost);return level+(int)more;
    }
    public static int Level(long xp)=>Level(xp,out _);
    public const int TopLevel=999999;
    /// <summary>Experience at which a level begins.</summary>
    public static long Start(int level){
        long sum=0;int n=Math.Min(level,SteadyLevel);
        for(int i=1;i<n;i++)sum+=Cost(i);
        return sum+(long)Math.Max(0,level-SteadyLevel)*SteadyCost;
    }

    // ---- rank
    static readonly string[] names={"D-","D","D+","C-","C","C+","B-","B","B+","A-","A","A+"};
    public const int Step=100,StepS=12,TopPoints=100000000;
    /// <summary>0 is D-, 11 is A+, 12 is S, 13 is S1 and so on without end.</summary>
    public static int Rank(int points)=>Math.Max(0,points)/Step;
    public static int Into(int points)=>Math.Max(0,points)%Step;
    public static string Name(int rank)=>rank<StepS?names[Math.Max(0,rank)]:rank==StepS?"S":"S"+(rank-StepS);
    /// <summary>0 D, 1 C, 2 B, 3 A, 4 S.</summary>
    public static int Grade(int rank)=>Math.Min(4,Math.Max(0,rank)/3);
    /// <summary>-1 minus, 0 plain, 1 plus. S has numbers instead.</summary>
    public static int Mark(int rank)=>rank>=StepS?0:Math.Max(0,rank)%3-1;

    // ---- one match
    public enum Foe { Easy,Normal,Hard,Person }
    /// <summary>What a finished match was. Seconds are real ones, deeds the things done in it.</summary>
    public struct Match { public Foe foe;public bool won,left;public float seconds;public int deeds,streak; }
    /// <summary>Shorter matches count for nothing at all, for either side.</summary>
    public const float Shortest=60;
    public static bool Counts(in Match m)=>m.seconds>=Shortest;
    /// <summary>The highest rank a computer opponent can lift anyone to: easy C+, normal A+, hard has no roof.</summary>
    public static int Roof(Foe foe)=>foe==Foe.Easy?5:foe==Foe.Normal?11:int.MaxValue;
    public static int Experience(in Match m){
        if(!Counts(m))return 0;
        float time=Math.Min(m.seconds/60,25)*20,end=m.left?0:m.won?150:60,deeds=Math.Min(Math.Max(0,m.deeds),150);
        // Little happens in a minute, so the reward for the result grows over the first five.
        end*=Math.Min(1,m.seconds/300);
        float worth=m.foe switch{Foe.Easy=>.6f,Foe.Normal=>.8f,Foe.Hard=>1,_=>1.25f};
        return (int)Math.Round((time+end+deeds)*worth*(m.left?.5f:1));
    }
    /// <summary>Rank points won or lost. The streak counts wins in a row including this one.</summary>
    public static int Points(in Match m,int points){
        if(!Counts(m))return 0;
        int rank=Rank(points);
        if(m.won){
            if(rank>Roof(m.foe))return 0;
            int gain=m.foe switch{Foe.Easy=>8,Foe.Normal=>14,Foe.Hard=>20,_=>25};
            int run=Math.Min(5,Math.Max(0,m.streak-2))*(m.foe==Foe.Person?3:1);
            long roof=m.foe>=Foe.Hard?TopPoints:(Roof(m.foe)+1)*(long)Step-1;
            return (int)Math.Max(0,Math.Min(gain+run,roof-points));
        }
        int loss=m.foe switch{Foe.Easy=>16,Foe.Normal=>12,Foe.Hard=>10,_=>20};
        if(rank>=StepS)loss=(loss+1)/2;                     // S is lost slowly
        if(rank<3)loss=Math.Min((loss+3)/4,Into(points));   // a D rank is never taken away
        return -Math.Min(loss,Math.Max(0,points));
    }
}
