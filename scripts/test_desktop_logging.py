"""Offline tests for bounded desktop service logs."""
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

import desktop_core as core


class DesktopLoggingTests(unittest.TestCase):
    def test_bounded_tail_and_large_write(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(core,'LOG_MAX_BYTES',1024):
            p=pathlib.Path(tmp)/'test.log'
            for _ in range(100):
                core.append_log(p,b'x'*100)
                self.assertLessEqual(p.stat().st_size,1024)
            core.append_log(p,b'y'*5000)
            self.assertEqual(p.read_bytes(),b'y'*1024)

    def test_child_output_is_bounded(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(core,'LOG_MAX_BYTES',1024):
            p=pathlib.Path(tmp)/'test.log'
            proc=core.logged_process([sys.executable,'-c','print("z"*10000)'],p)
            self.assertEqual(proc.wait(10),0)
            proc.log_thread.join(10)
            self.assertFalse(proc.log_thread.is_alive())
            self.assertLessEqual(p.stat().st_size,1024)
            self.assertTrue(p.read_bytes().endswith(b'z\n') or p.read_bytes().endswith(b'z\r\n'))
