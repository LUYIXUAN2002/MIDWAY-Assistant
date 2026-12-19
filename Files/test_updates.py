import hashlib,io,os,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch,MagicMock
import boot,updates

def fixture(version='1.04a',bundled=False,extra=''):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for name in ('Files/app.py','Files/boot.py','Files/updates.py','Files/run.cmd','Antiques.html'):
            z.writestr(name,'')
        z.writestr('Files/theme.py',f"VERSION='{version}'")
        if extra:z.writestr(extra,'bad')
        if bundled:z.writestr('Files/Runtime/python.exe','')
    return buf.getvalue()

class TestUpdates(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.folder=self.root/'.midway-updates'

    def stage(self,raw,bundled=False,expected=None):
        expected=expected or raw
        with patch.object(updates,'fetch',return_value=io.BytesIO(raw)):
            updates.stage(('1.04a','url',len(expected),hashlib.sha256(expected).hexdigest()),self.folder,bundled)

    def test_releases(self):
        names=['MIDWAY-Assistant-1.04a-'+n for n in ['Windows.zip','All-You-Can-Eat-Windows-x64.zip']]
        data=dict(tag_name='v1.04a',assets=[dict(name=n,size=100,digest='sha256:'+'a'*64,state='uploaded',
            browser_download_url=updates.WEB+'/download/v1.04a/'+n) for n in names])
        for bundled in (True,False):
            self.assertTrue(updates.release(data,'1.03z',bundled)[1].endswith(names[bundled]))
        self.assertIsNone(updates.release(data,'1.04a'))
        self.assertIsNone(updates.release(data,'1.10a'))
        self.assertIsNone(updates.release(dict(data,prerelease=True),'1.01b'))
        for key,val in [('browser_download_url','https://example.org/a'),('digest',None),('size',-1)]:
            with self.assertRaises(ValueError):
                updates.release(dict(data,assets=[dict(data['assets'][0],**{key:val})]),'1.01a',False)

    def test_validate_both_editions(self):
        for bundled in (True,False):
            self.folder=self.root/str(bundled)
            self.stage(fixture(bundled=bundled),bundled)
            self.assertEqual(boot.read(self.folder,'queued'),'1.04a')
            self.assertFalse(boot.read(self.folder,'current'))

    def test_broken_or_wrong_zip(self):
        raw=fixture()
        for bad in [raw[:-10],raw[:-1]+b'X']:
            with self.assertRaises(ValueError):self.stage(bad,expected=raw)
        for raw in [fixture(bundled=True),fixture('1.02a'),fixture(extra='../outside'),fixture(extra='..\\escape')]:
            with self.assertRaises(ValueError):self.stage(raw)
        self.assertFalse(boot.read(self.folder,'pending'))
        self.assertFalse((self.folder/'1.04a').exists())

    def test_failed_start_reverts(self):
        self.stage(fixture())
        boot.write(self.folder,'current','1.03h')
        prior=self.folder/'1.03h/Files'
        prior.mkdir(parents=True)
        (prior/'app.py').write_text('')
        with patch.dict(os.environ,{}),patch.object(boot.subprocess,'run',side_effect=[MagicMock(returncode=1),MagicMock(returncode=0)]) as run:
            boot.launch(self.folder,self.root)
            self.assertEqual(run.call_args.kwargs['cwd'],prior)
            self.assertEqual(boot.read(self.folder,'current'),'1.03h')
            self.assertFalse(boot.read(self.folder,'pending'))

    def test_trial_child_start(self):
        self.stage(fixture())
        files=self.folder/'1.04a/Files'
        (files/'boot.py').write_bytes(Path(boot.__file__).read_bytes())
        (files/'app.py').write_text('import boot;boot.ready()',encoding='utf8')
        with patch.object(boot.runpy,'run_path') as fallback:
            boot.launch(self.folder,self.root)
            fallback.assert_not_called()
        self.assertEqual(boot.read(self.folder,'current'),'1.04a')
        self.assertFalse(boot.read(self.folder,'pending'))

    def test_no_automatic_download_by_default(self):
        with patch.object(updates,'UPDATES',self.folder),patch.dict(os.environ,{'MIDWAY_FALLBACK':''}):
            u=updates.Updater(MagicMock(),lambda:False,MagicMock())
            u.run=MagicMock()
            u.channel.put(('checked',('1.04a','url',100,'digest')))
            u.poll()
            u.run.assert_not_called()
            u.choose('auto')
            u.run.assert_called_once_with(True,True)
            u.choose('manual')
            u2=updates.Updater(MagicMock(),lambda:False,MagicMock())
            self.assertEqual(u2.mode,'manual')
            with patch.object(u2,'run') as run:
                u2.startup()
                run.assert_not_called()

    def test_restart_guard_and_exit(self):
        self.stage(fixture())
        with patch.object(updates,'UPDATES',self.folder),patch.dict(os.environ,{'MIDWAY_FALLBACK':'','MIDWAY_TRIAL':''}):
            busy=MagicMock(return_value=True)
            restart=MagicMock(return_value=True)
            u=updates.Updater(MagicMock(),busy,MagicMock(),restart)
            u.apply_update(True)
            restart.assert_not_called()
            busy.return_value=False
            u.apply_update(True)
            restart.assert_called_once()
            u.apply_update(False)
            self.assertTrue(u.on_exit)
            self.assertFalse(boot.read(self.folder,'pending'))
            u.closing()
            self.assertEqual(boot.read(self.folder,'pending'),'1.04a')
            self.assertFalse(boot.read(self.folder,'queued'))
            restart.assert_called_once()

    def test_trial_deferred_handoff(self):
        self.stage(fixture())
        with patch.object(updates,'UPDATES',self.folder),patch.dict(os.environ,{'MIDWAY_TRIAL':'1.03i','MIDWAY_FALLBACK':''}):
            u=updates.Updater(MagicMock(),lambda:False,MagicMock())
            u.apply_update(False)
            u.closing()
            self.assertFalse(boot.read(self.folder,'pending'))
            self.assertTrue(boot.promote(self.folder))
            self.assertEqual(boot.read(self.folder,'pending'),'1.04a')

    def test_backup_record_only_after_ready(self):
        self.stage(fixture())
        boot.write(self.folder,'current','1.03i')
        boot.promote(self.folder)
        with patch.object(boot,'UPDATES',self.folder),patch.dict(os.environ,{'MIDWAY_TRIAL':'1.04a'}),patch('theme.VERSION','1.04a'):
            boot.ready()
        self.assertEqual(boot.read(self.folder,'previous'),'1.03i')
        self.assertEqual(boot.read(self.folder,'current'),'1.04a')

    def test_cleanup_protects_files(self):
        from maintenance import manifest,prune
        for v in ['1.03i','1.03j','1.03k','1.03l','1.03m','1.03n','1.03o']:
            buf=io.BytesIO(fixture(v))
            with zipfile.ZipFile(buf,'a') as z:manifest(z)
            raw=buf.getvalue()
            with patch.object(updates,'fetch',return_value=io.BytesIO(raw)):
                updates.stage((v,'url',len(raw),hashlib.sha256(raw).hexdigest()),self.folder,False)
        boot.write(self.folder,'previous','1.03m')
        boot.write(self.folder,'current','1.03n')
        (self.folder/'1.03i'/'saved.png').write_bytes(b'my map')
        (self.folder/'1.03j/Files/app.py').write_text('local changes')
        (self.folder/'1.03k/.midway-managed').unlink()
        prune(self.folder,'1.03n')
        self.assertFalse((self.folder/'1.03l').exists())
        for v in ('1.03i','1.03j','1.03k','1.03m','1.03n','1.03o'):
            self.assertTrue((self.folder/v/'Files/app.py').is_file())
        self.assertEqual((self.folder/'1.03i/saved.png').read_bytes(),b'my map')

class NetworkTests(unittest.TestCase):
    def test_secondary(self):
        import json
        from urllib.error import HTTPError
        name='MIDWAY-Assistant-1.04a-Windows.zip'
        data=dict(tag_name='v1.04a',assets=[dict(name=name,size=50,state='uploaded',
            digest='sha256:'+'b'*64,browser_download_url=updates.WEB+'/download/v1.04a/'+name)])
        for error in [TimeoutError(),HTTPError(updates.API,429,'limited',{},None),io.BytesIO(b'<html>')]:
            with patch.object(updates,'fetch',side_effect=[error,io.BytesIO(json.dumps(data).encode())]) as f,patch.object(updates,'release',side_effect=lambda d,v='1.03j':self.release_fn(d,v,False)):
                self.assertEqual(updates.check()[0],'1.04a')
                self.assertEqual(f.call_args.args,(updates.BACKUP,))
    release_fn=staticmethod(updates.release)

    def test_bad_secondary(self):
        with patch.object(updates,'fetch',side_effect=[TimeoutError(),io.BytesIO(b'{"tag_name":"v1.05a","assets":[]}')]):
            with self.assertRaises(ValueError):updates.check()
        self.assertIn('超时',updates.problem(TimeoutError()))

    def test_no_second_request_when_current(self):
        with patch.object(updates,'fetch',return_value=io.BytesIO(b'{"tag_name":"v1.02a"}')) as f:
            self.assertIsNone(updates.check())
            f.assert_called_once_with(updates.API)
