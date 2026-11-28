"""Host-only tests: no network connection to PSV, no real translation request."""
import socket
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import receiver
import native_control as ctrl


class ControlTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.patch=patch.object(ctrl,'PRIVATE',Path(self.temp.name))
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def exchange(self, token=b'x'*64, stage=14, rc=0, last=0):
        a,b=socket.socketpair()
        with a,b:
            a.settimeout(1);b.settimeout(1)
            a.sendall(struct.pack('!64sIiI',token,stage,rc,last))
            receiver.handle_control(b,'x'*64)
            return struct.unpack('!cI',receiver.read_exact(a,5))

    def test_one_shot(self):
        with self.assertRaises(RuntimeError):ctrl.request_capture()
        self.assertEqual(self.exchange(),(b'N',0))
        self.assertTrue(ctrl.status()['online'])
        job=ctrl.request_capture()
        self.assertEqual(self.exchange(),(b'C',job))
        self.assertEqual(self.exchange(last=job),(b'N',0))
        self.assertEqual(self.exchange(last=0),(b'N',0))
        with self.assertRaises(RuntimeError):ctrl.request_capture()
        ctrl.write('native-control-request.json',{'job':123,'expires':0})
        self.assertEqual(self.exchange(),(b'N',0))
        self.assertEqual(self.exchange(stage=26,rc=-42,last=job),(b'N',0))
        self.assertEqual(ctrl.status()['stage_name'],'frame mapping')
        self.assertEqual(ctrl.status()['rc'],-42)

    def test_invalid_auth(self):
        with self.assertRaises(ValueError):self.exchange(token=b'z'*64)
        self.assertFalse(ctrl.status()['online'])

if __name__=='__main__':unittest.main()
