"""Loopback tests with throwaway credentials; no production secrets."""
import pathlib
import socket
import ssl
import struct
import subprocess
import tempfile
import threading
import unittest
from collections import deque
from unittest.mock import patch
import receiver
import remote_gateway
import layout_store

class GatewayTest(unittest.TestCase):
    def test_legacy_loopback_requires_explicit_opt_in(self):
        with patch.dict('os.environ',{'VITATRANSLATE_LOOPBACK_ONLY':'1'}):
            self.assertEqual(remote_gateway.network_settings({'token':'a'*64}),('127.0.0.1','127.0.0.1'))
        with patch.dict('os.environ',{'VITATRANSLATE_LOOPBACK_ONLY':'0'}):
            with self.assertRaises(KeyError):remote_gateway.network_settings({'token':'a'*64})
            self.assertEqual(remote_gateway.network_settings({'bind_host':'192.168.1.5','vita_ip':'192.168.1.6'}),('192.168.1.5','192.168.1.6'))
            self.assertEqual(remote_gateway.network_settings({'bind_host':'127.0.0.1','vita_ip':''}),('127.0.0.1',''))
            with self.assertRaises(ValueError):remote_gateway.network_settings({'bind_host':'0.0.0.0','vita_ip':'192.168.1.6'})

    def test_tls_and_auth(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp);key=p/'key.pem';cert=p/'cert.pem'
            subprocess.run(['openssl','req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:prime256v1','-nodes','-days','1','-subj','/CN=localhost','-keyout',str(key),'-out',str(cert)],check=True,capture_output=True)
            context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version=context.maximum_version=ssl.TLSVersion.TLSv1_2
            context.set_ciphers('ECDHE-ECDSA-AES128-GCM-SHA256');context.load_cert_chain(cert,key)
            client=ssl.create_default_context(cafile=str(cert))
            with receiver.Receiver(('127.0.0.1',0),remote_gateway.Handler) as srv,patch.object(layout_store,'PRIVATE',p):
                srv.context=context;srv.token='t'*64;srv.directory=p;srv.recent=deque()
                t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
                try:
                    def query(key):
                        with socket.create_connection(srv.server_address,timeout=3) as raw,client.wrap_socket(raw,server_hostname='localhost') as s:
                            s.sendall(b'VTS1'+struct.pack('!64s12sc6I',key,b'PCSG99991',b'G',*layout_store.DEFAULT))
                            r=b''
                            while len(r)<25:
                                b=s.recv(25-len(r))
                                if not b:break
                                r+=b
                            return r
                    self.assertEqual(query(b't'*64),b'K'+struct.pack('!6I',*layout_store.DEFAULT))
                    self.assertEqual(query(b'x'*64),b'')
                    with socket.create_connection(srv.server_address,timeout=3) as raw:
                        raw.sendall(b'VTS1'+b'x'*101)
                        try:r=raw.recv(10)
                        except ConnectionResetError:r=b''
                        self.assertNotEqual(r[:1],b'K')
                    untrusted=ssl.create_default_context()
                    with socket.create_connection(srv.server_address,timeout=3) as raw:
                        with self.assertRaises(ssl.SSLCertVerificationError):
                            untrusted.wrap_socket(raw,server_hostname='localhost')
                finally:srv.shutdown();t.join(3)

if __name__=='__main__':unittest.main()
