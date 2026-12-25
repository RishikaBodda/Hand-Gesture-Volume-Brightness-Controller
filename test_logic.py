import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch, Mock
from main import Channel, palms

class Tests(unittest.TestCase):
    def drive(self,ch,y):
        for _ in range(12):
            self.t += .04
            ch.tick(y,self.t)

    def setUp(self):
        self.t = 0

    @patch('main.connect')
    def test_controls(self,connect):
        for side, floor in [('Left',10),('Right',0)]:
            write = Mock()
            connect.return_value = 50,write
            ch = Channel(side,0,True)
            self.drive(ch,.5)
            self.drive(ch,.49)
            write.assert_not_called()
            self.drive(ch,.2)
            self.assertGreater(ch.motion.level,50)
            self.drive(ch,.85)
            self.assertLess(ch.motion.level,50)
            write.reset_mock()
            ch.tick(None,self.t)
            self.drive(ch,.1)
            write.assert_not_called()
            ch.motion.level = floor
            self.drive(ch,.9)
            self.assertEqual(ch.motion.level,floor)
            ch.motion.level = 100
            self.drive(ch,.1)
            self.assertEqual(ch.motion.level,100)

    @patch('main.connect')
    def test_preview(self,connect):
        write = Mock()
        connect.return_value = 50,write
        ch = Channel('Left',0,False)
        self.drive(ch,.7)
        self.drive(ch,.2)
        self.assertGreater(ch.motion.level,50)
        write.assert_not_called()

    def test_sides(self):
        result = NS(multi_hand_landmarks=[NS(landmark=[NS(y=y)]*21) for y in (.25,.75)],
                    multi_handedness=[NS(classification=[NS(label=s,score=.95)]) for s in ('Left','Right')])
        self.assertEqual(palms(result,False),{'Left':.25,'Right':.75})
        self.assertEqual(palms(result,True),{'Right':.25,'Left':.75})
