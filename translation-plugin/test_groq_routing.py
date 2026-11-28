"""Offline routing tests. Only generated dummy credentials; no API calls."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import groq_admin as admin

class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root=Path(self.temp.name)
        p=patch.multiple(admin, CONFIG=root/'config.json', USAGE=root/'usage.json',
                         ROUTING=root/'routing.json', LOCK=root/'routing.lock')
        p.start()
        self.addCleanup(p.stop)
        self.a='gsk_'+'a'*40
        self.b='gsk_'+'b'*40
        self.c='gsk_'+'c'*40
        admin.atomic_json(admin.CONFIG, {'provider':'groq','base_url':'https://api.groq.com/openai/v1',
                                        'api_key':self.a,'api_keys':[self.a,self.b]})
    def test_order_and_add(self):
        def call():return admin.reserve(1,1)[0]
        self.assertEqual([call(),call()],[self.a,self.b])
        admin.pool_change(b'A',self.c)
        self.assertEqual([call(),call(),call(),call()],[self.c,self.a,self.b,self.c])
        admin.pool_change(b'U',1)
        self.assertEqual(call(),self.a)
        self.assertEqual(call(),self.b)
    def test_no_estimated_local_quota(self):
        self.assertEqual(admin.reserve(100,768)[0],self.a)
        self.assertEqual(admin.reserve(100,768)[0],self.b)
    def test_cooldown(self):
        _,seq=admin.reserve(1,1)
        class Response:
            status_code=429
            headers={'retry-after':'60'}
            def json(self):return {}
        admin.finish(seq,Response())
        with self.assertRaises(admin.RoutingLimit):admin.reserve(1,1)

if __name__=='__main__':unittest.main()
