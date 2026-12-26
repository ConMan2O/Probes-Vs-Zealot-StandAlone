#if NIGHTFALL_PAIR_TESTS
using UnityEngine;
using System.Collections;

// Standalone loopback exercise for QA builds only. All commands enter through the player's outgoing queue.
public partial class Hunt {
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void RunPair(){
        string role=System.Environment.GetEnvironmentVariable("NF_PAIR");
        if(string.IsNullOrEmpty(role))return;
        AudioListener.volume=0;
        var h=Object.FindAnyObjectByType<Hunt>();
        h.StartCoroutine(h.Pair(role=="guest"));
    }
    bool legacyPlayback;
    int rampRound=-1,rampGap=-1;
    const int RampWall=20+238*256,RampGoal=21+242*256;
    void PrepareRamp(){
        if(rampGap<0)return;
        rampRound++;
        // Seed only the opening positions and economy. Both players then use
        // the regular command queue and the host clocks the match.
        d.autoRepair=false;d.rules.minerals=100;
        d.runner.p=new Vector2(21.5f,240.5f);
        var train=d.forces[0];train.level=3;train.hp=10000;
        train.p=rampRound==0?new Vector2(21,234):new Vector2(26,243);
        for(int i=0;i<801;i++)d.Step();
        if(rampRound==1)d.hunter.p=new Vector2(21,234);
        focus=new Vector2(21,238);
    }
    void RampOrders(ref int phase){
        if(phase==0){
            if(!red){
                if(rampGap>0)Issue(Duel.PlanBase+1,RampWall+(rampGap==2?1:0));
                if(rampGap==3)Issue(Duel.PlanBase+1+Duel.Queued,RampWall+2);
                Issue(1+Duel.Queued,26+243*256);
            }
            phase++;
        }
        if(phase==1&&steps>=50){
            if(!red&&rampRound==0){
                Issue(166);Issue(167,d.forces[0].id);Issue(168,RampGoal);
            }
            if(red&&rampRound==1)Issue(1,RampGoal);
            phase++;
        }
        if(phase==2&&steps>=215){
            if(!red)Issue(8);
            phase++;
        }
    }
    // A repeatable start-to-finish siege. Never seed positions, health or income.
    void SiegeOrders(ref int phase){
        if(red){
            if(phase==0){Issue(10);phase++;}
            if(d.active&&steps>=phase){
                // Auto-repair can draw the Probe away from the original target.
                if(d.Visible(d.runner,true))Issue(20,Route.Cell(d.runner.p));
                else Issue(1,21+242*256);
                phase=steps+30;
            }
        }else if(phase==0){Issue(1,21+241*256);phase++;}
        else if(phase==1&&d.runner.p.y>240){
            Issue(Duel.PlanBase+1,RampWall);
            Issue(Duel.PlanBase+1+Duel.Queued,RampWall+2);
            Issue(1+Duel.Queued,21+242*256);phase++;
        }else if(phase==2&&d.runner.p.y>242){Issue(Duel.PlanBase,18+242*256);phase++;}
    }
    void Audit(){
        if(rampGap>=0&&steps==160){
            var unit=rampRound==0?d.forces[0]:d.hunter;
            bool pass=(rampGap<2?unit.p.y>242:unit.p.y<=236.13f)&&d.buildings.Count==(rampGap==3?2:rampGap==0?0:1);
            bool hit=false;
            foreach(var wall in d.buildings.Values)hit|=wall.lastHurt>40;
            if(rampRound==1&&rampGap>=2)pass&=hit;
            Debug.Log($"RAMP gapCase={rampGap} round={rampRound} pos={unit.p} walls={d.buildings.Count} hit={hit} pass={pass}");
        }
        if(steps%20!=0)return;
        var s=new System.Text.StringBuilder();
        void Unit(Duel.Unit u){
            s.Append($" {u.id},{u.kind},{u.p.x:R},{u.p.y:R},{u.hp:R},{u.shield:R},{u.level},{u.action},{u.goal},{u.path.Count},{u.pending.Count},{u.skill:R},{u.carrier?.id},{u.reload:R},{u.build:R},{u.train:R},{u.queue.Count}");
        }
        Unit(d.runner);Unit(d.hunter);
        foreach(var b in d.buildings.Values)Unit(b);
        foreach(var w in d.workers)Unit(w);
        foreach(var v in d.forces)Unit(v);
        Debug.Log($"STATE {steps} {Digest()} {d.winner} {d.rules.minerals:R} {d.ore:R} {d.rules.credits:R} {d.scanTime:R} {d.ride?.id} {string.Join(",",d.rules.bag)}{s}");
    }
    IEnumerator Pair(bool guest){
        yield return null;
        Application.targetFrameRate=guest?37:59;
        QualitySettings.vSyncCount=0;
        var test=System.Environment.GetEnvironmentVariable("NF_CASE");
        // Two different careers, so every mix-up shows.
        if(guest)Fake(Ladder.Start(12)+40,710,"r.Arctic","h.Frost","t.Tracker");else Fake(Ladder.Start(31)+90,1450,"h.Sovereign","r.Nova","b.crown");
        bool wan=test!=null&&test.StartsWith("wan");
        bool harsh=wan&&test.Contains("bad");
        bool cancel=test=="cancel";
        bool leaver=test=="leave"&&guest||test=="hostleave"&&!guest;
        if(test!=null&&test.StartsWith("ramp"))rampGap=int.Parse(test.Substring(4));
        hostRed=test=="swap"||rampGap==1||rampGap==3;speed=2;arena=test=="swap"?3:test=="ctc"?5:0;
        if(wan){
            hostRed=harsh;
            // Run full matches with the live defaults. Only the scripted siege
            // needs Camping Trip's specific ramp coordinates and 2x timing.
            if(!test.Contains("Siege")){arena=5;speed=1;}
        }
        legacyPlayback=wan&&test.Contains("Legacy");
        Debug.Log($"PAIR {test} guest={guest} audio={AudioListener.volume}");
        if(guest)yield return new WaitForSecondsRealtime(1);
        if(test=="find"){
            // The guest knows no address. It opens the Join page and takes the first match in the list.
            if(!guest)Connect(false);
            else{
                ip="";Show(Form.Join);float give=Time.realtimeSinceStartup+10;
                while((beacon==null||beacon.matches.Count==0)&&Time.realtimeSinceStartup<give)yield return null;
                Debug.Log("FIND matches="+(beacon?.matches.Count??-1)+" after "+(beacon?.Age??-1).ToString("0.00")+"s");
                if(beacon==null||beacon.matches.Count==0){Application.Quit();yield break;}
                ip=beacon.matches[0].address;Join();
            }
        }else{ip="127.0.0.1";Connect(guest);} // Never reuse a saved multiplayer address in a loopback test.
        if(wan)link.Impair(harsh?180:80,harsh?40:15,harsh?5:1);
        float limit=Time.realtimeSinceStartup+18;
        while(!offered&&link!=null&&Time.realtimeSinceStartup<limit)yield return null;
        if(cancel){
            yield return new WaitForSecondsRealtime(guest?4:1);
            if(!guest)Exit();
            Debug.Log("CANCEL connected="+(link!=null)+" offered="+offered+" notice="+notice);
            Application.Quit();yield break;
        }
        if(test=="decline"){
            // The guest turns the first invitation down and accepts the second one. The host never touches a button.
            if(guest){
                Withdraw();Debug.Log("DECLINE page="+form+" link="+(link!=null));yield return new WaitForSecondsRealtime(1.5f);Connect(true);
                while(!offered&&link!=null&&Time.realtimeSinceStartup<limit)yield return null;
            }else{
                while(offered&&Time.realtimeSinceStartup<limit)yield return null;
                yield return null;Debug.Log("DECLINE host waits="+(link!=null)+" page="+form+" note="+waitNote);
            }
        }
        if(guest)accepted=true;
        int rounds=wan?1:2;
        for(int round=0;round<rounds;round++){
            limit=Time.realtimeSinceStartup+110; // setup and non-WAN exercises only
            while((!playing||d.winner!=0)&&link!=null&&Time.realtimeSinceStartup<limit)yield return null;
            beganAt=-500;if(rival is Card met)Debug.Log($"CAREER met level={met.level} points={met.points} {met.runner} {met.hunter} {met.title} {met.banner} words={greeted} models={HeroModel(false)},{HeroModel(true)}");
            Debug.Log($"ROUND {round} playing={playing} zealot={red} arena={arena} notice={notice}");
            bool injected=false;int next=0;bool trained=false,loaded=false,scanned=false;
            int depot=-1,phase=0;
            int seed=wan&&test.Contains("long")?3:1;
            var pilot=new Bot{level=red?2:seed==3?1:0,seed=seed+(red?1:0),send=Issue};
            int previousStep=0,burst=0,frames=0,pauses=0,jumps=0,walking=0,maxBuffer=0;
            long sumBuffer=0;
            int starved=0,streak=0,worst=0;
            float dryTime=0,longestDry=0;
            bool emptyLast=false;
            float maxJump=0;
            Vector2 prev=default;
            Duel.Unit watched=null;
            int spawn=Route.Cell(d.spawn);
            int goal=spawn-9*256;
            int free(int plan){
                for(int r=1;r<=4;r++)for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++){
                    int c=Route.Cell(me.p)+x+256*y;
                    if(d.CanPlace(plan,c))return c;
                }
                return -1;
            }
            bool slept=false;
            while(playing&&link!=null&&d.winner==0&&(wan||Time.realtimeSinceStartup<limit)){
                if(leaver&&steps>120){Exit();Debug.Log("LEFT");break;}
                if(guest&&!slept&&steps>120&&(test=="stall"||test=="dead")){slept=true;System.Threading.Thread.Sleep(test=="stall"?7000:25000);}
                if(!guest&&interrupted!=slept){slept=interrupted;Debug.Log("INTERRUPTED "+interrupted+" at "+steps);}
                if(wan){
                    var actor=d.active?d.hunter:d.ride??d.runner;
                    var point=Smooth(actor);
                    if(actor==watched&&actor.path.Count>0&&steps>20){
                        float moved=Vector2.Distance(prev,point);
                        walking++;
                        if(moved<.0001f)pauses++;
                        // Separate stops at a corner from waiting for the next network tick.
                        if(moved<.0001f&&emptyLast&&steps==previousStep){
                            starved++;streak++;worst=Mathf.Max(worst,streak);
                            dryTime+=Time.unscaledDeltaTime;longestDry=Mathf.Max(longestDry,dryTime);
                        }else{streak=0;dryTime=0;}
                        if(moved>.55f&&moved<3)jumps++;
                        if(moved<3)maxJump=Mathf.Max(maxJump,moved);
                    }
                    else{streak=0;dryTime=0;}
                    emptyLast=guest&&bufferedSteps==0&&elapsed>=Duel.dt;
                    maxBuffer=Mathf.Max(maxBuffer,bufferedSteps);sumBuffer+=bufferedSteps;
                    watched=actor;prev=point;frames++;burst=Mathf.Max(burst,steps-previousStep);previousStep=steps;
                }
                if(steps>=next){
                    next=steps+6;
                    if(wan&&test.Contains("Siege"))SiegeOrders(ref phase);
                    else if(wan)pilot.Think(d,red);
                    else if(rampGap>=0)RampOrders(ref phase);
                    else if(test=="drift"&&round==0){
                        if(guest&&!injected&&steps>70){d.forces[0].hp-=1;injected=true;}
                        if(steps>230&&!guest)Issue(8);
                    }else if(round==1){
                        if(test=="swap"){if(red&&steps<15)Issue(10);}
                        else if(steps>52&&guest)Issue(8);
                    }else if(red){
                        if(steps<12)Issue(10);
                        if(d.active){
                            if(!scanned){Issue(70,goal);scanned=true;}
                            Issue(15,goal);
                        }
                    }else{
                        var bus=d.forces.Find(v=>v.kind==Duel.Transport);
                        if(steps<12&&bus!=null){
                            Issue(175,bus.id);Issue(166);Issue(167,bus.id);
                            Issue(173,spawn-6*256);Issue(168,goal);Issue(168+Duel.Queued,goal+1);
                        }
                        if(steps>55&&d.ride!=null&&!loaded)Issue(176);
                        if(steps>65&&d.ride==null){
                            int c=free(d.buildings.Count==0?0:depot<0?4:2);
                            if(c>=0&&d.Count(0)==0&&d.buildings.Count==0)Issue(Duel.PlanBase,c);
                            if(d.Count(0)>0&&c>=0&&d.rules.minerals>=256&&depot<0){depot=c;Issue(Duel.PlanBase+4,c);}
                            if(d.Count(4)>0&&!trained&&d.rules.minerals>=512){Issue(82,depot);trained=true;}
                            if(d.workers.Count>0&&!loaded&&bus!=null){
                                Issue(178,bus.id);Issue(175,bus.id);loaded=true;
                            }
                            if(c>=0&&trained&&d.Count(2)<2&&d.rules.minerals>8)Issue(Duel.PlanBase+2,c);
                        }
                        if(steps>1450)Issue(8);
                    }
                }
                yield return null;
            }
            if(wan&&link!=null)Debug.Log($"WAN frames={frames} walking={walking} pauses={pauses} starved={starved} worst={worst} longestMs={longestDry*1000:F0} jumps={jumps} maxMove={maxJump:F3} burst={burst} meanBuffer={(float)sumBuffer/Mathf.Max(1,frames):F2} maxBuffer={maxBuffer} loss={link.lost}/{link.segments} rtt={link.latency*2} jitter={link.jitter}");
            Debug.Log($"RESULT {round} winner={d.winner} steps={steps} digest={Digest()} desync={desynced} buildings={d.buildings.Count} miners={d.workers.Count} audio={AudioListener.volume} notice={notice}");
            yield return null;yield return null;{var p=Profile.Mine;Debug.Log($"CAREER round={round} zealot={red} booked={counted} gain={gain?.counted} won={gain?.won} foe={gain?.foe} note={gain?.note} points={p.points} xp={p.experience} wins={p.wins[0]}/{p.wins[1]} losses={p.losses[0]}/{p.losses[1]}");}
            if(d.winner==0||link==null)break;
            if(round+1<rounds){
                while(endBox==null&&Time.realtimeSinceStartup<limit)yield return null;
                if(endBox==null)break;
                Rematch(test=="sides"&&guest);
            }
        }
        yield return new WaitForSecondsRealtime(.7f);Application.Quit();
    }
}
#endif
