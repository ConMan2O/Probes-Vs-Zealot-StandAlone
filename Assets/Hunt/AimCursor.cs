using UnityEngine;
using UnityEngine.InputSystem;
using System.Runtime.InteropServices;

public partial class Hunt {
    enum Aim { None, Blink, Blocked, Attack, Scan, Order, Build, Repair, Enter }
    readonly Texture2D[] pointers=new Texture2D[9];
    Aim pointer;
    // The OS pointer and the ground marker use the same target validity.
    Aim CurrentAim(){
        var mouse=Mouse.current;
        if(playing&&mode==0&&!menuOpen&&d.winner==0&&Application.isFocused&&Enters(under))return Aim.Enter;
        if(!playing||mode==0||menuOpen||d.winner!=0||!Application.isFocused||mouse==null||!Blinking&&!OverWorld(mouse.position.ReadValue()))return Aim.None;
        if(Duel.Planned(mode))return PlacementValid(Duel.PlanIndex(mode))?Aim.Build:Aim.Blocked;
        if(mode==173){
            var unit=selected==me?d.ride:selected;
            return unit!=null&&unit.skill<=0?Aim.Blink:Aim.Blocked;
        }
        if(mode is 70 or 71||mode==Duel.BootScan){
            if(Blinking)return Aim.Blink;
            if(CastNeed(mode,hover)!="")return Aim.Blocked;
            return red?Aim.Scan:mode==71&&d.secondary is 5 or 8?Aim.Blink:Aim.Order;
        }
        return mode switch{15=>Aim.Attack,6=>Aim.Repair,_=>Aim.Order};
    }
    bool PlacementValid(int id)=>d.Site(id,hover)&&d.ClearSite(id,hover,true)&&d.Requirement(id)==""&&!PlanTaken(id,hover,Shift);
    void SetAim(Aim next){
        if(next==pointer)return;
        pointer=next;
        if(next==Aim.None){Cursor.SetCursor(null,Vector2.zero,CursorMode.Auto);return;}
        int id=(int)next;
        // Over a vehicle the pointer keeps its shape and only turns yellow.
        if(next==Aim.Enter){
            if(!pointers[id])pointers[id]=YellowArrow();
            Cursor.SetCursor(pointers[id],arrowTip,CursorMode.Auto);return;
        }
        if(!pointers[id]){
            const int n=32;
            var texture=new Texture2D(n,n,TextureFormat.RGBA32,false){name="Aim "+next,filterMode=FilterMode.Point};
            var pixels=new Color32[n*n];
            Color32 tint=next is Aim.Attack or Aim.Blocked?new(255,91,70,255):
                next is Aim.Repair or Aim.Build?new(90,255,171,255):new(94,233,255,255);
            for(int y=0;y<n;y++)for(int x=0;x<n;x++){
                int a=Mathf.Abs(x-15),b=Mathf.Abs(y-15),hi=Mathf.Max(a,b),lo=Mathf.Min(a,b);
                float r=Mathf.Sqrt(a*a+b*b);
                bool mark=next switch{
                    Aim.Blink=>a+b is 10 or 11||a+b==15&&lo>=4,
                    Aim.Build=>hi is 10 or 11&&lo>=4,
                    Aim.Blocked=>hi<=7&&hi-lo<=1||r>=11&&r<13,
                    Aim.Repair=>hi<9&&lo<=2,
                    Aim.Scan=>r>=10&&r<12||r>=5&&r<6,
                    Aim.Attack=>r>=8&&r<10||lo<=1&&hi>=5&&hi<=13,
                    _=>lo==0&&hi>=4&&hi<=11
                };
                if(!mark&&hi>1)continue;
                int i=x+(31-y)*n;
                for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){
                    int edge=i+j*n+k;
                    if((uint)edge<pixels.Length&&pixels[edge].a==0)pixels[edge]=new Color32(0,9,17,235);
                }
                pixels[i]=hi<=1?new Color32(255,255,255,255):tint;
            }
            texture.SetPixels32(pixels);texture.Apply(false,false);pointers[id]=texture;
        }
        Cursor.SetCursor(pointers[id],new Vector2(15,15),CursorMode.Auto);
    }
    static Vector2 arrowTip;
    static readonly Color arrowTone=new(1,.84f,.34f);
    /// <summary>The player's own system arrow in yellow, so shape and size stay the same. A drawn arrow where that is not available.</summary>
    static Texture2D YellowArrow(){
        Texture2D t=null;
#if UNITY_STANDALONE_WIN||UNITY_EDITOR_WIN
        try{t=SystemArrow();}catch(System.Exception e){Debug.Log("Arrow: "+e.Message);}
#endif
        if(!t){
            // Classic arrow: 12 wide, 19 tall, tip at the upper left.
            string[] rows={"X","XX","X.X","X..X","X...X","X....X","X.....X","X......X","X.......X","X........X","X.........X","X......XXXXX","X...X..X","X..XX..X","X.X  X..X","XX   X..X","X     X..X","      X..X","       XX"};
            t=new Texture2D(32,32,TextureFormat.RGBA32,false);var px=new Color32[1024];
            for(int y=0;y<rows.Length;y++)for(int x=0;x<rows[y].Length;x++)if(rows[y][x]!=' ')px[x+32*(31-y)]=rows[y][x]=='X'?new Color32(0,0,0,255):arrowTone;
            t.SetPixels32(px);t.Apply(false);arrowTip=Vector2.zero;
        }
        t.name="Arrow";t.filterMode=FilterMode.Point;return t;
    }
#if UNITY_STANDALONE_WIN||UNITY_EDITOR_WIN
    [StructLayout(LayoutKind.Sequential)] struct IconInfo{public int icon,x,y;public System.IntPtr mask,color;}
    [StructLayout(LayoutKind.Sequential)] struct BitmapHead{public int size,width,height;public short planes,bits;public int compression,bytes,xp,yp,used,important;}
    [DllImport("user32.dll")] static extern System.IntPtr LoadCursor(System.IntPtr module,System.IntPtr name);
    [DllImport("user32.dll")] static extern bool GetIconInfo(System.IntPtr icon,out IconInfo info);
    [DllImport("user32.dll")] static extern System.IntPtr GetDC(System.IntPtr window);
    [DllImport("user32.dll")] static extern int ReleaseDC(System.IntPtr window,System.IntPtr dc);
    [DllImport("user32.dll")] static extern int GetSystemMetrics(int index);
    [DllImport("gdi32.dll")] static extern int GetDIBits(System.IntPtr dc,System.IntPtr bitmap,uint start,uint lines,byte[] bits,ref BitmapHead head,uint usage);
    [DllImport("gdi32.dll")] static extern bool DeleteObject(System.IntPtr item);
    static Texture2D SystemArrow(){
        if(!GetIconInfo(LoadCursor(System.IntPtr.Zero,(System.IntPtr)32512),out var info))return null;
        try{
            int n=GetSystemMetrics(13);
            if(info.color==System.IntPtr.Zero||n<16||n>128)return null;
            var head=new BitmapHead{size=40,width=n,height=n,planes=1,bits=32};var raw=new byte[n*n*4];
            var dc=GetDC(System.IntPtr.Zero);int got=GetDIBits(dc,info.color,0,(uint)n,raw,ref head,0);ReleaseDC(System.IntPtr.Zero,dc);
            if(got!=n)return null;
            var px=new Color32[n*n];int solid=0;
            for(int i=0;i<px.Length;i++){
                // Light parts take the tint, the dark outline stays dark.
                byte b=raw[4*i],g=raw[4*i+1],r=raw[4*i+2],a=raw[4*i+3];if(a>128)solid++;
                px[i]=new Color32((byte)(r*arrowTone.r),(byte)(g*arrowTone.g),(byte)(b*arrowTone.b),a);
            }
            if(solid<40||solid>n*n/2)return null;
            var t=new Texture2D(n,n,TextureFormat.RGBA32,false);t.SetPixels32(px);t.Apply(false);
            arrowTip=new Vector2(info.x,info.y);return t;
        }finally{if(info.color!=System.IntPtr.Zero)DeleteObject(info.color);if(info.mask!=System.IntPtr.Zero)DeleteObject(info.mask);}
    }
#endif
    static Vector3 ModelScale(int id){
        int w=Duel.Width(id);
        float baseSize=w*(Duel.Plans[id].kind==1?1f:.93f);
        return new Vector3(baseSize,Mathf.Sqrt(w),baseSize);
    }
}