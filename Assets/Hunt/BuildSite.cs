using UnityEngine;

// The placement grid: one projected marking around the pointer. Every cell has a state and its ground height,
// so the lines lie on the deck and never climb a roof or a cliff. HuntDecal, shape Grid, draws it.
public partial class Hunt {
    const int SiteCells=32;const float SiteReach=10;
    enum Ground { None,Open,Taken,Good,Bad }
    Texture2D siteMap;readonly Vector2[] siteData=new Vector2[SiteCells*SiteCells];
    static readonly int siteTex=Shader.PropertyToID("_HuntSite"),siteAt=Shader.PropertyToID("_HuntSiteAt");
    static int small=-1;
    /// <summary>A blueprint of a single cell, used to ask about one cell at a time.</summary>
    static int Small{get{if(small<0)for(int i=0;i<Duel.Plans.Length&&small<0;i++)if(Duel.Width(i)==1)small=i;return small;}}
    /// <summary>At the edge of a base a blueprint slides in until it stands flush with the rim, so every spot inside takes a building.
    /// Minerals, other buildings and ground on another level are not dodged: there it stays where it is, in red.</summary>
    int Settle(int plan,int cell){
        int size=Duel.Width(plan);bool over=false;
        int Start(int c)=>Duel.Corner(c,size);
        for(int j=0;j<size;j++)for(int i=0;i<size;i++){
            int c=Start(cell)+i+256*j;if(c<0||c>=65536)return cell;
            if(d.FieldAt(c)>=0)return cell;
            over|=!World.Buildable(c&255,c>>8)||World.Level(c&255,c>>8)!=World.Level(cell&255,cell>>8);
        }
        if(!over)return cell;
        int reach=size/2+1,best=cell;float near=1e9f;
        for(int y=-reach;y<=reach;y++)for(int x=-reach;x<=reach;x++){
            int c=cell+x+256*y;float far=x*x+y*y;
            if(far>=near||c<0||c>=65536||World.Level(c&255,c>>8)!=World.Level(cell&255,cell>>8)||!d.Footprint(plan,c)||!d.ClearSite(plan,c,true))continue;
            near=far;best=c;
        }
        return best;
    }
    void DrawSite(int id,Vector2 p,bool ok){
        if(!siteMap)siteMap=new Texture2D(SiteCells,SiteCells,TextureFormat.RGFloat,false,true){filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp,name="Build site"};
        int size=Duel.Width(id),x0=Mathf.FloorToInt(p.x)-SiteCells/2,z0=Mathf.FloorToInt(p.y)-SiteCells/2;
        int left=Mathf.RoundToInt(p.x-size*.5f),low=Mathf.RoundToInt(p.y-size*.5f);bool blamed=false;
        for(int j=0;j<SiteCells;j++)for(int i=0;i<SiteCells;i++){
            int x=x0+i,z=z0+j;var state=Ground.None;float y=0;
            bool inside=x>=left&&x<left+size&&z>=low&&z<low+size;
            if(x>=0&&z>=0&&x<256&&z<256){
                y=World.Height(x+.5f,z+.5f);int cell=x+256*z;
                bool open=d.CanPlan(cell);
                if(inside){
                    // Only the cells in the way turn red.
                    bool bad=!open||Small>=0&&(!d.ClearSite(Small,cell,true)||PlanTaken(Small,cell,Shift));
                    state=bad?Ground.Bad:Ground.Good;blamed|=bad;
                }else if(open)state=Ground.Open;
                else if(World.Buildable(x,z))state=Ground.Taken;
            }else if(inside){state=Ground.Bad;blamed=true;}
            siteData[i+SiteCells*j]=new Vector2((int)state,y);
        }
        // Something other than the ground forbids it, such as a step in height or a missing requirement.
        if(!ok&&!blamed)for(int z=low;z<low+size;z++)for(int x=left;x<left+size;x++)siteData[x-x0+SiteCells*(z-z0)].x=(int)Ground.Bad;
        siteMap.SetPixelData(siteData,0);siteMap.Apply(false);
        Shader.SetGlobalTexture(siteTex,siteMap);Shader.SetGlobalVector(siteAt,new Vector4(x0,z0,size*.5f,SiteCells));
        fx.Draw(Vfx.Mark.Grid,Pos(p),Color.white,SiteReach,.05f,0,0,null,8);
    }
}
