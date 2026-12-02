"""No root, graphical session or CPU changes needed for these tests."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET
import configparser
import control
from panel_config import APPLET, add_applet, remove_applet

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ConfigTests(unittest.TestCase):
    def test_add_remove_preserves_other_applets(self):
        original = 'Some((["left"], [\n    "com.system76.CosmicAppletBattery",\n    "other",\n]))\n'
        updated = add_applet(original)
        self.assertIn(APPLET, updated)
        self.assertEqual(add_applet(updated), updated)
        self.assertEqual(remove_applet(updated), original)
        self.assertEqual(remove_applet(original), original)

    def test_unrecognized_configuration_rejected(self):
        for text in ('None', 'Some((["left"], ["other"]))'):
            with self.assertRaises(ValueError):
                add_applet(text)
        with self.assertRaises(ValueError):
            remove_applet('Some((["left"], ["local.CpuTurboPanel"]))')


class ControlTests(unittest.TestCase):
    def test_both_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/'no_turbo'
            for mode, expected in [('normal', '1'), ('turbo', '0')]:
                with patch.object(control, 'TARGET', target), patch('sys.argv', ['control', mode]), patch('os.geteuid', return_value=0):
                    control.main()
                    self.assertEqual(target.read_text().strip(), expected)

    def test_rejects_invalid_arguments_and_unprivileged_user(self):
        for args, uid in [(['control', 'bad'], 0), (['control', 'turbo', 'extra'], 0), (['control', 'turbo'], 1000)]:
            with patch('sys.argv', args), patch('os.geteuid', return_value=uid), self.assertRaises(SystemExit):
                control.main()

    def test_readback_failure_reported(self):
        from unittest.mock import Mock
        target = Mock()
        target.read_text.return_value = '1'
        with patch.object(control, 'TARGET', target), patch('sys.argv', ['control', 'turbo']), patch('os.geteuid', return_value=0), self.assertRaises(SystemExit):
            control.main()


class InstallerTests(unittest.TestCase):
    def test_system_payloads_and_service(self):
        module = load('install-system')
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp)
            def mapped(value):
                value = str(value)
                if value.startswith(('/usr/', '/etc/', '/sys/')):
                    result = fake/value.lstrip('/')
                    result.parent.mkdir(parents=True, exist_ok=True)
                    if value.startswith('/sys/'):
                        result.touch()
                    return result
                return Path(value)
            with patch.object(module, 'Path', side_effect=mapped), patch.object(module.os, 'geteuid', return_value=0), patch.object(module.os, 'chown'), patch.object(module.subprocess, 'run') as run:
                module.main()
            helper = fake/'usr/local/libexec/cpu-turbo-control'
            self.assertEqual(helper.read_text(), (ROOT/'control.py').read_text())
            self.assertEqual(helper.stat().st_mode & 0o777, 0o755)
            policy = ET.parse(fake/'usr/share/polkit-1/actions/local.cpu-turbo.policy').getroot()
            self.assertEqual(policy.find('.//allow_active').text, 'yes')
            self.assertEqual(policy.find('.//allow_inactive').text, 'no')
            self.assertEqual(policy.find('.//annotate').text, '/usr/local/libexec/cpu-turbo-control')
            service = configparser.ConfigParser()
            service.read(fake/'etc/systemd/system/cpu-turbo-default.service')
            self.assertEqual(service['Service']['ExecStart'], '/usr/local/libexec/cpu-turbo-control turbo')
            self.assertEqual(service['Install']['WantedBy'], 'graphical.target')
            self.assertEqual(run.call_count, 2)

    def test_panel_install_is_idempotent_and_removal_preserves_config(self):
        module = load('install-panel')
        uninstall = load('uninstall')
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            config = home/'.config/cosmic/com.system76.CosmicPanel.Panel/v1/plugins_wings'
            config.parent.mkdir(parents=True)
            original = 'Some((["left"], [\n    "com.system76.CosmicAppletBattery",\n]))\n'
            config.write_text(original)
            real_is_file = Path.is_file
            def is_file(path):
                return str(path) == '/usr/local/libexec/cpu-turbo-control' or real_is_file(path)
            with patch.object(Path, 'home', return_value=home), patch.object(Path, 'is_file', is_file), patch('os.geteuid', return_value=1000), patch.object(module.subprocess, 'run'):
                module.main()
                module.main()
            self.assertEqual(config.read_text().count(APPLET), 1)
            desktop = home/'.local/share/applications/local.CpuTurboPanel.desktop'
            parser = configparser.ConfigParser(interpolation=None)
            parser.read(desktop)
            self.assertIn(str(home), parser['Desktop Entry']['Exec'])
            self.assertEqual(len(list((home/'.local/lib/cpu-turbo-panel/backups').iterdir())), 1)
            with patch.object(Path, 'home', return_value=home), patch('os.geteuid', return_value=1000), patch('sys.argv', ['uninstall.py']):
                uninstall.main()
            self.assertEqual(config.read_text(), original)
            self.assertFalse(desktop.exists())
            self.assertTrue((home/'.local/lib/cpu-turbo-panel/backups').exists())


if __name__ == '__main__':
    unittest.main()
