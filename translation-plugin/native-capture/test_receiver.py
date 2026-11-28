import socket, tempfile, threading, unittest, base64, json, struct
from unittest.mock import patch
from pathlib import Path
from PIL import Image
from receiver import HEADER, parse_header, handle_packet, analyze_capture, prune_captures

class ProtocolTest(unittest.TestCase):
    def test_legacy_ocr_flag_routes_to_image(self):
        header=HEADER.pack(b'VTC2',b'a'*64,960,544,0,0,100,100,0,0,0,1)
        for mode in (0,1):
            meta=parse_header(header+struct.pack('!2I',mode,2),'a'*64)
            self.assertEqual(meta['input_mode'],'image')
            self.assertEqual(meta['reasoning_effort'],'medium')

    def test_roundtrip(self):
        token='a'*64;header=HEADER.pack(b'VTC1',token.encode(),960,544,755,4,180,500,1234,5000000,4900000,1)
        raw=bytes([100])*(180*500)
        with tempfile.TemporaryDirectory() as d:
            a,b=socket.socketpair();a.settimeout(2);b.settimeout(2);results=[]
            with a,b:
                thread=threading.Thread(target=lambda:results.append(handle_packet(b,token,Path(d))))
                thread.start();a.sendall(header+raw);self.assertEqual(a.recv(1),b'K');a.sendall(b'T'+(34567).to_bytes(4,'big'));thread.join(2)
                self.assertFalse(thread.is_alive());m=results[0]
                self.assertEqual(m['payload_bytes'],90000);self.assertEqual(m['capture_us'],1234);self.assertEqual(m['transport_rtt_us'],34567)
                with Image.open(Path(d)/m['image_id']) as im:
                    self.assertEqual(im.size,(960,544));self.assertEqual(im.getpixel((755,4)),100);self.assertEqual(im.getpixel((0,0)),255)
        with self.assertRaises(ValueError):parse_header(header,'b'*64)
        bad=HEADER.pack(b'VTC1',token.encode(),960,544,900,4,180,500,0,0,0,1)
        with self.assertRaises(ValueError):parse_header(bad,token)

    def test_latest_only_during_analysis(self):
        token='a'*64
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            def capture(seq):
                header=HEADER.pack(b'VTC1',token.encode(),16,16,0,0,16,16,0,0,0,seq)
                a,b=socket.socketpair()
                with a,b:
                    a.settimeout(2);b.settimeout(2)
                    result=[]
                    t=threading.Thread(target=lambda:result.append(handle_packet(b,token,p)))
                    t.start();a.sendall(header+bytes([seq])*256)
                    self.assertEqual(a.recv(1),b'K')
                    a.sendall(b'T'+(1).to_bytes(4,'big'));t.join(2)
                    self.assertFalse(t.is_alive())
                    return result[0]
            first=capture(1);second=[]
            (p/'keep.txt').write_text('unrelated')
            class Response:
                def raise_for_status(self):pass
                def json(self):return {'regions':[]}
            def fake_post(url,json,timeout):
                self.assertEqual(json['input_mode'],'image')
                self.assertEqual(base64.b64decode(json['image_base64']), (p/first['image_id']).read_bytes())
                second.append(capture(2))
                self.assertFalse((p/first['image_id']).exists())
                return Response()
            with patch('receiver.requests.post',fake_post):
                self.assertEqual(analyze_capture(first,p)['status'],'superseded')
            with patch('receiver.requests.post',return_value=Response()):
                self.assertEqual(analyze_capture(second[0],p)['status'],'ready')
            stem=second[0]['image_id'].removesuffix('.app.png')
            self.assertEqual({x.name for x in p.iterdir()},{stem+'.app.png',stem+'.json',stem+'.result.json','keep.txt'})
            self.assertEqual(prune_captures(p),0)

if __name__=='__main__':unittest.main()
