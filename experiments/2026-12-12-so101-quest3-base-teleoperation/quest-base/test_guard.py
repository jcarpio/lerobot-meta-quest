"""Offline tests; stdlib only. No robot, serial port or VR server required."""
import math
import unittest
import gc
import sys
import types
import weakref
from unittest.mock import patch
from so101_quest_base import Gate, BaseHardware, follow_step

POSE=(0.,0.,0.,1.,0.,0.,0.,1.,0.,0.,0.,1.)

class GuardTests(unittest.TestCase):
    def armed(self):
        g=Gate();g.input(10.,True,False,POSE)
        self.assertTrue(g.arm(10.01))
        g.input(10.02,True,True,POSE)
        g.command(10.03,0.)
        self.assertTrue(g.ready(10.04))
        return g

    def test_requires_fresh_released_input(self):
        g=Gate();self.assertFalse(g.arm(0.))
        g.input(1.,True,True,POSE);self.assertFalse(g.arm(1.01))
        g.input(2.,True,False,POSE);self.assertFalse(g.arm(3.))

    def test_relative_capture_not_absolute_zero(self):
        g=self.armed();g.command(10.04,math.radians(30))
        self.assertFalse(g.permit) # A single large step is rejected.
        g=Gate();g.input(10.,True,False,POSE);g.arm(10.01)
        g.input(10.02,True,True,POSE);g.command(10.03,1.)
        self.assertEqual(g.target,0.)
        g.command(10.04,1.1)
        self.assertAlmostEqual(g.target,0.1*.05*4096/(2*math.pi))

    def test_release_latches_off(self):
        g=self.armed();g.input(10.05,True,False,POSE)
        self.assertFalse(g.permit)
        g.input(10.06,True,True,POSE);g.command(10.07,0.)
        self.assertFalse(g.ready(10.08))

    def test_stale_input_latches_off(self):
        g=self.armed();self.assertFalse(g.ready(10.4))
        g.input(10.41,True,True,POSE);g.command(10.42,0.)
        self.assertFalse(g.ready(10.43))

    def test_stale_target(self):
        g=self.armed();g.input(10.30,True,True,POSE)
        self.assertFalse(g.ready(10.34))

    def test_bad_pose_and_jump(self):
        g=self.armed();g.input(10.05,False,True)
        self.assertFalse(g.permit)
        g=self.armed();jump=(.2,)+POSE[1:]
        g.input(10.05,True,True,jump);self.assertFalse(g.permit)
        g=self.armed();rot=POSE[:3]+(-1.,0.,0.,0.,-1.,0.,0.,0.,1.)
        g.input(10.05,True,True,rot);self.assertFalse(g.permit)

    def test_nonfinite_and_limits(self):
        for value in (float('nan'),float('inf'),2.):
            g=self.armed();g.command(10.05,value);self.assertFalse(g.permit)

    def test_relative_envelope(self):
        g=self.armed()
        for i in range(1,8):
            now=10.03+i*.01
            g.input(now,True,True,POSE);g.command(now,i*.2)
        self.assertFalse(g.permit)

    def test_session_timeout(self):
        g=self.armed();g.last_input=26.;g.last_target=26.
        self.assertFalse(g.ready(26.))

    def test_slew_and_feedback(self):
        self.assertAlmostEqual(follow_step(2000,2000,2000,34,.02,729,3450),2000.68)
        self.assertLessEqual(follow_step(2000,2000,2000,34,10,729,3450)-2000,1.7+1e-8)
        for args in [(2000,2000,2050,0,.02,729,3450),
                     (2000,2000,2021,0,.02,729,3450),
                     (2000,2000,2000,35,.02,729,3450),
                     (750,750,750,0,.02,729,3450)]:
            with self.assertRaises(RuntimeError):follow_step(*args)

class FakeBus:
    def __init__(self):
        self.data={'Torque_Enable':0,'Operating_Mode':0,'Torque_Limit':100,
                   'Goal_Velocity':30,'Min_Position_Limit':729,
                   'Max_Position_Limit':3450,'Present_Position':2024}
        self.calls=[];self._connected_bus=self
        self.is_connected = False
        self.motors = {'shoulder_pan': None, 'shoulder_lift': None}
    def connect(self, handshake=False):self.is_connected=True
    def read(self,reg,name,normalize=False):
        self.calls.append(('read',reg,name));return self.data[reg]
    def write(self,reg,name,value,normalize=False):
        self.calls.append(('write',reg,name,value));self.data[reg]=value
        if reg=='Goal_Position':self.data['Present_Position']=value
    def reset_turn_count(self,ids,retries=0):
        self.calls.append(('reset',tuple(ids)));return {}
    def enable_torque(self,name):
        self.calls.append(('on',name));self.data['Torque_Enable']=1
    def disable_torque(self,name,num_retry=0):
        self.calls.append(('off',name));self.data['Torque_Enable']=0
    def disconnect(self,disable_torque=False):
        self.calls.append(('close',disable_torque));self.is_connected=False

class HardwareContractTests(unittest.TestCase):
    def obj(self):
        h=BaseHardware.__new__(BaseHardware)
        h.bus=FakeBus();h.start=h.last_goal=None;h.engaged=False
        return h
    def test_robot_owner_survives_constructor(self):
        refs=[]
        class Owner:
            def __init__(self, config):
                self.bus=FakeBus()
                refs.append(weakref.ref(self))
            def __del__(self):
                if self.bus.is_connected:
                    self.bus.disconnect(disable_torque=False)
        module=types.ModuleType('lerobot.robots.so_follower')
        module.SO101Follower=Owner
        module.SO101FollowerConfig=lambda **kwargs: kwargs
        versions={'lerobot':'0.7.1','rustypot':'1.16.0'}
        with patch.dict(sys.modules, {'lerobot.robots.so_follower':module}):
            with patch('so101_quest_base.version', side_effect=versions.__getitem__):
                h=BaseHardware('fake-port')
        gc.collect()
        self.assertIsNotNone(refs[0]())
        self.assertIs(h.robot,refs[0]())
        self.assertTrue(h.bus.is_connected)
        self.assertFalse(any(c[0]=='close' for c in h.bus.calls))
        h.close()
        self.assertFalse(h.bus.is_connected)
    def test_only_base_writes(self):
        h=self.obj();h.engage()
        for _ in range(10):h.move(10,.02)
        h.close()
        for call in h.bus.calls:
            if call[0]=='write':self.assertEqual(call[2],'shoulder_pan')
            if call[0] in ('on','off'):self.assertEqual(call[1],'shoulder_pan')
            if call[0]=='reset':self.assertEqual(call[1],(1,))
        self.assertEqual(h.bus.data['Torque_Enable'],0)
        self.assertIn(('close',False),h.bus.calls)
    def test_bad_configuration_no_goal(self):
        for reg,value in [('Torque_Limit',1000),('Goal_Velocity',0),('Operating_Mode',1),('Torque_Enable',1)]:
            h=self.obj();h.bus.data[reg]=value
            with self.assertRaises(RuntimeError):h.engage()
            self.assertFalse(any(c[0]=='write' for c in h.bus.calls))
    def test_no_full_arm_disconnect(self):
        h=self.obj();h.close()
        self.assertEqual(h.bus.calls,[('close',False)])

if __name__=='__main__':unittest.main()
