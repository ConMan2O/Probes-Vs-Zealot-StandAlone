using System;
using System.Net;
using System.Net.Sockets;
using System.Threading.Tasks;

/// <summary>The other side closed the connection.</summary>
public sealed class PeerGone:System.IO.IOException {}

// The host clocks both simulations. Commands are fixed size, with no object deserialization.
public sealed class Link:IDisposable {
    TcpListener listener;
    TcpClient peer;
    Task pending;
    Task<TcpClient> incoming;
    NetworkStream stream;
#if NIGHTFALL_PAIR_TESTS
    // Several tests side by side: each pair of players talks on a port of its own.
    public static readonly int Port=42771+(int.TryParse(Environment.GetEnvironmentVariable("NF_LANE"),out int lane)?lane:0);
#else
    public const int Port=42771;
#endif
    public const int Life=1;
    public bool guest;
    public bool Connect(string address){
        guest=address!=null;
        if(guest){
            // "5" would count as 0.0.0.5.
            if(address.Split('.').Length!=4||!IPAddress.TryParse(address,out var ip))return false;
            peer=new TcpClient();
            pending=peer.ConnectAsync(ip,Port);
        }else{
            #if NIGHTFALL_PAIR_TESTS
            listener=new TcpListener(IPAddress.Loopback,Port);
#else
            listener=new TcpListener(IPAddress.Any,Port);
#endif
            listener.Start(1);
            pending=incoming=listener.AcceptTcpClientAsync();
        }
        return true;
    }
    public bool Ready(){
        if(stream!=null)return true;
        if(!pending.IsCompleted)return false;
        pending.GetAwaiter().GetResult();
        if(!guest){peer=incoming.Result;listener.Stop();}
        peer.NoDelay=true;
        peer.SendTimeout=500;
        stream=peer.GetStream();
        return true;
    }
    bool gone;
    /// <summary>Never throws. What the peer sent before it left is still read first.</summary>
    public void Send(int n){
        if(gone||stream==null)return;
        try{stream.Write(BitConverter.GetBytes(n),0,4);}catch(System.IO.IOException){gone=true;}
    }
    // A pulled cable or a sleeping computer never closes the connection. Both sides
    // therefore send something at least once a second and watch for silence.
    readonly System.Diagnostics.Stopwatch watch=System.Diagnostics.Stopwatch.StartNew();
    long heard,pulsed;
    /// <summary>Seconds since the peer was last heard.</summary>
    public float Silence=>(watch.ElapsedMilliseconds-heard)*.001f;
    /// <summary>Starts the count again, for a match that begins after a long wait on the invitation.</summary>
    public void Greet()=>heard=watch.ElapsedMilliseconds;
    /// <summary>A sign of life while nothing else is sent. The other side ignores its value.</summary>
    public void Pulse(){
        long now=watch.ElapsedMilliseconds;
        if(now-pulsed<1000)return;
        pulsed=now;Send(Life);
    }
    readonly byte[] frame=new byte[4];
    int pos;
#if NIGHTFALL_PAIR_TESTS
    // Model reliable in-order TCP delivery. Each message is a virtual segment.
    // A lost segment holds later messages until the simulated retry succeeds.
    readonly System.Collections.Generic.Queue<(double until,int value)> wire=new();
    readonly System.Diagnostics.Stopwatch clock=System.Diagnostics.Stopwatch.StartNew();
    [NonSerialized] public int lost,segments;
    [NonSerialized] public int latency,jitter,loss;
    Random rng;
    public void Impair(int rtt,int spread,int percent){
        latency=rtt/2;jitter=spread;loss=percent;rng=new Random(guest?811:913);
    }
#endif
    public bool Read(out int n){
#if NIGHTFALL_PAIR_TESTS
        if(rng!=null){
            double now=clock.Elapsed.TotalMilliseconds;
            while(wire.Count<4096&&Raw(out int packet)){
                segments++;
                double due=now+latency+rng.Next(-jitter,jitter+1);
                while(rng.Next(100)<loss){lost++;due+=Math.Max(120,2*latency);}
                wire.Enqueue((due,packet));
            }
            if(wire.Count>0&&wire.Peek().until<=now){n=wire.Dequeue().value;return true;}
            if(gone&&wire.Count==0)throw new PeerGone();
            n=0;return false;
        }
#endif
        return ReadSocket(out n);
    }
#if NIGHTFALL_PAIR_TESTS
    bool Raw(out int n){try{return ReadSocket(out n);}catch(PeerGone){gone=true;n=0;return false;}}
#endif
    bool ReadSocket(out int n){
        n=0;
        // A frame may arrive in fragments. Read a partial tail so a following
        // disconnect is visible even when fewer than four bytes arrived.
        while(pos<4){
            int count;
            try{
                if(!peer.Client.Poll(0,SelectMode.SelectRead)){if(gone)throw new PeerGone();return false;}
                count=stream.Read(frame,pos,4-pos);
            }catch(System.IO.IOException){throw new PeerGone();}
            catch(SocketException){throw new PeerGone();}
            if(count==0)throw new PeerGone();
            pos+=count;
        }
        pos=0;heard=watch.ElapsedMilliseconds;
        n=BitConverter.ToInt32(frame,0);
        return true;
    }
    public void Dispose(){
        // Whatever was sent last, such as conceding, still goes out.
        try{if(stream!=null)peer.Client.Shutdown(SocketShutdown.Send);}catch(Exception){}
        peer?.Close();listener?.Stop();
        if(peer==null&&incoming!=null&&incoming.Status==TaskStatus.RanToCompletion)incoming.Result.Close();
    }
}
