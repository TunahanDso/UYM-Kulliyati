within ;
package UYMServoMultiPhysics
  // Educational, self-contained connectors, no MSL dependency.
  connector Pin
    Real v(unit="V");
    flow Real i(unit="A");
  end Pin;
  connector Flange
    Real phi(unit="rad");
    flow Real tau(unit="N.m");
  end Flange;
  connector HeatPort
    Real T(unit="K");
    flow Real Q_flow(unit="W");
  end HeatPort;

  model VoltageSource
    parameter Real V(unit="V")=4;
    Pin p,n;
  equation
    p.v-n.v=V;
    p.i+n.i=0;
  end VoltageSource;

  model Ground
    Pin p;
  equation
    p.v=0;
  end Ground;

  model Motor
    parameter Real L(unit="H")=0.02;
    parameter Real R0(unit="Ohm")=2;
    parameter Real alpha(unit="1/K")=0.0039;
    parameter Real Tref(unit="K")=298.15;
    parameter Real k(unit="N.m/A")=0.08;
    parameter Real J(unit="kg.m2")=0.02;
    parameter Real b(unit="N.m.s/rad")=0.04;
    Pin p,n;
    Flange shaft;
    HeatPort heat;
    Real i(unit="A",start=0,fixed=true);
    Real w(unit="rad/s",start=0,fixed=true);
    Real phi(unit="rad",start=0,fixed=true);
    Real R(unit="Ohm");
    Real loss(unit="W");
    Real H(unit="J");
  equation
    p.i=i;
    n.i=-i;
    R=R0*(1+alpha*(heat.T-Tref));
    assert(R>0,"Resistance outside positive model region");
    L*der(i)=p.v-n.v-R*i-k*w;
    der(phi)=w;
    shaft.phi=phi;
    J*der(w)=k*i-b*w+shaft.tau;
    loss=R*i*i+b*w*w;
    heat.Q_flow=-loss;
    H=0.5*L*i*i+0.5*J*w*w;
  end Motor;

  model ConstantLoad
    parameter Real tauLoad(unit="N.m")=0;
    Flange shaft;
  equation
    shaft.tau=tauLoad;
  end ConstantLoad;

  model ThermalMass
    parameter Real C(unit="J/K")=20;
    parameter Real T0(unit="K")=298.15;
    HeatPort port;
    Real T(unit="K",start=T0,fixed=true);
  equation
    port.T=T;
    C*der(T)=port.Q_flow;
  end ThermalMass;

  model ThermalConductor
    parameter Real Rth(unit="K/W")=4;
    HeatPort a,b;
    Real Q(unit="W");
  equation
    Q=(a.T-b.T)/Rth;
    a.Q_flow=Q;
    b.Q_flow=-Q;
  end ThermalConductor;

  model Ambient
    parameter Real Ta(unit="K")=298.15;
    HeatPort port;
  equation
    port.T=Ta;
  end Ambient;

  model ServoExperiment
    parameter Real alpha(unit="1/K")=0.0039;
    VoltageSource source;
    Ground ground;
    Motor motor(alpha=alpha);
    ConstantLoad load;
    ThermalMass mass;
    ThermalConductor conductor;
    Ambient ambient;
    Real Ein(unit="J",start=0,fixed=true);
    Real Eload(unit="J",start=0,fixed=true);
    Real Eout(unit="J",start=0,fixed=true);
    Real residual(unit="J");
  equation
    connect(source.p,motor.p);
    connect(source.n,motor.n);
    connect(source.n,ground.p);
    connect(motor.shaft,load.shaft);
    connect(motor.heat,mass.port);
    connect(mass.port,conductor.a);
    connect(conductor.b,ambient.port);
    der(Ein)=(motor.p.v-motor.n.v)*motor.i;
    der(Eload)=load.tauLoad*motor.w;
    der(Eout)=conductor.Q;
    residual=motor.H+mass.C*(mass.T-mass.T0)-Ein+Eload+Eout;
    annotation(experiment(StartTime=0,StopTime=20,Interval=0.01,Tolerance=1e-8));
  end ServoExperiment;

  model ConstantResistanceExperiment
    extends ServoExperiment(alpha=0);
  end ConstantResistanceExperiment;
end UYMServoMultiPhysics;
