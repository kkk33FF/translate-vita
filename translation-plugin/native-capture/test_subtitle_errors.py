import unittest
from unittest.mock import patch
import subtitle_bitmap as s

class SubtitleErrorTests(unittest.TestCase):
    def test_single_key(self):
        with patch.object(s.time,'time',return_value=1000):
            text=s.region_text({'http_status':429,'key_number':2,'rate_reason':'TPD','retry_at':1133})
            self.assertIn('API 2 每日 Token 額度不足',text)
            self.assertIn('2 分 13 秒',text)
            self.assertIn('自動選擇可用 API',text)
            self.assertIn('每分鐘 Token',s.region_text({'http_status':429,'key_number':3,'rate_reason':'TPM','retry_at':1012}))
    def test_all_keys(self):
        text=s.region_text({'error':'all_keys_rate_limit_cooldown','retry_at':12345})
        self.assertIn('所有 API 暫時受限',text)
        self.assertIn(s.retry_clock(12345),text)
        self.assertIn('所有 API 暫時受限',s.region_text({'http_status':429,'all_keys_retry_at':12345}))
    def test_incomplete(self):
        self.assertIn('降低推理等級',s.region_text({'error':'incomplete_response','output_limited':True,'lower_effort_available':True}))
        self.assertNotIn('降低推理等級',s.region_text({'error':'incomplete_response','output_limited':True,'lower_effort_available':False}))
        self.assertIn('重新嘗試',s.region_text({'error':'incomplete_response','output_limited':False}))
