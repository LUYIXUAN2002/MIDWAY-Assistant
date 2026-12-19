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
            selection.choose(app.root,display,None,lambda area:None,lambda dlg:None,updater=app.updater)
            dlg=next(c for c in app.root.winfo_children() if isinstance(c,tk.Toplevel))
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
            dlg.destroy()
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
            app.reset()
            self.assertIsNone(app.saved)
        finally:
            app.quit_now.set()
            app.speech.put(None)
            app.root.destroy()
