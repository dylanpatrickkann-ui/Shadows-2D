"""Tall painted scenery bounds are allowed; arbitrary out-of-room bounds still fail."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from validate import camera_checks
class PaintedCameraBounds(unittest.TestCase):
    def setUp(self):
        self.room={'id':'tower','size':{'w':100,'h':360},'floor':{'top':190,'bottom':340},'painted':{'top':-100},'camera':{'mode':'follow','zoom':1,'bounds':{'x':0,'y':-100,'w':100,'h':460}}}
    def errors(self):
        return camera_checks([('test','level',{'rooms':[self.room]})])[0]
    def test_painted_headroom(self): self.assertFalse(self.errors())
    def test_above_painting_rejected(self):
        self.room['camera']['bounds']['y']=-101;self.assertTrue(self.errors())
    def test_unpainted_headroom_rejected(self):
        del self.room['painted'];self.assertTrue(self.errors())
    def test_horizontal_overflow_rejected(self):
        self.room['camera']['bounds']['w']=101;self.assertTrue(self.errors())
if __name__=='__main__': unittest.main()
