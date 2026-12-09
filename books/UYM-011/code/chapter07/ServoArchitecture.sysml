package ServoArchitecture {
    private import ScalarValues::*;

    // SI numeric representation for this small example; units are documented.
    item def SpeedSample {
        attribute omegaRadPerSec : Real;
        attribute sourceTimeMs : Real;
        attribute valid : Boolean;
    }
    item def TorqueRequest {
        attribute torqueNm : Real;
    }
    port def SpeedOut {
        out sample : SpeedSample;
    }
    port def TorqueOut {
        out request : TorqueRequest;
    }
    part def Encoder {
        port speed : SpeedOut;
    }
    part def LocalController {
        port speed : ~SpeedOut;
        port torque : TorqueOut;
    }
    part def LocalPermit {
        port requested : ~TorqueOut;
        port permitted : TorqueOut;
    }
    part def Drive {
        port torque : ~TorqueOut;
    }
    part def ServoAxis {
        part encoder : Encoder;
        part controller : LocalController;
        part permit : LocalPermit;
        part drive : Drive;
        connect encoder.speed to controller.speed;
        connect controller.torque to permit.requested;
        connect permit.permitted to drive.torque;
        // Analysis results, not measured values.
        attribute predictedSpeedAtDeadlineRadPerSec : Real;
        attribute assumedNetTorqueNm : Real;
        attribute deadlineSec : Real;
    }
    requirement def SpeedAtDeadline {
        doc /* R-01: from rest, at constant net torque 0.1 Nm,
               reach at least 2 rad/s within 0.5 s.
               The numeric constraint below addresses the predicted
               speed at the deadline, not the full test procedure. */
        subject axis : ServoAxis;
        require constraint {
            axis.assumedNetTorqueNm == 0.1 and
            axis.deadlineSec == 0.5 and
            axis.predictedSpeedAtDeadlineRadPerSec >= 2.0
        }
    }
    requirement r01 : SpeedAtDeadline;
    part nominalAxis : ServoAxis {
        attribute :>> predictedSpeedAtDeadlineRadPerSec = 1.580301397;
        attribute :>> assumedNetTorqueNm = 0.1;
        attribute :>> deadlineSec = 0.5;
    }
    // Intentionally no satisfy assertion: the nominal prediction fails R-01.
    verification def SpeedDeadlineAnalysis {
        subject testAxis : ServoAxis;
        objective speedObjective {
            verify r01;
        }
        action establishInitialConditions;
        action calculateResponse;
        action recordVerdict;
        first establishInitialConditions then calculateResponse
            then recordVerdict;
    }
}
