import importlib.util
import pathlib
import unittest
from unittest.mock import patch, MagicMock
import json
ROOT=pathlib.Path(__file__).resolve().parents[1]
NAMES=["ha-desktop-companion","webos-control-center","multigig-network-toolkit","jurisdesk-br","nvme-health-monitor","mediaextract-studio"]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/name/'gui.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
class Projects(unittest.TestCase):
    def test_imports(self):
        for name in NAMES:
            with self.subTest(name=name):
                mod=load(name)
                self.assertTrue(callable(mod.execute))
                self.assertTrue(mod.FIELDS)
    def test_network_local(self):
        import socket
        with socket.socket() as server:
            server.bind(('127.0.0.1',0));server.listen(1)
            self.assertIn('Median',load('multigig-network-toolkit').execute(['127.0.0.1',str(server.getsockname()[1]),'1']))
    def test_webos_invalid_host(self):
        with self.assertRaises(ValueError):load('webos-control-center').execute(['-bad','22'])
    def test_media_invalid_folder(self):
        with self.assertRaises(ValueError):load('mediaextract-studio').execute([''])
    def test_nvme_mock(self):
        r=MagicMock(stdout=json.dumps({'model_name':'Demo','temperature':{'current':32}}),returncode=0)
        with patch('subprocess.run',return_value=r):
            self.assertIn('Demo',load('nvme-health-monitor').execute(['/dev/nvme0']))
    def test_ha_mock(self):
        r=MagicMock();r.__enter__.return_value.read.return_value=b'[{"entity_id":"light.demo","state":"on"}]'
        with patch('urllib.request.urlopen',return_value=r):
            self.assertIn('light.demo',load('ha-desktop-companion').execute(['https://example.com','fake']))
    def test_jurisdesk_local(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d, patch('pathlib.Path.home',return_value=pathlib.Path(d)):
            mod=load('jurisdesk-br')
            self.assertIn('Demo',mod.execute(['2027-01-15T14:00','Demo']))
            self.assertIn('Demo',mod.execute(['','']))
if __name__=='__main__':unittest.main()
