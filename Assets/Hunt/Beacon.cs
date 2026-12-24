using System;
using System.Collections.Generic;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Threading.Tasks;

// Finds open matches on the local network. The Join page asks once a second, and a waiting host answers with its terms.
// Asking first means the answer passes the guest's firewall. Nothing but the terms and a random number is sent.
public sealed class Beacon:IDisposable {
    public sealed class Match { public int id,terms;public string address;public long seen; }
    public readonly List<Match> matches=new();
    const int Port=42771,Question=0x4e46513f,Answer=0x4e464121,Fresh=3600;
    static readonly int self=new Random().Next();
    readonly Socket socket;
    readonly Task<List<IPAddress>> targets;
    readonly byte[] buffer=new byte[64];
    readonly System.Diagnostics.Stopwatch clock=System.Diagnostics.Stopwatch.StartNew();
    readonly bool host;
    long asked=-9999;
    public bool Hosting=>host;
    public float Age=>clock.ElapsedMilliseconds*.001f;
    /// <summary>A private beacon stays on this computer. Tests use it.</summary>
    public Beacon(bool host,bool local=
#if NIGHTFALL_PAIR_TESTS
        true
#else
        false
#endif
    ){
        this.host=host;
        socket=new Socket(AddressFamily.InterNetwork,SocketType.Dgram,ProtocolType.Udp){Blocking=false,EnableBroadcast=true};
        try{
            if(host)socket.Bind(new IPEndPoint(local?IPAddress.Loopback:IPAddress.Any,Port));
            else{
                socket.Bind(new IPEndPoint(local?IPAddress.Loopback:IPAddress.Any,0));
                targets=local?Task.FromResult(new List<IPAddress>{IPAddress.Loopback}):Task.Run(Everyone);
            }
        }catch{socket.Close();throw;}
    }
    // One broadcast address for each connected network. The general one alone reaches only the first.
    static List<IPAddress> Everyone(){
        var all=new List<IPAddress>{IPAddress.Loopback,IPAddress.Broadcast};
        try{
            foreach(var card in NetworkInterface.GetAllNetworkInterfaces()){
                if(card.OperationalStatus!=OperationalStatus.Up||card.NetworkInterfaceType==NetworkInterfaceType.Loopback)continue;
                foreach(var a in card.GetIPProperties().UnicastAddresses){
                    if(a.Address.AddressFamily!=AddressFamily.InterNetwork)continue;
                    byte[] ip=a.Address.GetAddressBytes(),mask={255,255,255,0};
                    try{var m=a.IPv4Mask?.GetAddressBytes();if(m!=null&&m[0]!=0)mask=m;}catch(Exception){}
                    for(int i=0;i<4;i++)ip[i]|=(byte)~mask[i];
                    var to=new IPAddress(ip);if(!all.Contains(to))all.Add(to);
                }
            }
        }catch(Exception){}
        return all;
    }
    /// <summary>Call every frame. A host passes the terms of its match.</summary>
    public void Tick(int terms=0){
        long now=clock.ElapsedMilliseconds;
        if(!host&&now-asked>=1000&&targets.IsCompleted){
            asked=now;
            foreach(var to in targets.Result)Post(to,Port,Question,0,0);
        }
        for(int i=0;i<64;i++){
            EndPoint from=new IPEndPoint(IPAddress.Any,0);int size;
            try{
                if(socket.Available==0)break;
                size=socket.ReceiveFrom(buffer,ref from);
            }catch(SocketException){continue;}      // a closed port somewhere, or an oversized packet
            if(size!=12)continue;
            int kind=BitConverter.ToInt32(buffer,0);var who=(IPEndPoint)from;
            if(host){if(kind==Question)Post(who.Address,who.Port,Answer,self,terms);}
            else if(kind==Answer)Note(BitConverter.ToInt32(buffer,4),BitConverter.ToInt32(buffer,8),who.Address,now);
        }
        matches.RemoveAll(m=>now-m.seen>Fresh);
    }
    void Note(int id,int terms,IPAddress from,long now){
        var m=matches.Find(x=>x.id==id);string address=from.ToString();
        if(m==null){if(matches.Count<32)matches.Add(new Match{id=id,terms=terms,address=address,seen=now});return;}
        // A computer with several networks answers from each. Stay with one address while it works, but not with loopback.
        bool loop=IPAddress.IsLoopback(from),was=m.address.StartsWith("127.");
        if(address!=m.address&&(loop||!was)&&now-m.seen<2500)return;
        m.address=address;m.terms=terms;m.seen=now;
    }
    void Post(IPAddress to,int port,int kind,int id,int terms){
        var data=new byte[12];
        BitConverter.GetBytes(kind).CopyTo(data,0);BitConverter.GetBytes(id).CopyTo(data,4);BitConverter.GetBytes(terms).CopyTo(data,8);
        try{socket.SendTo(data,new IPEndPoint(to,port));}catch(SocketException){}      // a network that just went away
    }
    public void Dispose()=>socket.Close();
}
