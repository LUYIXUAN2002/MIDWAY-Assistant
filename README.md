# SHUFFLE-Traker 1.02a

Windows x64 • Dota 2 Midway of Madness / 迷乱奇境

## Start here / 快速开始

[Download SHUFFLE-Traker for Windows x64 · 下载 Windows 版](https://github.com/LUYIXUAN2002/SHUFFLE-Traker/raw/refs/heads/main/SHUFFLE-Traker-1.02a-Windows.zip)

| Step | English | 简体中文 |
| --- | --- | --- |
| 1 | Install [Python 3.12 for Windows](https://www.python.org/downloads/windows/) with pip and Tk. Stay online for first-time setup. | 安装 [Windows 版 Python 3.12](https://www.python.org/downloads/windows/)，保留 pip 和 Tk 组件。首次启动需要联网安装依赖。 |
| 2 | Extract the entire ZIP. Double-click **SHUFFLE-Traker.exe** with the blue and orange box icon. Keep **Files** and **Antiques.html** beside it. | 完整解压 ZIP，双击蓝橙色宝箱图标 **SHUFFLE-Traker.exe**。请勿单独移动程序，保留同目录下的 **Files** 文件夹和 **Antiques.html**。 |
| 3 | Use borderless windowed mode. Move the tracker to the game monitor, clear of the boxes, hero name and inventory. | 推荐使用无边框窗口模式。把追踪器放到游戏所在的显示器上，避免遮挡箱子、英雄名称和底部物品栏。 |
| 4 | Open **Items 背包** for live builds. Select **古董图鉴** to search recipes in English or Chinese. | 点击 **背包** 自动识别英雄和六格主物品栏，查看推荐合成路线。点击 **古董图鉴** 可用中英文搜索配方。 |
| 5 | Click **纪念品胜率**, confirm your hero, and choose **Picked win %**. Click the names of your offered souvenirs, then **Compare**. | 点击 **纪念品胜率**，确认英雄，选择 **选取胜率**。依次点选游戏中出现的纪念品名称，再点 **对比**。 |
| 6 | For Mystery Shuffle, click **Start Shuffle** before the rewards appear. Keep the camera still through **BEGIN**. Click the map to switch views, then **Save** to export a PNG. | 玩猜箱子时，在奖励出现前点击 **Start Shuffle**。保持镜头不动，直至出现英文 **BEGIN**。点击地图切换初始位置和预测结果，点击 **Save** 保存 PNG。 |

No shortcut is assigned by default. **Settings → Shortcuts / 快捷键** lets you set your own. 默认不绑定快捷键，可在设置中自行配置。

## Souvenir win rates / 纪念品胜率

While **Items 背包** is active, the panel follows the detected hero. Otherwise choose one in the dropdown. Search by English or Chinese name. Select each offered item across pages or searches, then compare. **Clear** starts a new comparison. The tracker does not read the offer cards automatically.

开启背包后，纪念品面板会跟随识别到的英雄。也可以手动选择英雄。支持跨页、中英文搜索和多选。请手动点选本次候选项，再点击 **对比**。下次选择前点 **清空**。

| Measure / 指标 | Meaning / 含义 |
| --- | --- |
| Held win % / 持有胜率 | Win rate in games where the hero held the souvenir. The count is games held. 持有该纪念品的对局胜率，局数为持有对局数。 |
| Picked win % / 选取胜率 | Reported win rate after taking an offer. The counts shown are offers and the percentage taken. Exact pick counts are unavailable. 从候选项中选取后的胜率。提供次数和选取比例分开显示，提供次数不等于实际选取次数。 |
| Core, Flex, Exclusive / 常规、弹性、专属 | Core and flex are pool labels. Exclusive means listed for only one hero in this snapshot. 常规与弹性表示所属池。专属表示本次数据中仅一个英雄有此项。 |
| — | No recorded rate for this metric. Excluded from the highest rate. 缺少对应统计，不计入最高胜率。 |

This offline snapshot covers 953 hero and souvenir pairs across 31 heroes, including 749 pairs with pick statistics. A high rate can reflect stronger teams, difficulty, when an item became available, or a small sample. It does not estimate the change in your chance of winning. Close rates may be indistinguishable. The panel does not estimate drop probabilities.

离线数据覆盖 31 位英雄，共 953 组英雄与纪念品组合，其中 749 组有选取统计。队伍实力、游戏难度、获得时机和样本量均会影响胜率。历史排名仅供参考，不能预测本局胜负，也不代表掉落概率。

Data collected December 19, 2026 from [DotaTrack hero pools and rates](https://dotatrack.com/dark-carnival/guide/souvenirs?f=offered&hero=crystal_maiden), based on [dc-build-brain replay statistics](https://github.com/madonchik123/dc-build-brain). Hero pages may have different refresh times. [English names](https://dotacounterpick.com/midway-of-madness/souvenirs) and [Chinese names](https://dotacounterpick.com/zh/midway-of-madness/souvenirs) are paired by item. Per-hero source URLs are in Files/souvenirs.json.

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
