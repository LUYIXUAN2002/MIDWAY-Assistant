import unittest,ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock,patch
from catalog import results
import catalog,inventory,souvenirs,sideshow

class Layout(unittest.TestCase):
    def test_catalog_content(self):
        self.assertEqual(set(catalog.HEROES),set(range(10,41)))
        self.assertEqual(set(catalog.EFFECTS),set(catalog.ITEMS))
        for i,(en,zh) in catalog.EFFECTS.items():
            self.assertTrue(catalog.asset(i))
            self.assertRegex(en,'[A-Za-z]')
            self.assertRegex(zh,'[一-鿿]')
    def test_guide(self):
        self.assertEqual(len(results(0,'')),31)
        self.assertEqual(results(13,'鹰歌弓'),results(13,'Eaglesong'))
        self.assertIn(41,results(13,'鹰歌弓'))
        self.assertNotIn(51,results(13,''))
    def test_same_window(self):
        src=Path(__file__).with_name('app.py').read_text(encoding='utf8')
        for f in ('app.py','inventory.py','catalog.py'):
            text=Path(__file__).with_name(f).read_text(encoding='utf8')
            for unwanted in ('tk.Toplevel(', 'webbrowser.open(', 'os.startfile(', 'user.SetWindowPos('):
                if f=='catalog.py' and unwanted=='webbrowser.open(':continue
                self.assertNotIn(unwanted,text)
        nodes=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name in ('change_view','layout','dismiss_map')]
        env={s:MagicMock() for s in 'root close_map heading body mini dock shuffle_host home item_action action reset_btn save_btn settings_btn shuffle_button bar viewport items_button souvenir_button guide_button inside status audio field selection inventory_area showmap panel'.split()}
        env.update(mode='',map_dismissed=False,active=False,saved=None,selected=None,inventory_window=None,guide_view=None,ORANGE='orange',WHITE='white',NAVY='navy',INK='black')
        env['root'].winfo_screenheight.return_value=1080
        env['field'].winfo_reqheight.return_value=140
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'app.py','exec'),env)
        with patch.object(inventory,'panel') as inv,patch.object(catalog,'panel') as guide:
            change=env['change_view']
            env['layout']()
            env['home'].pack.assert_called_once()
            env['item_action'].pack.assert_called_once()
            env['action'].pack.assert_not_called()
            change('shuffle')
            env['action'].pack.assert_called_once()
            change('shuffle')
            self.assertEqual(env['mode'],'')
            change('guide')
            inv.assert_not_called()
            change('guide')
            self.assertEqual(env['mode'],'')
            change('items')
            env['shuffle_host'].pack_forget.assert_called()
            change('shuffle')
            inv.return_value.destroy.assert_not_called()
            change('shuffle')
            self.assertEqual(env['mode'],'items')
            import event_tools
            with patch.object(event_tools,'panel') as events:
                change('events')
                self.assertEqual(env['mode'],'events')
                events.return_value.pack.assert_called_once()
                change('events')
                events.return_value.destroy.assert_called_once()
                self.assertEqual(env['mode'],'items')
            with patch.object(sideshow,'panel') as test:
                change('test')
                self.assertEqual(env['mode'],'test')
                change('test')
                test.return_value.destroy.assert_called_once()
                self.assertEqual(env['mode'],'items')
            env['active']=True
            env['layout']()
            env['mini'].pack.assert_called()
            env['dock'].pack.assert_called()
            change('guide')
            with patch.object(souvenirs,'panel') as souvenir:
                change('souvenirs')
                self.assertEqual(env['mode'],'souvenirs')
                change('souvenirs')
                souvenir.return_value.destroy.assert_called_once()
            self.assertEqual(env['mode'],'items')
            inv.assert_called_once()
            inv.return_value.destroy.assert_not_called()
            env.update(active=False,saved=True)
            env['layout']()
            env['showmap'].assert_called()
            env['close_map'].pack.assert_called_once()
            env['dismiss_map']()
            self.assertTrue(env['map_dismissed'])
            env['showmap'].reset_mock()
            change('guide')
            env['showmap'].assert_not_called()
            self.assertTrue(env['saved'])
            change('shuffle')
            env['showmap'].assert_called_once()
            env['dismiss_map']()
            self.assertEqual(env['mode'],'items')
            inv.return_value.destroy.assert_not_called()
            change('items')
            inv.return_value.destroy.assert_called_once()
            self.assertEqual(env['mode'],'')
