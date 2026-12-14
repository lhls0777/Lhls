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
    def test_latency_parser(self):
        mod=load('multigig-network-toolkit')
        self.assertEqual(mod.parse_samples('01 | 1.25 ms\n02 | timeout\n03 | 2.50 ms'),[(1,1.25),(3,2.5)])
    def test_iperf_reverse(self):
        mod=load('multigig-network-toolkit')
        r=MagicMock(returncode=0,stdout=json.dumps({'end':{'sum_sent':{'bits_per_second':9400000000,'retransmits':3},'sum_received':{'bits_per_second':9300000000}}}))
        with patch('subprocess.run',return_value=r) as run:
            report=mod.throughput('localhost',5201,10,4,True)
            self.assertIn('9.400 Gbps',report)
            self.assertIn('9.300 Gbps',report)
            self.assertIn('-R',run.call_args.args[0])
    def test_iperf_invalid_limits(self):
        mod=load('multigig-network-toolkit')
        with patch('subprocess.run') as run:
            for args in [('localhost',0,10,4),('localhost',5201,61,4),('localhost',5201,10,9),('-bad',5201,10,4)]:
                with self.assertRaises(ValueError):mod.throughput(*args)
            run.assert_not_called()
    def test_media_cancel_before_start(self):
        import tempfile,threading
        mod=load('mediaextract-studio')
        with tempfile.TemporaryDirectory() as d:
            src=pathlib.Path(d)/'sample.mp4';src.write_bytes(b'original')
            cancel=threading.Event();cancel.set()
            with patch('subprocess.Popen') as proc:
                self.assertIn('Cancelled',mod.execute([d,'flac'],cancel=cancel))
                proc.assert_not_called()
            self.assertEqual(src.read_bytes(),b'original')
    def test_media_existing_output(self):
        import tempfile
        mod=load('mediaextract-studio')
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);(root/'sample.mp4').write_bytes(b'original')
            out=root/'Audio_FLAC';out.mkdir();dest=out/'sample.mp4.flac';dest.write_bytes(b'existing')
            with patch('subprocess.Popen') as proc:
                self.assertIn('Skipped',mod.execute([d,'flac']))
                proc.assert_not_called()
            self.assertEqual(dest.read_bytes(),b'existing')
    def test_calendar_export(self):
        mod=load('jurisdesk-br')
        data=mod.calendar_ics([(1,'2027-01-15T14:00:00-03:00','Audiência, teste; linha\nnova')])
        self.assertIn('DTSTART:20270115T170000Z\r\n',data)
        self.assertIn('SUMMARY:Audiência\\, teste\\; linha\\nnova',data)
        self.assertIn('TRIGGER:-PT30M',data)
        self.assertTrue(data.endswith('END:VCALENDAR\r\n'))
    def test_calendar_utf8_folding(self):
        data=load('jurisdesk-br').calendar_ics([(1,'2027-01-15T14:00','á'*100)])
        self.assertTrue(all(len(line.encode('utf-8'))<=75 for line in data.split('\r\n')))
    def test_nvme_alerts(self):
        mod=load('nvme-health-monitor')
        self.assertEqual(len(mod.health_alerts({'temperature':{'current':70},'smart_status':{'passed':False},'nvme':{'critical_warning':2}})),3)
        self.assertEqual(mod.health_alerts({'temperature':{'current':69}}),[])
        self.assertEqual(mod.health_alerts({}),[])
    def test_nvme_history(self):
        mod=load('nvme-health-monitor')
        rows=['null','bad',json.dumps({'device':'a','temperature_c':True}),json.dumps({'device':'b','temperature_c':99})]
        rows.extend(json.dumps({'device':'a','temperature_c':v}) for v in [30,31,32])
        self.assertEqual(mod.recent_temperatures(rows,'a',2),[31,32])
    def test_webos_inventory(self):
        mod=load('webos-control-center')
        payload={'returnValue':True,'apps':[{'id':'demo','title':'Demo','version':'1','secret':'omit'}]}
        with patch('subprocess.check_output',return_value=json.dumps(payload)) as call:
            data=json.loads(mod.inventory(['localhost','22']))
            self.assertEqual(data,{'count':1,'apps':[{'id':'demo','title':'Demo','version':'1'}]})
            self.assertIn('StrictHostKeyChecking=yes',call.call_args.args[0])
    def test_webos_inventory_invalid(self):
        with patch('subprocess.check_output') as call:
            with self.assertRaises(ValueError):load('webos-control-center').inventory(['bad@host','22'])
            call.assert_not_called()
    def test_ethernet_inventory(self):
        mod=load('multigig-network-toolkit')
        payload={'Name':'Ethernet','InterfaceDescription':'Demo','Status':'Up','LinkSpeed':'2.5 Gbps','MacAddress':'omit'}
        with patch('sys.platform','win32'),patch('subprocess.run',return_value=MagicMock(returncode=0,stdout=json.dumps(payload))):
            data=json.loads(mod.ethernet_report())
            self.assertEqual(data[0]['LinkSpeed'],'2.5 Gbps')
            self.assertNotIn('MacAddress',data[0])
    def test_ethernet_non_windows(self):
        with patch('sys.platform','linux'),patch('subprocess.run') as run:
            with self.assertRaises(RuntimeError):load('multigig-network-toolkit').ethernet_report()
            run.assert_not_called()
    def test_ha_light_control(self):
        mod=load('ha-desktop-companion')
        with patch('urllib.request.build_opener') as build:
            build.return_value.open.return_value.__enter__.return_value.read.return_value=b'[]'
            self.assertIn('accepted',mod.control(['https://example.com','fake'],'light.demo','turn_on'))
            req=build.return_value.open.call_args.args[0]
            self.assertEqual(req.get_method(),'POST')
            self.assertEqual(json.loads(req.data),{'entity_id':'light.demo'})
    def test_ha_control_restrictions(self):
        mod=load('ha-desktop-companion')
        with patch('urllib.request.build_opener') as build:
            for url,entity,action in [('http://example.com','light.demo','turn_on'),('https://example.com','lock.demo','turn_on'),('https://example.com','light.demo','toggle')]:
                with self.assertRaises(ValueError):mod.control([url,'fake'],entity,action)
            build.assert_not_called()
    def test_media_progress_estimate(self):
        mod=load('mediaextract-studio')
        self.assertEqual(mod.progress_estimate(['out_time_us=25000000'],100,10),(.25,30))
        self.assertEqual(mod.progress_estimate(['out_time_us=120000000'],100,10),(1,0))
    def test_media_progress_unknown(self):
        mod=load('mediaextract-studio')
        self.assertIsNone(mod.progress_estimate(['out_time_us=N/A'],100,10))
        self.assertIsNone(mod.progress_estimate(['out_time_us=1'],0,10))
        self.assertEqual(mod.progress_estimate(['out_time_us=0'],100,10),(0,None))
    def test_hearing_reminders(self):
        import datetime
        mod=load('jurisdesk-br')
        now=datetime.datetime.fromisoformat('2027-01-15T17:00:00+00:00')
        rows=[(1,'2027-01-15T14:15:00-03:00','Demo'),(2,'2027-01-15T18:00:00+00:00','Later'),(3,'invalid','Bad'),(4,'2027-01-15T16:59:00+00:00','Past')]
        self.assertEqual(mod.upcoming_reminders(rows,now),[(1,rows[0][1],'Demo',900)])
    def test_throughput_bars(self):
        mod=load('multigig-network-toolkit')
        self.assertEqual(mod.throughput_bars('Sender / Envio: 9.400 Gbps\nReceiver / Recepção: 9.300 Gbps'),[('Sender / Envio',9.4),('Receiver / Recepção',9.3)])
        self.assertEqual(mod.throughput_bars('Sender / Envio: NaN Gbps'),[])
    def test_ha_widget_rows(self):
        mod=load('ha-desktop-companion')
        self.assertEqual(mod.widget_rows('light.demo   |   on\nsensor.temp   |   23',['sensor.temp','light.missing','light.demo']),[('sensor.temp','23'),('light.missing','unknown'),('light.demo','on')])
    def test_webos_backup_no_overwrite(self):
        import tempfile
        from pathlib import Path
        mod=load('webos-control-center')
        with tempfile.TemporaryDirectory() as folder, patch.object(mod,'inventory',return_value=json.dumps({'apps':[{'id':'demo','title':'Demo','version':'1'}]})):
            path=Path(folder)/'backup.json'
            mod.backup_inventory(['localhost','22'],path)
            data=json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(data['kind'],'webos-app-inventory')
            self.assertEqual(data['apps'][0]['id'],'demo')
            self.assertNotIn('host',data)
            before=path.read_bytes()
            with self.assertRaises(FileExistsError):mod.backup_inventory(['localhost','22'],path)
            self.assertEqual(path.read_bytes(),before)
if __name__=='__main__':unittest.main()
