import json
import socket
import struct
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
import layout_store
import receiver
import subtitle_bitmap

class PreferencesTest(unittest.TestCase):
    def test_v3_legacy_opacity_is_normalized(self):
        with tempfile.TemporaryDirectory() as d,patch.object(layout_store,'PRIVATE',Path(d)):
            title='PCSG99991'; token='x'*64
            old=(*layout_store.DEFAULT,48,380,864,144,26,40,0,1,1)
            expected=(*old[:11],100,*old[12:])
            stored=Path(d)/f'layout-v3-{title}.json'
            stored.write_text(json.dumps(old))
            for op in (b'G',b'S'):
                a,b=socket.socketpair()
                with a,b:
                    a.settimeout(2);b.settimeout(2)
                    a.sendall(struct.pack('!64s12sc15I',token.encode(),title.encode(),op,*old))
                    layout_store.exchange_v3(b,token,receiver.read_exact)
                    response=receiver.read_exact(a,61)
                    self.assertEqual(response[:1],b'K')
                    self.assertEqual(struct.unpack('!15I',response[1:]),expected)
            self.assertEqual(tuple(json.loads(stored.read_text())),expected)
    def test_layout_migration_and_isolation(self):
        with tempfile.TemporaryDirectory() as d,patch.object(layout_store,'PRIVATE',Path(d)):
            old=(14,35,820,8,120,430)
            layout_store.save('PCSG99991',old)
            token='x'*64
            def request(title,op,v):
                a,b=socket.socketpair()
                with a,b:
                    a.settimeout(2);b.settimeout(2)
                    a.sendall(struct.pack('!64s12sc13I',token.encode(),title.encode(),op,*v))
                    layout_store.exchange_v2(b,token,receiver.read_exact)
                    result=receiver.read_exact(a,53)
                    self.assertEqual(result[:1],b'K')
                    return struct.unpack('!13I',result[1:])
            defaults=(*old,*layout_store.PREF_DEFAULT)
            self.assertEqual(request('PCSG99991',b'G',defaults),defaults)
            v=(*old,40,100,640,216,32,70,1)
            self.assertEqual(request('PCSG99991',b'S',v),v)
            self.assertEqual(request('PCSG99991',b'G',defaults),v)
            self.assertEqual(request('PCSG99992',b'G',defaults),(*layout_store.DEFAULT,*layout_store.PREF_DEFAULT))
            with self.assertRaises(ValueError):request('PCSG99991',b'S',(*old,40,100,641,216,32,70,1))
            self.assertEqual(layout_store.load('PCSG99991'),old)
    def test_reflow_and_exact_job(self):
        analysis={'regions':[{'text':'こんにちは','translation':'今天的天氣真好。讓我們一起前往學校吧！'*5}]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'native-test.json').write_text(json.dumps({'sequence':123}))
            (p/'native-test.result.json').write_text(json.dumps({'status':'ready','analysis':analysis}))
            for w,h,font in [(256,96,36),(640,200,24),(896,256,16)]:
                expected=subtitle_bitmap.render_custom(analysis,w,h,font)
                self.assertTrue(1<=len(expected)<=4)
                self.assertTrue(all(len(x)==w*h//8 for x in expected))
                a,b=socket.socketpair()
                with a,b:
                    a.settimeout(2);b.settimeout(2)
                    a.sendall(struct.pack('!64s4I',b'x'*64,123,w,h,font))
                    with ThreadPoolExecutor(max_workers=1) as pool:
                        result=pool.submit(receiver.handle_result,b,'x'*64,p,True)
                        self.assertEqual(receiver.read_exact(a,2),b'R'+bytes([len(expected)]))
                        self.assertEqual(receiver.read_exact(a,len(expected)*w*h//8),b''.join(expected))
                        result.result(timeout=2)
            with self.assertRaises(ValueError):subtitle_bitmap.render_custom(analysis,999,300,50)

if __name__=='__main__':unittest.main()
