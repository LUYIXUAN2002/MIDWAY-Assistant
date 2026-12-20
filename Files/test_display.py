import os
import unittest
from unittest.mock import MagicMock,patch
from types import SimpleNamespace
from live import paint_live
from rewardmap import snapshot,render

class Display(unittest.TestCase):
    def test_only_changed_tiles_redraw(self):
        canvas=MagicMock()
        canvas.tiles=None
        cells=[(i%6,i//6,'GB','yellow',False) for i in range(24)]
        paint_live(canvas,cells,340,180)
        canvas.reset_mock()
        paint_live(canvas,cells,340,180)
        canvas.coords.assert_not_called()
        cells[0]=(.5,.5,'GB','yellow',False)
        paint_live(canvas,cells,340,180)
        self.assertEqual(canvas.coords.call_count,2)
        canvas.create_text.assert_not_called()

    def test_compact_snapshot(self):
        w=SimpleNamespace(rewards=[(None,'book',True)]*24)
        board=snapshot(w,'START')
        w.rewards.clear()
        self.assertEqual(board[1],(('book',True),)*24)
        self.assertEqual(render(board).size,(1080,700))

    @unittest.skipUnless(os.name=='nt','Windows UI')
    def test_windows_views(self):
        import tempfile,tkinter as tk
        from pathlib import Path
        from PIL import Image
        with patch.object(tk.Tk,'mainloop'):
            import app
        try:
            app.root.update_idletasks()
            self.assertTrue(app.home.winfo_manager())
            self.assertFalse(app.action.winfo_manager())
            self.assertIsNone(app.inventory_window)
            import selection
            display=dict(left=0,top=0,width=1280,height=720)
            app.settings_btn.invoke()
            dlg=app.root.pack_slaves()[0]
            self.assertFalse(app.home.winfo_manager())
            self.assertFalse(any(isinstance(c,tk.Toplevel) for c in app.root.winfo_children()))
            def walk(w):
                for child in w.winfo_children():
                    yield child
                    yield from walk(child)
            next(b for b in walk(dlg) if isinstance(b,tk.Button) and b.cget('text')=='Updates 更新').invoke()
            app.root.update_idletasks()
            self.assertEqual(set(app.updater.buttons),{'manual','notify','auto'})
            app.updater.pending='1.04b'
            app.updater.paint()
            self.assertTrue(app.updater.choices.winfo_manager())
            self.assertEqual(len(app.updater.choices.winfo_children()),2)
            app.updater.pending=''
            app.updater.back.invoke()
            def click(prefix):
                next(b for b in walk(dlg) if isinstance(b,tk.Button) and b.cget('text').startswith(prefix)).invoke()
            from unittest.mock import patch as mock_patch
            import overlay
            with tempfile.TemporaryDirectory() as tmp,mock_patch.object(overlay,'PREF',Path(tmp)/'opacity.txt'):
                self.assertEqual(overlay.load_opacity(),85)
                entry=next(e for e in walk(dlg) if isinstance(e,tk.Entry))
                entry.delete(0,'end')
                entry.insert(0,'72%')
                click('Monitor area')
                self.assertEqual(overlay.load_opacity(),72)
                click('Full screen')
                click('Shortcuts')
                click('‹')
                click('‹')
            self.assertTrue(app.home.winfo_manager())
            import catalog,webbrowser
            with patch.object(webbrowser,'open',return_value=True) as browser:
                app.guide_button.invoke()
                guide=app.guide_view
                browser.assert_not_called()
                next(b for b in walk(guide) if isinstance(b,tk.Button) and b.cget('text').startswith('Open in browser')).invoke()
                self.assertTrue(browser.call_args.args[0].endswith('/Antiques.html'))
                def pick(title):
                    next(b for b in walk(guide) if isinstance(b,tk.Button) and title in b.cget('text')).invoke()
                pick('Item tree')
                pick('All items')
                pick('Trident')
                pick('Sange\n')
                pick('Trident')
                pick('Route')
                pick('Antiques 古董')
                pick('All heroes /')
                def scroll_grid(count):
                    app.root.update_idletasks()
                    tiles=[b for b in walk(guide) if isinstance(b,tk.Button) and b.winfo_manager()=='grid']
                    self.assertEqual(len(tiles),count)
                    self.assertTrue(all(b.cget('image') for b in tiles))
                    app.viewport.yview_moveto(0)
                    tiles[0].event_generate('<MouseWheel>',delta=-120)
                    app.root.update()
                    self.assertGreater(app.viewport.yview()[0],0)
                    app.viewport.yview_moveto(1)
                    app.root.update_idletasks()
                    self.assertLess(tiles[-1].winfo_rooty(),app.viewport.winfo_rooty()+app.viewport.winfo_height())
                    tiles[-1].event_generate('<MouseWheel>',delta=120)
                    app.root.update()
                    self.assertLess(app.viewport.yview()[1],1)
                scroll_grid(32)
                pick('All heroes\n')
                pick('Apex /')
                scroll_grid(31)
                pick('‹ Back')
                pick('All heroes /')
                pick('Crystal Maiden')
                pick('Apex /')
                pick('Apex\n')
                pick('Details')
                self.assertTrue(any(isinstance(b,tk.Label) and 'primary attribute' in b.cget('text') for b in walk(guide)))
                pick('Details')
                app.guide_button.invoke()
            app.souvenir_button.invoke()
            guide=app.guide_view
            guide.detect(34,(22,),('cards',(173,115,0)))
            self.assertTrue(any(isinstance(b,tk.Label) and '54.0%' in b.cget('text') and '43.6%' in b.cget('text') for b in walk(guide)))
            self.assertTrue(any(isinstance(b,tk.Label) and '40.7% / 55.5%' in b.cget('text') for b in walk(guide)))
            self.assertTrue(any(isinstance(b,tk.Label) and '29 in pool' in b.cget('text') for b in walk(guide)))
            pick('Techies')
            scroll_grid(32)
            pick('Crystal Maiden')
            app.root.update_idletasks()
            offers=[b for b in walk(guide) if isinstance(b,tk.Button) and b.cget('text').startswith('+ ')]
            self.assertEqual(len(offers),31)
            self.assertTrue(all(b.cget('image') for b in offers))
            offers[0].invoke()
            pick('Compare 对比 (1)')
            pick('Back 返回')
            app.souvenir_button.invoke()
            import inventory,mss,time,hero_reader
            game=dict(width=2048,height=1152,left=0,top=0)
            def grab(rect):
                im=Image.new('RGB',(rect['width'],rect['height']),(32,31,30))
                if rect['height']>50:
                    for j,i in enumerate((45,109,208,62,75,43)):
                        im.paste(inventory.thumbnail(i).resize((65,47)),(25+70*(j%3),3+52*(j//3)))
                return SimpleNamespace(rgb=im.tobytes(),size=im.size)
            with patch.object(app,'inventory_area',return_value=game),patch.object(mss,'MSS' if hasattr(mss,'MSS') else 'mss') as cap,patch.object(hero_reader,'identify',return_value=34):
                cap.return_value.__enter__.return_value.grab.side_effect=grab
                app.item_action.invoke()
                until=time.monotonic()+9
                while time.monotonic()<until:
                    app.root.update()
                    labels=[str(z.cget('text')) for z in walk(app.inventory_window) if isinstance(z,tk.Label) and z.winfo_ismapped()]
                    if any('Apex' in x for x in labels) and any('Matched 已匹配 6/6' in x for x in labels):break
                    time.sleep(.04)
                else:self.fail(str(labels))
                inv=app.inventory_window
                next(b for b in walk(inv) if isinstance(b,tk.Button) and 'Null Talisman' in b.cget('text')).invoke()
                self.assertEqual(app.mode,'bag_tree')
                guide=app.guide_view
                pick('Vambrace')
                self.assertTrue(any(isinstance(b,tk.Button) and '1/2' in b.cget('text') for b in walk(guide)))
                self.assertTrue(any(isinstance(b,tk.Label) and '1,495 G' in b.cget('text') for b in walk(guide)))
                pick('Bag 背包')
                self.assertIs(inv,app.inventory_window)
                app.stage_name='FINAL'
                app.saved=('FINAL',(('goldB',False),)*24)
                app.finish('FINAL','GB A1')
                self.assertTrue(app.close_map.winfo_manager())
                app.close_map.invoke()
                self.assertIs(inv,app.inventory_window)
                self.assertFalse(app.shuffle_host.winfo_manager())
                app.guide_button.invoke()
                self.assertFalse(app.shuffle_host.winfo_manager())
                app.shuffle_button.invoke()
                self.assertTrue(app.close_map.winfo_manager())
                app.close_map.invoke()
                self.assertIs(inv,app.inventory_window)
                self.assertFalse(app.shuffle_host.winfo_manager())
                app.reset()
                self.assertEqual(app.mode,'items')
                app.item_action.invoke()
            app.shuffle_button.invoke()
            app.root.update_idletasks()
            self.assertTrue(app.action.winfo_manager())
            self.assertFalse(app.home.winfo_manager())
            for item in app.panel.find_all():
                if app.panel.type(item)=='text':
                    x,y,r,b=app.panel.bbox(item)
                    self.assertGreaterEqual(x,0)
                    self.assertLessEqual(r,396)
                    self.assertLessEqual(b,257)
            app.active=True
            app.layout()
            app.waiting()
            app.root.update_idletasks()
            app.stage_name='PARTIAL • Amber uncertain 橙框待确认'
            app.saved=(app.stage_name,(('goldB',True),)*24)
            app.original=('START 初始布局',(('book',False),)*24)
            app.finish(app.stage_name,'GB A2')
            app.root.update_idletasks()
            app.switch_map()
            self.assertTrue(app.showing_start)
            with tempfile.TemporaryDirectory() as tmp:
                file=Path(tmp)/'map.png'
                with patch.object(app.filedialog,'asksaveasfilename',return_value=str(file)):
                    app.save()
                with Image.open(file) as pic:self.assertEqual(pic.size,(1080,1400))
            result=app.saved
            app.close_map.invoke()
            self.assertTrue(app.home.winfo_manager())
            self.assertFalse(app.shuffle_host.winfo_manager())
            self.assertIs(app.saved,result)
            app.shuffle_button.invoke()
            self.assertTrue(app.close_map.winfo_manager())
            app.reset()
            self.assertFalse(app.close_map.winfo_manager())
            self.assertIsNone(app.saved)
        finally:
            app.quit_now.set()
            app.speech.put(None)
            app.root.destroy()
