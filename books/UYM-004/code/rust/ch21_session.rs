#[derive(Clone,Copy,Debug,PartialEq,Eq)]
enum Mode { Boot, Ready, Active, Fault }
#[derive(Clone,Copy)]
struct State { mode:Mode, session:u32, entered:u32, cmd:u32, hb:u32, cs:u32, hs:u32, seen_c:bool, seen_h:bool }
struct Packet { session:u32, seq:u32, stamp:u32, ma:i32, heartbeat:bool }
impl State {
    fn boot()->Self { Self{mode:Mode::Boot,session:0,entered:0,cmd:0,hb:0,cs:0,hs:0,seen_c:false,seen_h:false} }
    fn fault(&mut self) { self.mode=Mode::Fault; self.seen_c=false;self.seen_h=false; }
    fn ready(&mut self,session:u32,compatible:bool) {
        if self.mode==Mode::Boot && compatible && session!=0 { *self=Self{mode:Mode::Ready,session,..Self::boot()}; }
    }
    fn arm(&mut self,now:u32,authorized:bool,local:bool) {
        if self.mode==Mode::Ready && authorized && local { self.mode=Mode::Active;self.entered=now; }
    }
    fn tick(&mut self,now:u32,local:bool)->bool {
        if self.mode!=Mode::Active {return false;}
        if !local || now.wrapping_sub(if self.seen_c {self.cmd} else {self.entered})>19900 ||
           now.wrapping_sub(if self.seen_h {self.hb} else {self.entered})>30000 {
            self.fault();return false;
        }
        self.seen_c&&self.seen_h
    }
    fn receive(&mut self,p:Packet,now:u32,local:bool)->bool {
        self.tick(now,local);
        if self.mode!=Mode::Active {return false;}
        if p.session!=self.session || p.seq!=if p.heartbeat {self.hs} else {self.cs} ||
           (!p.heartbeat && (!(-6000..=6000).contains(&p.ma)||now.wrapping_sub(p.stamp)>19900)) {
            self.fault();return false;
        }
        if p.heartbeat {self.hb=now;self.seen_h=true;self.hs=self.hs.wrapping_add(1);}
        else {self.cmd=p.stamp;self.seen_c=true;self.cs=self.cs.wrapping_add(1);}
        true
    }
    fn reset(&mut self,clear:bool,authorized:bool) {
        if self.mode==Mode::Fault&&clear&&authorized {*self=Self::boot();}
    }
}
fn packet(session:u32,seq:u32,stamp:u32,ma:i32,heartbeat:bool)->Packet {Packet{session,seq,stamp,ma,heartbeat}}
fn active(origin:u32)->State {
    let mut s=State::boot();s.ready(7,true);s.arm(origin,true,true);
    assert!(s.receive(packet(7,0,origin,1000,false),origin,true));
    assert!(s.receive(packet(7,0,origin,0,true),origin,true));s
}
#[test]
fn sweep() {
    let mut count=0;
    for origin in [0u32,1,999,100000,u32::MAX-200] {
        for age in 18900..=20900 {
            for local in [false,true] {
                let mut s=active(origin);
                let ok=s.tick(origin.wrapping_add(age),local);
                assert_eq!(ok,local&&age<=19900);
                assert_eq!(s.mode,if ok {Mode::Active} else {Mode::Fault});
                count+=1;
            }
        }
    }
    assert_eq!(count,20010);
}
#[test]
fn transitions() {
    let mut s=State::boot();s.ready(7,false);assert_eq!(s.mode,Mode::Boot);
    s.ready(7,true);s.arm(0,false,true);assert_eq!(s.mode,Mode::Ready);
    s.arm(0,true,true);assert!(!s.tick(0,true));assert_eq!(s.mode,Mode::Active);
    assert!(s.receive(packet(7,0,0,1000,false),0,true));assert!(!s.tick(0,true));
    assert!(s.receive(packet(7,0,0,0,true),0,true));assert!(s.tick(0,true));
    assert!(s.receive(packet(7,1,19000,0,true),19000,true));
    assert!(!s.tick(20000,true));assert_eq!(s.mode,Mode::Fault);
    assert!(!s.receive(packet(7,1,20001,0,false),20001,true));
    s.reset(true,false);assert_eq!(s.mode,Mode::Fault);s.reset(true,true);
    assert_eq!(s.mode,Mode::Boot);s.ready(8,true);s.arm(21000,true,true);
    assert!(!s.receive(packet(7,0,21000,0,false),21000,true));
    for (seq,ma,now) in [(0,0,1),(1,6001,1),(1,0,19901)] {
        let mut s=active(0);assert!(!s.receive(packet(7,seq,now,ma,false),now,true));assert_eq!(s.mode,Mode::Fault);
    }
    let mut s=active(0);
    for seq in 1..=3 {assert!(s.receive(packet(7,seq,seq*10000,0,false),seq*10000,true));}
    assert!(!s.tick(30001,true));assert_eq!(s.mode,Mode::Fault);
}
