import json
import socket
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import layout_store
import receiver

class LayoutTest(unittest.TestCase):
    def test_settings(self):
        with tempfile.TemporaryDirectory() as d,patch.object(layout_store,'PRIVATE',Path(d)):
            def exchange(title,op,v,token=b'x'*64):
                a,b=socket.socketpair()
                with a,b:
                    a.settimeout(1);b.settimeout(1)
                    a.sendall(struct.pack('!64s12sc6I',token,title.encode(),op,*v))
                    layout_store.exchange(b,'x'*64,receiver.read_exact)
                    self.assertEqual(receiver.read_exact(a,1),b'K')
                    return struct.unpack('!6I',receiver.read_exact(a,24))
            self.assertEqual(exchange('PCSG99991',b'G',layout_store.DEFAULT),layout_store.DEFAULT)
            v=(24,40,810,18,115,460)
            self.assertEqual(exchange('PCSG99991',b'S',v),v)
            self.assertEqual(exchange('PCSG99991',b'G',layout_store.DEFAULT),v)
            self.assertEqual(exchange('PCSG99992',b'G',v),layout_store.DEFAULT)
            with self.assertRaises(ValueError):exchange('PCSG99991',b'S',(999,2,0,0,0,0))
            with self.assertRaises(ValueError):exchange('../secret',b'S',v)
            with self.assertRaises(ValueError):exchange('PCSG99991',b'S',v,b'z'*64)
            self.assertEqual(json.loads((Path(d)/'layout-PCSG99991.json').read_text()),list(v))

    def test_crop_request(self):
        with tempfile.TemporaryDirectory() as d,patch.object(receiver.requests,'post') as post:
            from PIL import Image
            Image.new('L',(960,544)).save(Path(d)/'native-test.app.png')
            post.return_value.json.return_value={'regions':[]}
            receiver.analyze_capture({'image_id':'native-test.app.png','bbox':[810,20,115,460],'frame_width':960,'frame_height':544},Path(d),translate=False)
            self.assertEqual(post.call_args.kwargs['json']['regions'],[{'bbox':[810,20,115,460],'orientation':'auto'}])

if __name__=='__main__':unittest.main()
