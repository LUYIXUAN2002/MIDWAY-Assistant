# SHUFFLE-Traker

[Download the Windows ZIP](https://github.com/LUYIXUAN2002/SHUFFLE-Traker/raw/refs/heads/main/SHUFFLE-Traker-1.01g-Windows.zip)

**Version 1.01g · Windows x64 · Dota 2 Mystery Shuffle**

SHUFFLE-Traker reads the visible rewards during **REMEMBER**, follows the covered boxes, and estimates where the rewards land on a 4 × 6 map. It stops when it detects the English **BEGIN** banner.

## One window · 单窗口

**Items 背包** replaces the empty reward area. Click it again to stop the inventory scan. **古董图鉴** opens the recipe tree in the same space. Click it again to return. If the inventory was already active, it keeps checking items while you browse. Opening the guide alone does not start capture.

**Start Shuffle** keeps the live map above the open panel. The result stays there after the shuffle ends. Scroll the lower panel for more details. Reset clears the shuffle result and leaves your inventory open. The tracker stays where you put it.

点击 **背包** 在主窗口查看实时配件和合成推荐。点击 **古董图鉴** 在原位置查看配方，再次点击返回。洗牌时上方显示移动地图，下方保留背包或图鉴。洗牌结束后可点击地图切换初始和最终布局。

## Settings · 快捷键

All shortcuts are unassigned initially. In **Settings → Shortcuts / 快捷键**, choose your own keys and optional modifiers. Select the dash to remove a binding, then save. Settings are stored locally under %LOCALAPPDATA%/SHUFFLE-Traker/keys.json. Shortcuts apply only while the tracker window has focus. No global game keys are registered.

默认不设置快捷键。在设置中点击 **Shortcuts / 快捷键**，自行选择按键组合后保存。选择横线可取消单项绑定。快捷键仅在本程序窗口获得焦点时生效。

## Live inventory · 实时背包

**Open SHUFFLE-Traker.exe and click Items 背包**. Inventory stays closed until you open it. Start Shuffle controls only the mystery boxes. No slot selection is needed. Use borderless windowed mode and the standard bottom HUD. Keep the tracker clear of the game inventory and boxes.

The tracker checks the six equipped slots every 250 ms, skipping repeat recognition on unchanged frames between periodic checks. Two consistent readings confirm a change. It follows the Dota 2 client area when the foreground window is named Dota 2. Otherwise it initially uses the selected game frame or the tracker's monitor. For a replay in a browser, use full screen.

- **➜** shows a possible Antique or event component. Each suggestion uses the same inventory independently.
- **✓** shows the parts you have. **+** shows what you still need. Scroll costs include intermediate recipes. Check your gold and scrolls in the game.
- Auto reads the English or Simplified Chinese hero name above the portrait. Once confirmed, both names appear and recipes are filtered. If the label is unreadable, results may cover all heroes. Pick a hero to override, or select Auto to resume detection.
- A dash means empty or unknown. Click a slot to correct it. A correction clears when the recognized item changes. Unpin clears all corrections.
- Pause holds the map. Closing the panel stops inventory capture. Click Items in the main window to reopen it.

点击 **Items 背包**，开启后自动检测底部六格主物品栏，无需框选。启动时默认不弹出背包。每隔约 0.25 秒检查一次，连续两次识别一致后更新合成图。绿色勾号表示已有配件，加号表示缺少的配件。卷轴费用包含中间配件的卷轴，请在游戏中确认金币。自动识别头像上方的中文或英文英雄名，确认后显示双语名称并筛选配方。手动选择可锁定英雄，选择“自动识别”恢复检测。再次点击背包即可关闭检测。

The six slots and each build show item art beside the bilingual names. Green checks mark owned parts. Orange plus signs mark missing parts. The tracker uses Dota item images from Steam, including the same Dagon 5 image for Devil’s Will. The item name distinguishes those two. No changes to the Dota installation are required.

背包格子和合成路线同时显示物品图标和中英文名称。绿色勾号表示已有配件，橙色加号表示缺少的配件。首次加载需要联网，图片缺失时仍显示文字。

On first use the inventory panel requests 60 reference icons and additional Antique and recipe icons from Steam's CDN and caches successful downloads under %LOCALAPPDATA%/SHUFFLE-Traker/icons. No screenshots are sent. If downloads fail, enter items by clicking slots. Only ingredients used in the guide are recognized. Cooldowns, overlays, nonstandard HUDs and alternate icons can cause mistakes. The scanner compares live and replay layouts. Matched counts recognized recipe parts, while Icons counts downloaded templates. Unmatched slots show a live crop. The boots fallback uses a visual fingerprint from a supplied HUD screenshot. Tests include that example at six sizes and synthetic inventory sequences. Live Windows capture and recognition require validation.

## Antiques · 古董图鉴

Open **古董图鉴**. You can also open **Antiques.html** directly in your browser without installing Python. The guide’s text, search and recipes work offline. Images load from Steam when available, using the browser’s own cache.

The embedded guide shows both languages. The standalone HTML also lets you choose English or 简体中文. Filter by hero and search by item or ingredient in either language. Select a result to see its components, total cost and eligible heroes. Pick one route at each fork. Check off items as you buy them. Check marks last until you close or refresh the page.

点击 **古董图鉴**。也可以直接打开 **Antiques.html**，无需安装 Python。选择英雄后，用中文或英文搜索古董或配件。选择一种合成路线，勾选已有物品。总价已含卷轴，刷新或关闭页面会清空勾选记录。

Includes 26 Antiques and 5 event components. Standard shop items appear as individual ingredients. The tracker passes the current hero when opening the guide. Opening the HTML directly uses manual selection. The guide uses a fixed [English](https://dotacounterpick.com/midway-of-madness/antiques) and [Chinese](https://dotacounterpick.com/zh/midway-of-madness/antiques) recipe snapshot checked December 15, 2026. Check the in-game shop after updates.

## Start here

1. Install [Python 3.12 for Windows](https://www.python.org/downloads/windows/) with pip and Tk. The first launch needs internet access to install dependencies.
2. Extract the entire ZIP into a writable folder. **Double-click SHUFFLE-Traker.exe**, the blue and orange box with swords. Keep the Files folder beside it.
3. Move the tracker to the monitor showing the game or replay. Keep it away from the boxes.
4. Click **Start Shuffle** before the rewards appear. Keep the camera still and the entire game visible through BEGIN.
5. Click the finished map to switch between the starting rewards and estimated destinations. Click **Save** after the shuffle to save the maps as a PNG.

## Read the map

Rows run from A at the top to D at the bottom. Columns run from 1 on the left to 6 on the right. For example, **C2** means the third row and second column.

| Code | Reward |
| --- | --- |
| GB | Big gold bag, 500 |
| GS | Small gold bag, 150 |
| BO | Book |
| HA | Red heart, extra life |
| ? | Reward unknown |

An amber border marks an uncertain prediction. Other cells can also be wrong.

## Choose the capture area

Open **Settings** while stopped. **Full screen** is the default. For a windowed replay, choose **Select area** and drag around the entire game image. To set an exact size, enter width and height in pixels first, then click the top-left corner. Include the banner above the boxes. A steady 16∶9 view works best.

**Stop** keeps the latest map. **Reset** clears both maps and keeps the capture area for this session. Press **Start** for a fresh round.

## Troubleshooting

| Symptom | What to try |
| --- | --- |
| No map or stuck scanning | Check the monitor and capture area. Rewind until before the reveal and start again. |
| Wrong gold size or missing rewards | Compare the starting map with the reveal. Use a clear video at its original aspect ratio and avoid covering the items. |
| Correct start but wrong destinations | Keep playback smooth and the camera still. Heroes, effects and overlapping boxes can break tracking. |
| The replay is paused | The tracker checks for the English PLAYBACK PAUSED banner. If you seek or rewind, reset and restart before the reveal. |
| Launcher fails | Check that Files is beside the EXE. Run Files/run.cmd to see setup errors. Check Python, pip, Tk and network access. |

## How it works

The Windows launcher starts Files/run.cmd. It creates a local Python environment and installs NumPy, Pillow, OpenCV and MSS. The Python source, reward classifiers and detection templates are in Files. The tracker processes screen pixels locally and does not record video automatically or read game memory.

The classifiers were fitted to a small set of examples. Final destinations are estimates. Check [the testing notes](Files/README.txt) for limitations and earlier replay results. The Windows launcher still needs live Windows verification.

This independent project is unaffiliated with Valve. Use it only where permitted.
