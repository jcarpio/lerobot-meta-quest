"""One-shot, explicitly armed, base-only Quest trial. Defaults to no hardware."""
import argparse
from dataclasses import dataclass
from importlib.metadata import version
import math
from pathlib import Path
import runpy
import signal
import threading
import time

NAME = "shoulder_pan"
PORT = "/dev/cu.wchusbserial5C940866861"
INPUT_TIMEOUT = 0.30
TARGET_TIMEOUT = 0.30
ACTIVE_SECONDS = 15.0
SCALE = 0.05
SPAN_TICKS = 34  # Approximately 3 degrees commanded, not a physical hard stop.
SLEW_TICKS_PER_SECOND = 34.0
FOLLOWING_TICKS = 20
ENVELOPE_MARGIN = 12


@dataclass
class Gate:
    last_input: float = -math.inf
    last_target: float = -math.inf
    valid: bool = False
    held: bool = False
    released_seen: bool = False
    permit: bool = False
    permit_until: float = 0.0
    fault: str = ""
    target: float | None = None
    reference: float | None = None
    last_angle: float | None = None
    active_since: float | None = None
    previous_pose: tuple | None = None
    input_detail: str = "no XR callback processed"

    def disarm(self, reason):
        was_permitted = self.permit
        self.permit = False
        self.reference = None
        self.active_since = None
        self.target = None
        self.last_target = -math.inf
        self.last_angle = None
        self.released_seen = False
        self.fault = reason
        if was_permitted:
            print(f"DISARMED: {reason}. Type ARM BASE again after releasing both grips.", flush=True)

    def input(self, now, valid, held, pose=None):
        if self.permit and self.last_input != -math.inf and now-self.last_input > INPUT_TIMEOUT:
            self.disarm("XR message gap")
        if not valid:
            self.valid = False
            self.disarm("missing or invalid controller pose")
        elif self.permit and self.previous_pose is not None and pose is not None:
            distance = math.dist(pose[:3], self.previous_pose[:3])
            # Rotation matrix angular distance, using trace(R_previous.T R_current).
            trace = sum(a*b for a,b in zip(pose[3:], self.previous_pose[3:]))
            angle = math.acos(max(-1.0, min(1.0, (trace-1.0)/2.0)))
            if distance > 0.10 or angle > math.radians(45):
                self.disarm("controller pose jump")
        self.last_input, self.valid, self.held = now, valid, held
        self.previous_pose = pose if valid else None
        if valid and not held:
            if self.permit and self.reference is not None:
                self.disarm("grip released")
            self.released_seen = True
        elif not held and self.reference is not None:
            self.disarm("grip released")

    def arm(self, now):
        if not self.valid or now-self.last_input > INPUT_TIMEOUT or self.held or not self.released_seen:
            return False
        self.permit, self.permit_until = True, now + 30.0
        self.reference, self.target = None, None
        self.last_target, self.last_angle = -math.inf, None
        self.active_since, self.fault = None, ""
        return True

    def command(self, now, value):
        if not self.permit:
            return
        if not math.isfinite(value) or not -1.91986 <= value <= 1.91986:
            self.disarm("invalid or out-of-URDF base angle")
            return
        if not self.valid or not self.held or now-self.last_input > INPUT_TIMEOUT:
            self.disarm("command without fresh held controls")
            return
        if self.last_angle is not None and abs(value-self.last_angle) > math.radians(15):
            self.disarm("virtual base target jump")
            return
        if self.reference is None:
            self.reference, self.active_since = value, now
        delta_ticks = (value-self.reference)*SCALE*4096/(2*math.pi)
        if abs(delta_ticks) > SPAN_TICKS:
            self.disarm("relative request exceeds +/-3-degree trial envelope")
            return
        self.last_angle, self.target, self.last_target = value, delta_ticks, now

    def ready(self, now):
        if not self.permit:
            return False
        if now > self.permit_until:
            self.disarm("arming permission expired")
        elif now-self.last_input > INPUT_TIMEOUT:
            self.disarm("XR input stale")
        elif self.reference is not None and now-self.last_target > TARGET_TIMEOUT:
            self.disarm("IK target stale")
        elif self.active_since is not None and now-self.active_since > ACTIVE_SECONDS:
            self.disarm("15-second trial complete")
        return self.permit and self.valid and self.held and self.target is not None


def follow_step(start, previous, actual, delta, dt, low, high):
    """Pure constraints used before every hardware goal write."""
    if not all(math.isfinite(v) for v in (start, previous, actual, delta, dt, low, high)):
        raise RuntimeError("Non-finite control value")
    if abs(delta) > SPAN_TICKS or not low+100 <= start <= high-100:
        raise RuntimeError("Invalid envelope or initial position")
    if abs(actual-start) > SPAN_TICKS+ENVELOPE_MARGIN:
        raise RuntimeError("Measured base position outside monitored envelope")
    if abs(actual-previous) > FOLLOWING_TICKS:
        raise RuntimeError("Excessive following error")
    desired = start+delta
    maximum_step = SLEW_TICKS_PER_SECOND*max(0.0, min(dt, 0.05))
    next_goal = previous+max(-maximum_step, min(maximum_step, desired-previous))
    if not low+100 <= next_goal <= high-100 or abs(next_goal-start) > SPAN_TICKS+1e-8:
        raise RuntimeError("Goal outside permitted envelope")
    return next_goal


class BaseHardware:
    """Used by a single worker thread. Every write is explicitly scoped to ID 1."""
    def __init__(self, port):
        if version("lerobot") != "0.7.1" or version("rustypot") != "1.16.0":
            raise RuntimeError("Requires lerobot 0.7.1 and rustypot 1.16.0")
        from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig
        robot = SO101Follower(SO101FollowerConfig(port=port, id="jose_so101_follower"))
        self.robot = robot  # Keep the owner alive: its destructor can close the bus.
        self.bus = robot.bus
        self.bus.connect(handshake=False)
        self.start = self.last_goal = None
        self.engaged = False
        try:
            for motor in self.bus.motors:
                if self.bus.read("Torque_Enable", motor, normalize=False) != 0:
                    raise RuntimeError(f"{motor} has torque on; refusing startup")
            self.verify()
        except BaseException:
            self.bus.disconnect(disable_torque=False)
            raise

    def read(self, register):
        return int(self.bus.read(register, NAME, normalize=False))

    def verify(self):
        for register, expected in {"Operating_Mode":0,"Torque_Enable":0,"Torque_Limit":100,"Goal_Velocity":30}.items():
            if self.read(register) != expected:
                raise RuntimeError(f"Base {register} differs from required {expected}")

    def engage(self):
        self.verify()
        failures = self.bus._connected_bus.reset_turn_count([1], retries=0)
        if failures:
            raise RuntimeError(f"Turn-count reset failed: {failures}")
        self.low, self.high = self.read("Min_Position_Limit"), self.read("Max_Position_Limit")
        if (self.low,self.high) != (729,3450):
            raise RuntimeError("Base limits differ from the recorded calibration")
        self.start = self.read("Present_Position")
        follow_step(self.start,self.start,self.start,0,0,self.low,self.high)
        self.last_goal = float(self.start)
        # Goal writes may themselves activate torque; the worker checks feedback immediately.
        self.engaged = True
        self.bus.write("Goal_Position", NAME, self.start, normalize=False)
        self.check()
        self.bus.enable_torque(NAME)
        self.check()
        print(f"BASE ENGAGED at {self.start}; commanded span +/-{SPAN_TICKS} ticks", flush=True)

    def check(self):
        actual = self.read("Present_Position")
        follow_step(self.start,self.last_goal,actual,0,0,self.low,self.high)
        return actual

    def move(self, delta, dt):
        actual = self.read("Present_Position")
        goal = follow_step(self.start,self.last_goal,actual,delta,dt,self.low,self.high)
        if round(goal) != round(self.last_goal):
            self.bus.write("Goal_Position", NAME, round(goal), normalize=False)
        self.last_goal = goal
        return actual, round(goal)

    def off(self):
        if self.engaged:
            self.bus.disable_torque(NAME, num_retry=2)
            self.engaged = False
            print("Base torque OFF", flush=True)

    def close(self):
        try:
            self.off()
        finally:
            self.bus.disconnect(disable_torque=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hardware",action="store_true",help="Allow explicitly armed ID-1-only trial")
    parser.add_argument("--port",default=PORT)
    args=parser.parse_args()
    if version("teleop-xr") != "1.3.5":
        raise SystemExit("Requires teleop-xr 1.3.5")
    scene=Path(__file__).resolve().parent.parent/'so101_cube.py'
    if not scene.is_file() or not scene.with_suffix('.js').is_file():
        raise SystemExit("Place quest-base inside the existing so101-cube-v2 folder")
    from teleop_xr import Teleop
    from teleop_xr.messages import XRState
    from teleop_xr.ik.controller import IKController, ControlMode
    gate=Gate()
    lock=threading.RLock()
    stop=threading.Event()
    controller_holder=[None]
    original_init=IKController.__init__
    original_step=IKController.step
    original_reset=IKController.reset
    original_subscribe=Teleop.subscribe

    def init(controller,*a,**kw):
        original_init(controller,*a,**kw)
        controller_holder[0]=controller

    def reset(controller,*a,**kw):
        with lock:
            gate.disarm("controller reset")
        return original_reset(controller,*a,**kw)

    def subscribe(teleop,callback,*a,**kw):
        def observed(pose,message):
            now=time.monotonic()
            try:
                state=XRState.model_validate(message.get('data',message))
                controller=controller_holder[0]
                if controller is None:
                    raise RuntimeError("controller not initialized")
                poses=controller._get_device_poses(state)
                valid='right' in poses and controller.get_mode()==ControlMode.TELEOP
                held=bool(controller._check_deadman(state))
                data=None
                if valid:
                    p=poses['right']
                    xyz=tuple(float(v) for v in p.translation())
                    matrix=p.rotation().as_matrix()
                    rotation=tuple(float(matrix[i,j]) for i in range(3) for j in range(3))
                    data=xyz+rotation
                    valid=all(math.isfinite(v) for v in data)
                with lock:
                    gate.input(now,valid,held,data)
                    gate.input_detail = (
                        f"frames={list(poses)}, mode={controller.get_mode()!r}, "
                        f"deadman={held}, finite_pose={valid}"
                    )
            except Exception as error:
                with lock:
                    gate.input(now,False,False)
                    gate.input_detail = f"XR callback error: {type(error).__name__}: {error}"
            return callback(pose,message)
        return original_subscribe(teleop,observed,*a,**kw)

    def step(controller,state,current):
        began=time.monotonic()
        try:
            result=original_step(controller,state,current)
            now=time.monotonic()
            with lock:
                if now-began > TARGET_TIMEOUT:
                    if gate.permit:
                        gate.disarm("IK solve took too long")
                elif controller.active and controller.get_mode()==ControlMode.TELEOP:
                    names=controller.robot.actuated_joint_names
                    gate.command(now,float(result[names.index(NAME)]))
            return result
        except BaseException:
            with lock:
                gate.disarm("IK processing error")
            raise

    def worker():
        hardware=None
        try:
            if args.hardware:
                hardware=BaseHardware(args.port)
                print("BASE CONNECTED, TORQUE OFF. Enter VR with both grips released.",flush=True)
            last=time.monotonic()
            last_print=0.0
            while not stop.wait(0.02):
                now=time.monotonic()
                with lock:
                    ready=gate.ready(now)
                    delta=gate.target
                    if ready:
                        if hardware is not None:
                            if not hardware.engaged:
                                hardware.engage()
                            actual,goal=hardware.move(delta,now-last)
                            text=f"BASE ONLY: goal={goal}, actual={actual}"
                        else:
                            text=f"DRY RUN BASE: relative request={delta:+.2f} ticks; no serial output"
                        if now-last_print>0.5:
                            print(text,flush=True)
                            last_print=now
                    elif hardware is not None:
                        hardware.off()
                last=now
        except BaseException as error:
            with lock:
                gate.disarm(f"worker error: {error}")
            print(f"TRIAL STOPPED: {error}",flush=True)
            stop.set()
        finally:
            if hardware is not None:
                try:
                    hardware.close()
                except BaseException as error:
                    print(f"TORQUE-OFF/CLOSE FAILED: {error}. CUT 12 V NOW.",flush=True)

    def keyboard():
        while not stop.is_set():
            try:
                command=input().strip()
            except EOFError:
                with lock:
                    gate.disarm("terminal input closed")
                return
            if command=='ARM BASE':
                with lock:
                    allowed=not stop.is_set() and gate.arm(time.monotonic())
                    if not allowed:
                        age = time.monotonic() - gate.last_input
                        print(
                            f"ARM DIAGNOSTIC: input_age={age:.3f}s (limit {INPUT_TIMEOUT}s), "
                            f"valid={gate.valid}, grips_held={gate.held}, "
                            f"release_seen={gate.released_seen}, worker_stopped={stop.is_set()}",
                            flush=True
                        )
                        print(f"INPUT DETAIL: {gate.input_detail}", flush=True)
                        print(f"LAST DISARM: {gate.fault or 'none'}", flush=True)
                print("PERMISSION SET: hold both grips; one trial, at most 15 seconds." if allowed else
                      "NOT ARMED: review ARM DIAGNOSTIC above.",flush=True)
            elif command.upper()=='STATUS':
                with lock:
                    age = time.monotonic() - gate.last_input
                    print(f"STATUS: age={age:.3f}s valid={gate.valid} held={gate.held} "
                          f"release_seen={gate.released_seen} permitted={gate.permit}", flush=True)
                    print(f"INPUT DETAIL: {gate.input_detail}", flush=True)
            elif command.upper()=='STOP':
                with lock:
                    gate.disarm("terminal STOP")
            elif command:
                print("Commands: ARM BASE / STATUS / STOP. Ctrl+C exits.",flush=True)

    old_signals = {}
    def interrupted(signum, frame):
        stop.set()
        with lock:
            gate.disarm("process interruption")
        raise KeyboardInterrupt
    for signum in (signal.SIGINT, signal.SIGTERM):
        old_signals[signum] = signal.signal(signum, interrupted)

    IKController.__init__,IKController.step,IKController.reset=init,step,reset
    Teleop.subscribe=subscribe
    thread=threading.Thread(target=worker,daemon=True)
    thread.start()
    threading.Thread(target=keyboard,daemon=True).start()
    print("HARDWARE MODE: ID 1 only" if args.hardware else "DRY RUN: NO SERIAL CONNECTION",flush=True)
    print("Enter VR with grips released, then type ARM BASE in this terminal. STOP disarms.",flush=True)
    try:
        if not stop.is_set():
            runpy.run_path(str(scene),run_name='__main__')
    except KeyboardInterrupt:
        pass
    finally:
        with lock:
            gate.disarm("program closing")
        stop.set()
        thread.join(timeout=3)
        if thread.is_alive():
            print("WORKER NOT CONFIRMED STOPPED: CUT 12 V.",flush=True)
        IKController.__init__,IKController.step,IKController.reset=original_init,original_step,original_reset
        Teleop.subscribe=original_subscribe
        for signum, handler in old_signals.items():
            signal.signal(signum, handler)
        print("Trial launcher stopped.",flush=True)


if __name__=='__main__':
    main()
