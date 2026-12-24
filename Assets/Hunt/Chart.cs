using System.Collections.Generic;
using UnityEngine;

// The painted map: the ground of the arena seen from above with light and shadow, at the exact size of the screen, never a scaled picture.
// Used by the minimap and, baked, by the match setup thumbnails.
public static class Chart {
    static readonly Color brink=C("0b0d0c"),frame=C("55646a");
    static Color C(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c;}
    /// <summary>Draws the grid as it is: every deck, ramp and lane at its true width. Nothing is smoothed away, so nothing can go missing.</summary>
    public static Texture2D Draw(Rect sector,int w,int h){
        int x0=(int)sector.x-1,z0=(int)sector.y-1,nx=(int)sector.width+2,nz=(int)sector.height+2;
        var ground=new float[nx*nz];var free=new float[nx*nz];var steps=new float[3][];var ramp=new float[nx*nz];var tall=new float[nx*nz];var wall=new float[nx*nz];
        for(int k=0;k<3;k++)steps[k]=new float[nx*nz];
        for(int j=0;j<nz;j++)for(int i=0;i<nx;i++){
            // The rim of the picture repeats the outermost cells.
            int x=x0+Mathf.Clamp(i,1,nx-2),z=z0+Mathf.Clamp(j,1,nz-2),at=i+nx*j;
            // Rock is outside the game, a wall is part of its deck.
            bool rockCell=World.IsRock(x,z);wall[at]=World.IsWall(x,z)?1:0;
            ground[at]=World.Level(x,z)>0&&!rockCell?1:0;
            free[at]=World.Walkable(x,z)||wall[at]>0||rockCell?1:0;
            float y=Mathf.Max(0,World.Height(x+.5f,z+.5f));tall[at]=y;
            ramp[at]=World.Slope(x,z)!=Vector2Int.zero?1:0;
            // A ramp counts as the ground above from its middle on, so its two ends join the decks.
            for(int k=0;k<3;k++)steps[k][at]=y>2*k+1?1:0;
        }
        // Mineral fields block the way as well, but they have their own mark.
        foreach(var m in World.Minerals)for(int u=-1;u<=0;u++){
            int i=Mathf.FloorToInt(m.x)+u-x0,j=Mathf.FloorToInt(m.z)-z0;if(i>0&&j>0&&i<nx-1&&j<nz-1)free[i+nx*j]=1;
        }
        var paint=new Color[w*h];float grain=w/sector.width;
        float Read(float[] f,float x,float z){
            int i=Mathf.Clamp((int)x,0,nx-2),j=Mathf.Clamp((int)z,0,nz-2);float u=Mathf.Clamp01(x-i),v=Mathf.Clamp01(z-j);int a=i+nx*j;
            return Mathf.Lerp(Mathf.Lerp(f[a],f[a+1],u),Mathf.Lerp(f[a+nx],f[a+nx+1],u),v);
        }
        // Signed distance to the outline in pixels. The corners of the grid come out cut at 45 degrees, like the cliffs.
        float Side(float[] f,float x,float z){
            const float e=.35f;float dx=Read(f,x+e,z)-Read(f,x-e,z),dz=Read(f,x,z+e)-Read(f,x,z-e);
            float slope=Mathf.Sqrt(dx*dx+dz*dz)/(2*e),v=Read(f,x,z)-.5f;
            return slope<.05f?v*99:v/Mathf.Max(slope,.5f)*grain;
        }
        float line=Mathf.Clamp(grain*.3f,.55f,1.1f);
        // Every arena keeps the colours of its own ground, on the joined map each third its own.
        var tones=new Color[5,5];
        for(int k=0;k<5;k++){
            Color earth=Stage.Tone(k,1),deck=Stage.Tone(k,2);float g=earth.grayscale;
            earth=Color.LerpUnclamped(new Color(g,g,g),earth,1.45f)*1.12f;
            tones[k,0]=Stage.Tone(k,0)*1.5f;tones[k,1]=earth;tones[k,2]=deck*1.02f;tones[k,3]=deck*1.26f;tones[k,4]=deck*1.5f;
        }
        int Theme(float x,float z)=>z>=160?x<88?0:x<168?1:2:World.Arena==5?4:3;
        float Grain(float x,float z)=>(Mathf.PerlinNoise(x*.13f+7,z*.13f+3)-.5f)*.55f+(Mathf.PerlinNoise(x*.42f+31,z*.42f+17)-.5f)*.38f+(Mathf.PerlinNoise(x*1.25f+5,z*1.25f+71)-.5f)*.26f;
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            float x=(i+.5f)/grain+.5f,z=(j+.5f)*sector.height/h+.5f;
            float a=Side(steps[0],x,z),b=Side(steps[1],x,z),t=Side(steps[2],x,z);
            float wx=x+x0,wz=z+z0;int land=Theme(wx,wz);Color low=tones[land,1],mid=tones[land,2],high=tones[land,3],peak=tones[land,4],rock=tones[land,0];
            var c=Color.Lerp(Color.Lerp(Color.Lerp(low,mid,Mathf.Clamp01(a+.5f)),high,Mathf.Clamp01(b+.5f)),peak,Mathf.Clamp01(t+.5f));
            float way=Read(ramp,x,z),here=Read(tall,x,z);
            if(way>0){
                // Ramps are one clean, light gradient, so a way up is seen at once.
                float y=here/2;var slide=y<1?Color.Lerp(mid,high,y*.6f+.2f):y<2?Color.Lerp(high,peak,y-1):peak;
                c=Color.Lerp(c,Color.Lerp(slide,Color.white,.16f),Mathf.Clamp01(Side(ramp,x,z)+.5f));
            }
            // The stone itself: broad patches and fine grain.
            c*=1+Grain(wx,wz)*.62f;
            // Light from the upper left: the high side catches it, the ground behind a cliff lies in its shadow.
            float shade=0;for(int k=1;k<=4;k++)shade=Mathf.Max(shade,Mathf.Clamp01((Read(tall,x-.42f*k,z+.42f*k)-here)*.6f-.10f*k));
            if(way<.4f)c*=1-.55f*shade;
            float lift=Mathf.Clamp(here-Read(tall,x-.7f,z+.7f),0,2);if(way<.4f)c*=1+.16f*lift;
            // A dark line under each drop between two decks.
            float drop=Mathf.Min(Mathf.Abs(a+.5f),Mathf.Min(Mathf.Abs(b+.5f),Mathf.Abs(t+.5f)));
            if(way<.4f)c=Color.Lerp(c,brink,.70f*Mathf.Clamp01(line+.5f-drop));
            // Trees and rocks stand on blocked ground.
            c=Color.Lerp(c*.66f,c,Mathf.Clamp01(Side(free,x,z)+.5f));
            // Pits and rock are dark and rough.
            float o=Side(ground,x,z);
            c=Color.Lerp(rock*(1+Grain(wx*1.7f,wz*1.7f)*1.5f)*Mathf.Lerp(.62f,1,Mathf.Clamp01(1+o/(3.5f*grain))),c,Mathf.Clamp01(o+.5f));
            // One clean frame round the whole arena, with cut corners like the panel it sits in.
            float bx=Mathf.Min(i+.5f,w-i-.5f),by=Mathf.Min(j+.5f,h-j-.5f),rim2=Mathf.Min(Mathf.Min(bx,by),(bx+by-Mathf.Min(w,h)*.045f)*.7071f);
            c=Color.Lerp(c,frame,.6f*Mathf.Clamp01(1.6f*line+.5f-rim2));
            c=Color.Lerp(Color.clear,c,Mathf.Clamp01(rim2+.5f));float solid=Mathf.Clamp01(rim2+.5f);
            c.a=solid;paint[i+w*j]=c;
        }
        // Each field is one solid band. Crystals that stand next to each other are joined.
        var vein=new List<Vector3>();foreach(var m in World.Minerals)if(sector.Contains(new Vector2(m.x,m.z)))vein.Add(m);
        float thick=Mathf.Max(1.6f,grain*.74f),reach=2.7f*2.7f;
        void Band(Vector2 a,Vector2 b,Color tone,float thick){
            Vector2 A=new((a.x-sector.x)*grain,(a.y-sector.y)*h/sector.height),B=new((b.x-sector.x)*grain,(b.y-sector.y)*h/sector.height),run=B-A;float size=Mathf.Max(.0001f,run.sqrMagnitude),pad=thick+2;
            for(int v=Mathf.FloorToInt(Mathf.Min(A.y,B.y)-pad);v<=Mathf.Max(A.y,B.y)+pad;v++)for(int u=Mathf.FloorToInt(Mathf.Min(A.x,B.x)-pad);u<=Mathf.Max(A.x,B.x)+pad;u++){
                if(u<0||v<0||u>=w||v>=h)continue;
                var p=new Vector2(u+.5f,v+.5f)-A;p-=run*Mathf.Clamp01(Vector2.Dot(p,run)/size);float far=Mathf.Max(Mathf.Abs(p.x),Mathf.Abs(p.y)),cover=Mathf.Clamp01(thick+.5f-far);
                var to=paint[u+w*v];float a0=to.a;if(cover<=0||a0<=0)continue;to=Color.Lerp(to,tone,cover);to.a=a0;paint[u+w*v]=to;
            }
        }
        // Solid bright bars with square ends and a black edge, the clearest mark on the map.
        for(int pass=0;pass<2;pass++)for(int a=0;a<vein.Count;a++){
            var m=vein[a];float wide=pass==0?thick+Mathf.Max(1,grain*.34f):thick;var tone=pass==0?C("05090d"):m.y>.5f?C("f2bf3c"):C("78bdf5");Band(new(m.x,m.z),new(m.x,m.z),tone,wide);
            for(int b=a+1;b<vein.Count;b++)if((new Vector2(vein[b].x,vein[b].z)-new Vector2(m.x,m.z)).sqrMagnitude<reach&&vein[b].y>.5f==m.y>.5f)Band(new(m.x,m.z),new(vein[b].x,vein[b].z),tone,wide);
        }
        var image=new Texture2D(w,h,TextureFormat.RGBA32,false){filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,name="Chart"};
        image.SetPixels(paint);image.Apply(false);return image;
    }
}
