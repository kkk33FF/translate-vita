import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from activate_m4 import updated_config, start_agent, stop_agent


class MigrationTest(unittest.TestCase):
    @patch('activate_m4.time.sleep')
    @patch('activate_m4.launchctl')
    def test_start_retries_transient_launchd_error(self,ctl,sleep):
        ctl.side_effect=[SimpleNamespace(returncode=1),SimpleNamespace(returncode=5),SimpleNamespace(returncode=1),SimpleNamespace(returncode=0)]
        start_agent('gui/501','test',Path('/tmp/test.plist'))
        self.assertEqual(ctl.call_count,4)
        sleep.assert_called_once_with(1)

    @patch('activate_m4.time.sleep')
    @patch('activate_m4.launchctl')
    def test_stop_waits_for_unload(self,ctl,sleep):
        ctl.side_effect=[SimpleNamespace(returncode=0),SimpleNamespace(returncode=0),SimpleNamespace(returncode=0),SimpleNamespace(returncode=1)]
        stop_agent('gui/501','test')
        self.assertEqual(ctl.call_count,4)
        sleep.assert_called_once_with(0.5)

    def test_preserve_existing_private_data(self):
        data=Path('/tmp/PSV-Dev-Service').resolve()
        release=data/'releases'/'abc'
        label='local.psv.translation'
        original={'Label':label,'WorkingDirectory':str(data),'ProgramArguments':['/usr/bin/python3',str(data/'translation-plugin/server.py')], 'EnvironmentVariables':{'PATH':'existing'},'KeepAlive':True}
        cfg=updated_config(original,label,data,release)
        self.assertEqual(cfg['ProgramArguments'][1],str(release/'translation-plugin/server.py'))
        self.assertEqual(cfg['EnvironmentVariables']['VITATRANSLATE_DATA'],str(data))
        self.assertEqual(cfg['EnvironmentVariables']['VITATRANSLATE_LOOPBACK_ONLY'],'1')
        self.assertEqual(cfg['EnvironmentVariables']['PATH'],'existing')
        self.assertEqual(original['EnvironmentVariables'],{'PATH':'existing'})
        self.assertTrue(cfg['KeepAlive'])
        with self.assertRaises(ValueError):updated_config(original,'other',data,release)

if __name__=='__main__':unittest.main()
