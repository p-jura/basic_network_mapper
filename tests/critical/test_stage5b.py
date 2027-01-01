"""Critical guided UI boundaries. Synthetic configuration; no device traffic."""
import copy
import json
from unittest.mock import patch
import test_lan_fixes as lan
from test_stage2 import ProtectedTest, FakeAdapter
from test_stage4 import wait
from mapper.app import create_app
from mapper.cli import project_create
from mapper.ui.controller import Controller
from mapper.ui.data import config_read, save_config, forbidden
from mapper.ui.forms import active_config, mode_for, editors_dirty, EDITOR_IDS, profile_value
from mapper.ui.messages import describe, problem
from mapper.ui.graph import project
from mapper.topology.engine import derive
from test_stage3 import Fixture
from mapper.errors import MapperError


class GuidedTests(ProtectedTest):
    def config(self):
        pid=self.project();cfg=config_read(self.root,pid)
        cfg.update(basic={'interface':'fixture0','cidr':'192.0.2.0/29'},
                   profiles={'lab':{'type':'snmp2','community_env':'FIXTURE_COMMUNITY'}},
                   seeds=[{'ip':'192.0.2.2','port':161,'profile_id':'lab','context':'','context_status':'default'}],
                   allowed_ranges=['192.0.2.0/29'])
        return cfg

    def test_save_confirmation_follows_successful_write(self):
        cfg = self.config()
        pid = cfg['project_id']
        control = Controller(self.root, offline=True)
        self.addCleanup(control.close)
        app = create_app(self.root, controller=control)
        values = {'project': pid, 'form-project': pid, 'source-mode': 'managed',
                  'seeds': json.dumps(cfg['seeds']), 'profiles': json.dumps(cfg['profiles']),
                  'ranges': json.dumps(cfg['allowed_ranges']), 'limits': json.dumps(cfg['limits']),
                  'management-ranges': '192.0.2.0/29', 'save': 1}
        for mode, hidden in [('managed', False), ('invalid', True)]:
            with self.subTest(mode=mode):
                values['source-mode'] = mode
                result = lan.LanTests.callback(self, app, '..project.options', values, 'save.n_clicks')
                self.assertIs(result['save-success']['hidden'], hidden)

    def test_mode_projection_preserves_draft_profiles_limits_and_known_contexts(self):
        cfg=self.config();original=copy.deepcopy(cfg)
        cfg['limits']['walk_records']=4321;original=copy.deepcopy(cfg)
        self.assertEqual(mode_for(cfg),'combined')
        local=active_config(cfg,'local');managed=active_config(cfg,'managed');both=active_config(cfg,'combined')
        self.assertEqual(cfg,original)
        self.assertEqual(local['seeds'],[]);self.assertFalse(local['recursive']);self.assertEqual(local['profiles'],cfg['profiles'])
        self.assertIsNone(managed['basic']);self.assertEqual(managed['seeds'],cfg['seeds'])
        self.assertEqual(both,cfg);self.assertEqual(managed['limits']['walk_records'],4321)
        with self.assertRaises(MapperError):active_config(cfg,'managed',ranges='198.51.100.0/24 bad-prefix')
        with self.assertRaises(MapperError):active_config(cfg,'local',parallel=0)
        self.assertEqual(both['seeds'][0]['context_status'],'default')

    def test_unapplied_editor_cannot_prepare_even_with_forged_clean_flag(self):
        cfg=self.config();pid=cfg['project_id'];save_config(self.root,pid,cfg)
        adapter=FakeAdapter();control=Controller(self.root,adapter_factory=lambda _:adapter)
        self.addCleanup(control.close);app=create_app(self.root,controller=control)
        values={'project':pid,'form-project':pid,'source-mode':'managed','seeds':json.dumps(cfg['seeds']),
                'profiles':json.dumps(cfg['profiles']),'ranges':json.dumps(cfg['allowed_ranges']),
                'limits':json.dumps(cfg['limits']),'recursive':[], 'management-ranges':'192.0.2.0/29',
                'editors-pending':False,'device-modal':True}
        before=(self.root/pid/'project.json').read_bytes()
        response=lan.LanTests.callback(self,app,'..project.options',values,'prepare.n_clicks')
        self.assertIn('UI_EDITOR_PENDING',json.dumps(response['message']))
        self.assertEqual(before,(self.root/pid/'project.json').read_bytes());self.assertEqual(adapter.calls,0)
        # After cancelling the editor, only the active profile is checked.
        cfg['profiles']['unused']={'type':'snmp3','user_env':'UNUSED_USER','auth_key_env':'UNUSED_AUTH','priv_key_env':'UNUSED_PRIV'}
        save_config(self.root,pid,cfg)
        result=wait(control,control.prepare(pid))
        self.assertEqual(set(result['result']['credentials']),{'FIXTURE_COMMUNITY'})
        self.assertEqual(adapter.calls,0)
        # Selecting an existing profile with an omitted default algorithm is not dirty.
        p={'lab':{'type':'snmp3','user_env':'REF_USER','auth_key_env':'REF_AUTH','priv_key_env':'REF_PRIV'}}
        self.assertFalse(editors_dirty('managed',None,'',None,161,'','default','lab','lab','snmp3','REF_USER','','REF_AUTH','REF_PRIV','sha256','','','[]',json.dumps(p)))

    def test_messages_help_and_api_never_publish_env_values(self):
        facts=[{'interface':'fixture0','is_up':True,'ip':'192.0.2.1','netmask':'255.255.255.0'}]
        title,action=describe('LOCAL_INTERFACE_NOT_UNIQUE',facts,'fixture0','198.51.100.0/24')
        self.assertIn('nie należy',title);self.assertIn('192.0.2.0/24',action)
        self.assertIn('nie jest obecnie dostępne',describe('LOCAL_INTERFACE_NOT_UNIQUE',[],'gone','192.0.2.0/24')[0])
        self.assertNotIn('fake-secret',str(problem('fake-secret')))
        cfg=self.config();save_config(self.root,cfg['project_id'],cfg)
        with patch.dict('os.environ',{'FIXTURE_COMMUNITY':'fake-private-value'}):
            control=Controller(self.root,offline=True);self.addCleanup(control.close)
            app=create_app(self.root,controller=control)
            client=app.server.test_client();response=client.get('/_dash-layout',base_url='http://127.0.0.1:8050')
            body=response.get_data(as_text=True)
            self.assertNotIn('fake-private-value',body);self.assertIn('help-trigger',body)
            self.assertIn('aria-describedby',body);self.assertIn('Informacja:',body)
            self.assertIn('source-mode',body)
            loaded=lan.LanTests.callback(self,app,'..interface.value',{'project':cfg['project_id']},'project.value')
            self.assertEqual(loaded['source-mode']['value'],'combined')
            self.assertNotIn('fake-private-value',json.dumps(loaded))

    def test_friendly_projection_does_not_mutate_evidence_or_export(self):
        fixture=Fixture().basic();g=derive(fixture.data);before=copy.deepcopy(g)
        elements,_=project(g)
        labels=[e['data']['label'] for e in elements if 'source' not in e['data']]
        self.assertTrue(any('Ten komputer' in label for label in labels))
        self.assertTrue(any('Sieć lokalna' in label for label in labels))
        self.assertEqual(g,before)
        self.assertTrue(all(e['kind']=='logical_membership' for e in g['edges']))

    def test_malformed_advanced_data_is_readable_and_existing_port_is_preserved(self):
        """Test port preservation in device configuration (edge case handling)."""
        from mapper.ui.forms import seed_value
        from mapper.errors import MapperError

        # Test SSH profile port handling
        profiles = {'custom': {'type': 'ssh', 'user_env': 'REF_USER', 'known_hosts': '/fixture/known_hosts'}}

        # Port 161 (SNMP) with SSH profile should be accepted as-is
        row1 = seed_value('192.0.2.1', 'custom', 161, '', 'default', profiles)
        self.assertEqual(row1['port'], 161)

        # Port 22 (SSH) with SSH profile should be accepted
        row2 = seed_value('192.0.2.2', 'custom', 22, '', 'default', profiles)
        self.assertEqual(row2['port'], 22)

        # Malformed port should raise error
        with self.assertRaises(MapperError) as ctx:
            seed_value('192.0.2.3', 'custom', -1, '', 'default', profiles)
        self.assertEqual(ctx.exception.code, 'INVALID_PORT')

    def test_windows_launcher_uses_kit_metadata_and_never_reuses_rc2_revision(self):
        import importlib.util
        from pathlib import Path
        import sys,tempfile
        folder=Path(__file__).resolve().parents[2]/'packaging/standalone'
        with patch.object(sys,'path',[str(folder),*sys.path]):
            spec=importlib.util.spec_from_file_location('fixture_windows_kit',folder/'start_windows_kit.py')
            kit=importlib.util.module_from_spec(spec);spec.loader.exec_module(kit)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);repo=root/'repo';repo.mkdir()
            from mapper import __version__
            (root/'BUILD_KIT.json').write_text(json.dumps({'version':__version__,'source_revision':'fixture-plus-5b'}))
            with patch.object(kit,'ROOT',repo),patch.object(kit,'target',return_value='windows-x64'),patch.object(kit.subprocess,'run') as run:
                kit.main()
                self.assertEqual(run.call_count,2)
                argv=run.call_args.args[0]
                self.assertEqual(argv[-2:],['--source-revision','fixture-plus-5b'])
                self.assertNotIn('0.5.0rc2',' '.join(argv))
                self.assertEqual(argv[argv.index('--work')+1],str(root/'work'))
