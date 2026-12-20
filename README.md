# MIDWAY Assistant / 迷乱奇境助手 1.03x

<a href="https://github.com/LUYIXUAN2002/MIDWAY-Assistant/releases/download/v1.03x/MIDWAY-Assistant-1.03x-All-You-Can-Eat-Windows-x64.zip"><img src="./docs/all-you-can-eat.svg" width="440" alt="Download All You Can Eat · 下载自助餐版"></a>

**[Download All You Can Eat · No Python installation / 下载自助餐版 · 无需安装 Python](https://github.com/LUYIXUAN2002/MIDWAY-Assistant/releases/download/v1.03x/MIDWAY-Assistant-1.03x-All-You-Can-Eat-Windows-x64.zip)**

<a href="https://github.com/LUYIXUAN2002/MIDWAY-Assistant/releases/download/v1.03x/MIDWAY-Assistant-1.03x-Windows.zip"><img src="./docs/a-la-carte.svg" width="440" alt="Download À La Carte · Requires Python / 下载单点版 · 需安装 Python"></a>

**[Download À La Carte · Python required / 下载单点版 · 需安装 Python · 3.5 MB](https://github.com/LUYIXUAN2002/MIDWAY-Assistant/releases/download/v1.03x/MIDWAY-Assistant-1.03x-Windows.zip)**

[Download Python 3.12.10 for Windows x64 / 下载 Python 3.12.10 官方安装包](https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe) · [Official page / 官网](https://www.python.org/downloads/release/python-31210/)

**Windows x64** — Right-click the ZIP → **Extract All** → open the folder → double-click **MIDWAY Assistant.exe**. Keep the whole folder together.  
**Windows 64 位** — 右键 ZIP → **全部解压缩** → 打开解压后的文件夹 → 双击 **MIDWAY Assistant.exe**。请保留整个文件夹。

**[Installation and first round / 下载安装与第一局使用说明](START-HERE.txt)**

The setup console closes when it starts the windowed app. A first-time Python install can take longer. If an older launcher still shows a console, extract this release in a fresh folder. / 启动窗口版助手后，安装命令窗口会自动关闭。首次安装依赖可能需要更长时间。旧启动器如仍显示命令窗口，请将新版完整解压到新文件夹。

## Updates / 软件更新

**Cannot check GitHub in 1.03i?** Download the same edition above, extract to a new folder and open MIDWAY Assistant.exe. Keep the old folder until you have checked your settings and maps. From 1.03j the app also checks a release manifest if the API fails. If both fail, choose **Open releases**.

**1.03i 无法检查更新？** 在上方下载相同类型的版本，完整解压到新文件夹，打开 MIDWAY Assistant.exe。确认设置和地图前请保留旧文件夹。从 1.03j 开始，主接口失败时会自动读取备用更新清单。如果仍然失败，可点击**打开发布页**。

**Install 1.03x once** if you are on 1.03g or earlier. Extract the entire ZIP to a writable folder. Keep opening the original **MIDWAY Assistant.exe**. Choose **Settings → Updates**.

**1.03g 及更早版本请先手动安装一次 1.03x**。将整个压缩包解压到可写文件夹，以后仍双击原来的 **MIDWAY Assistant.exe**。打开**设置 → 更新**。

| Mode / 模式 | English | 简体中文 |
| --- | --- | --- |
| Check at startup / 启动时检查 | Default. Checks GitHub for a stable release. An orange dot on Settings indicates news. Choose **Download update** to install. | 默认仅在启动时查询 GitHub 稳定版。设置按钮出现橙色提示时，进入更新页面点击**下载更新**。 |
| Auto-update / 自动更新 | Downloads the same edition while idle. Choose when to restart once the download is ready. | 空闲时自动下载同一版本类型。下载就绪后选择何时重启。 |
| Manual only / 仅手动检查 | No automatic update requests. Select **Check now** when needed. | 不自动检查。需要时点击**立即检查**。 |

**Already using 1.03h?** Check for updates and download 1.03x. Close and reopen the app once. The following options appear for future updates under **Settings → Updates**.

**正在使用 1.03h？** 检查更新并下载 1.03x，关闭并重新打开一次应用。之后有新版下载就绪时，**设置 → 更新**会显示以下选项。

- **Restart Now / 立即重启** — Stop monitoring and save any map you want to keep first. The assistant reopens automatically. 请先停止监测并保存需要的地图，助手会自动重新打开。
- **Update on Exit / 退出后更新** — Keep playing. Close the app normally and open the same EXE next time. 继续游戏，正常退出，下次打开原程序时启用新版。

After a successful startup, the assistant keeps the original installation and one previous managed update for recovery. Older managed folders are cleaned only when all files match the package manifest. Folders with added or edited files are skipped.

新版窗口成功打开后，助手保留原始安装目录及上一个受管理的更新版本，用于恢复。只清理与安装清单完全一致的更早更新目录。包含新增或修改文件的目录会保留。

Updates use GitHub release metadata and SHA-256 checksums. No screenshots or inventory data are sent to check for updates. Stop Items and Shuffle to let queued downloads proceed. Keep the hidden `.midway-updates` folder with the app. If the new window cannot initialize, the launcher tries the previous version. A shortcut should point to the original EXE.

更新通过 GitHub 发布信息和 SHA-256 校验文件。检查更新不会上传截图或背包数据。停止背包识别和洗牌后即可继续下载。请保留应用目录下的 `.midway-updates` 文件夹。新版窗口无法初始化时，启动器会尝试恢复旧版。快捷方式请指向原来的 EXE。

## Start here / 快速开始

Windows x64 • Dota 2 Midway of Madness / 迷乱奇境

| Step 步骤 | English | 简体中文 |
| --- | --- | --- |
| 1 | À La Carte only — Open the Python installer above. Select **Add python.exe to PATH → Install Now**. Keep pip and Tk. Stay online for the first launch. | 仅单点版需要安装 Python。打开上面的安装包，勾选 **Add python.exe to PATH**，点击 **Install Now**。保留 pip 和 Tk，首次启动需要联网。 |
| 2 | Right-click the ZIP → **Extract All → Extract**. Open the new folder. Double-click **MIDWAY Assistant.exe** with the blue and orange box icon. Keep **Files** and **Antiques.html** beside it. | 右键 ZIP → **全部解压缩 → 提取**。打开新文件夹，双击蓝橙色宝箱图标 **MIDWAY Assistant.exe**。请勿单独移动程序，保留同目录下的 **Files** 文件夹和 **Antiques.html**。 |
| 3 | Use borderless windowed mode. Move the tracker to the game monitor, clear of the boxes, hero name and inventory. | 推荐使用无边框窗口模式。把追踪器放到游戏所在的显示器上，避免遮挡箱子、英雄名称和底部物品栏。 |
| 4 | Select **Check Items** on the home page. **Antiques** opens the recipe guide. | 首页点击**开始识别**，自动识别英雄和底部六格物品。点击**古董图鉴**查看合成路线。 |
| 5 | Click **Souvenir win rates 纪念品胜率**, confirm your hero, and choose **Picked win %**. Click the names of your offered souvenirs, then **Compare**. | 点击 **纪念品胜率**，确认英雄，选择 **选取胜率**。依次点选游戏中出现的纪念品名称，再点 **对比**。 |
| 6 | For Mystery Shuffle, click **Shuffle → Start Shuffle** before the rewards appear. Keep the camera still through **BEGIN**. Click the map to switch views, then **Save** to export a PNG. | 玩猜箱子时，在奖励出现前点击 **洗牌 → 开始洗牌**。保持镜头不动，直至出现英文 **BEGIN**。点击地图切换初始位置和预测结果，点击 **保存** 保存 PNG。 |

## Visibility and opacity / 显示与不透明度

Press **[** once to hide the window and again to restore it, even while the game has focus. Tracking continues while hidden. You can also restore the app from the taskbar. In **Settings**, drag the round **Opacity** handle or type a percentage and press Enter. New users start at 85%. The range is 20–100%. The app remembers your setting.

按一下 **[** 隐藏窗口，再按一次恢复，游戏在前台时也可使用。隐藏后会继续追踪，也可以从任务栏恢复。在**设置**中拖动圆形滑块，或直接输入百分比后按回车。首次使用默认 85%。范围为 20% 至 100%，设置会自动保存。

**Settings → Shortcuts → Show / Hide** changes the only default binding. Click **Record**, press **Insert** or a combination such as **Ctrl+F8**, then click **Done**. The button returns to **Record** and the saved shortcut stays visible. Repeating the same shortcut also confirms it. Click **Done** without pressing a key to keep the old setting. **Clear** disables the shortcut. This key works globally and still reaches other programs, including game chat. Close settings before using it. Other actions start unassigned and work only in the tracker. Preferences are stored under `%LOCALAPPDATA%/SHUFFLE-Traker`.

进入**设置 → 快捷键 → 显示或隐藏**可修改唯一的默认快捷键。点击 **Record**，按下 **Insert** 或 **Ctrl+F8** 等组合键，再点击 **Done**。按钮恢复为 **Record**，旁边保留已保存的快捷键。重复按下相同快捷键也可确认。未录入时点击 **Done** 保留原设置。点击**清除**可禁用。该键全局生效，按键仍会传给其他程序，包括游戏聊天框。使用前请关闭设置窗口。其他操作默认不绑定按键，仅在本程序内生效。设置保存在 `%LOCALAPPDATA%/SHUFFLE-Traker`。

## Shop and directions / 商店与方向提示

Start **Check Items** once. The assistant checks the shop and play area locally while inventory monitoring runs. Keep shop icons, prices, and the bottom HUD clear. **Pause** or **Stop Items** stops these hints. The app never buys or moves for you.

- **◆** marks upgrades and matching ingredients. L, M, R and Sale mean left, middle, right and limited offers. Green means enough gold for that row. Red gives the shortfall. Each row is priced separately. A component is only one purchase. The top item uses the shop’s displayed total. Click a catalog item to inspect the tree. **Shop** is the detected price. **≈** is a base estimate. Discounts and rerolls may take two readings to appear.
- Only recognized offers appear. Small digits, overlays, resolution, discounts or different layouts may cause omissions or mistakes. Check the price in game. Tested with two 16:9 shop images.
- **Exit on minimap** shows the bright green edge marker relative to the map center. **Entrance here** warns that the doorway in view is the entrance. **Exit gate** indicates the visible gate on screen. **Gate closed** means wait on a star button. A star hint points at a visible button. Screen percentages start at the top left. Keep the bottom-left minimap unobstructed. Experimental, tested on three reference screenshots at six sizes. Other layouts and obstructions may cause missed or incorrect hints. Arrows show locations, not walkable paths or permission to enter.

开启一次**背包识别**即可在本机自动检查商店及游戏画面。请勿遮挡商品、价格和底部背包。暂停或停止背包识别会停止这些提示。助手不会自动购买或移动。

- **◆** 标出升级目标及相关配件。左、中、右、限时对应商店位置。绿色表示够买该行，红色显示还差多少。每行单独计算，配件价格只适用于该配件，顶部成品使用商店显示的总价。点击已收录物品查看合成树。“商店”为识别现价，“≈”为估算原价。刷新后需连续确认两次。
- 仅显示识别到的商品。低分辨率、遮挡、折扣和不同布局可能造成漏识别或误读。请以游戏为准。已测试两张 16:9 商店截图。
- **小地图出口**表示亮绿色边缘标记相对小地图中心的方位。**这里是入口**表示眼前的门是入口。**出口**箭头指向屏幕中的出口位置。**门未开**时站到星形按钮上等待。屏幕百分比以左上角为起点，请勿遮挡左下角小地图。方向提示为测试功能，已用三张参考截图测试六种尺寸。其他布局或遮挡可能导致误判或漏识别，箭头仅表示方位，不代表行走路线或已可通行。

## Live bag → Item tree / 实时背包 → 物品图鉴

Start **Check Items**. Click a named item in the assistant to see its upgrades below it. Click an upgrade to see its recipe. Green means owned. Amber shows missing quantities. The estimate credits matching subcomponents once, adds scroll fees and compares the remaining cost with your lower-right gold counter. For example, Yasha and Kaya plus Sange leaves a 1,000 G Trident scroll. At 435 G you need 565 G more.

**Right-click** to correct a slot. **Bag** returns without stopping the reader. The tree also follows a running inventory from Antiques. Only confirmed or corrected slots count. The local gold reader needs two consistent readings. If unavailable it omits the shortfall. Prices use recorded recipes and standard base costs, including estimates inferred from recipe totals. Verify discounts, markups, hero eligibility and gold in game. No purchases are automated.

开启**背包识别**，点击助手中有名称的物品，在下方选择升级目标。绿色表示已持有，橙色显示缺少数量。系统会扣除可用的下级配件，每份只计算一次，并计入卷轴费用。比如已有慧夜对剑和散华，合成三元重戟只需 1,000 金币的卷轴。若有 435 金币，还差 565 金币。

**右键**修正格子，点击**背包**返回且继续识别。背包识别开启时，古董图鉴里的物品树也会同步。只计算已确认或手动修正的物品。本机连续两次读到相同的右下角金币后才显示差额。估价采用已收录配方及基础价格，部分价格由总价推算。请在游戏内核对折扣、加价、英雄限制和金币。不会自动购买。

## Item tree / 物品图鉴

**Antiques → Item tree → All items** opens a searchable index of 159 items. Select one to center it in orange. Click a component above or an upgrade below to move there. **Route** cycles through alternate recipes. **Back** retraces your path. For example, select Yasha and Kaya, then Trident. Check the shop before paying. The index combines event recipes with standard component links. A missing link means no entry in the local guide.

**古董图鉴 → 物品图鉴 → 全部物品**，可用中英文搜索 159 种物品。选中的物品居中并以橙色标示。点击上方配件或下方升级物品即可切换中心。点击**路线**切换配方，点击**返回**回到上一步。例如从慧夜对剑点入三元重戟。图鉴同时包含活动配方及常规配件关系，空白表示本地没有记录，请以游戏商店为准。

## Souvenir win rates / 纪念品胜率

Offline artwork uses the ability icons associated with the souvenirs. Several share artwork, so check the names. / 内置纪念品对应的技能图标。部分图标相同，请核对名称。

[Icon mapping / 图标对应表](https://dotacounterpick.com/midway-of-madness/souvenirs) · [Shrine Codex](https://shrinecodex.com/midway-of-madness/souvenirs) · [Steam / 图标来源](https://www.dota2.com/heroes)


Open **Win rates** to read the hero name and list the recorded pool. Click the portrait to override. Both Items and Win rates read the bottom **SOUVENIRS** strip beside the bag. Recognized icons show Held and Picked win percentages after two consistent reads. Keep the bottom HUD visible. Shared or unclear art may be missed.

Select one or more candidates manually and click **Compare** under Picked win %. Owned matches are excluded from the suggestion. “Consider” means at least the median historical picked win rate for this hero. A lower rate does not prove that skipping helps. While Items or Win rates is open, a narrow band across the reward icons is also checked locally for the three reward cards or limited shop souvenirs. Keep the assistant to one side. Numbers follow card order or shop order from the top. Only matched, rated, unowned options are compared. Random augments have no assigned rate. Verify penalties, prices and unread options yourself. No automatic clicks. Tested on resized 16:9 screenshots. Other layouts may miss offers.

打开**纪念品胜率**即可识别英雄并列出统计池，也可以点击头像手动选择。背包和胜率页读取背包旁的底部纪念品栏。连续两次识别一致后显示持有胜率和选取胜率。请勿遮挡底部界面，共用图标或模糊图标可能无法识别。

在**选取胜率**下手动勾选一个或多个候选项，点击**对比**。建议会排除已识别的持有项。“可考虑”表示历史选取胜率达到该英雄的中位数，低于中位数并不代表跳过更好。打开背包或胜率页时，助手还会在本机读取奖励图标所在的横条，识别三选一与商店限时纪念品。请把助手移到屏幕一侧。编号按从左到右或商店从上到下排列。只比较已识别、有统计且未持有的选项。随机强化不计胜率，请核对负面效果、价格和未识别项。不会自动点击。已使用多种尺寸的 16:9 截图测试，其他布局可能漏识别。


| Measure / 指标 | Meaning / 含义 |
| --- | --- |
| Held win % / 持有胜率 | Win rate in games where the hero held the souvenir. The count is games held. 持有该纪念品的对局胜率，局数为持有对局数。 |
| Picked win % / 选取胜率 | Reported win rate after taking an offer. The counts shown are offers and the percentage taken. Exact pick counts are unavailable. 从候选项中选取后的胜率。提供次数和选取比例分开显示，提供次数不等于实际选取次数。 |
| Core, Flex, Exclusive / 常规、弹性、专属 | Core and flex are pool labels. Exclusive means listed for only one hero in this snapshot. 常规与弹性表示所属池。专属表示本次数据中仅一个英雄有此项。 |
| — | No recorded rate for this metric. Excluded from the highest rate. 缺少对应统计，不计入最高胜率。 |

This offline snapshot covers 953 hero and souvenir pairs across 31 heroes, including 749 pairs with pick statistics. A high rate can reflect stronger teams, difficulty, when an item became available, or a small sample. It does not estimate the change in your chance of winning. Close rates may be indistinguishable. The panel does not estimate drop probabilities.

离线数据覆盖 31 位英雄，共 953 组英雄与纪念品组合，其中 749 组有选取统计。队伍实力、游戏难度、获得时机和样本量均会影响胜率。历史排名仅供参考，不能预测本局胜负，也不代表掉落概率。

Data collected December 19, 2026 from [DotaTrack hero pools and rates](https://dotatrack.com/dark-carnival/guide/souvenirs?f=offered&hero=crystal_maiden), based on [dc-build-brain replay statistics](https://github.com/madonchik123/dc-build-brain). Hero pages may have different refresh times. [English names](https://dotacounterpick.com/midway-of-madness/souvenirs) and [Chinese names](https://dotacounterpick.com/zh/midway-of-madness/souvenirs) are paired by item. Per-hero source URLs are in Files/souvenirs.json.

数据采集于 2026 年 12 月 19 日。英雄池及胜率来自 DotaTrack 和 dc-build-brain 录像统计。各英雄页面的更新时间可能不同。中英文名称按物品配对，来源见上方链接和 Files/souvenirs.json。

## One window / 单窗口

**Check Items** starts screen capture. **Stop Items** ends it. Opening the app alone does not capture your screen. **Shuffle** is the second tab. An active inventory keeps scanning when you change tabs. Select **Items** to see it alongside an active shuffle or its result.

点击**开始识别**才会开始截屏，点击**停止识别**关闭背包监测。仅打开应用不会截屏。**洗牌**是第二个标签页，切换页面不会中断已开启的背包监测。点击**背包**即可同时查看背包与洗牌进度或结果。

## Live inventory / 实时背包

**After scanning / 识别后**

The top suggestion appears below the six slots. A picture without a name is only a preview. Right-click a slot to correct it. A partial build lists the missing parts and scroll fees. Shop paths are separate leads based on [OpenDota item components](https://github.com/odota/dotaconstants/blob/master/build/items.json). Confirm those steps in the event shop. The assistant never buys ingredients.

六格下方显示优先合成建议。只有图片没有名称表示尚未确认，点击该格即可修正。未集齐时显示缺少的配件和卷轴费用。升级方向参考普通商店配方，请在活动商店内确认。助手不会自动购买。

**Inventory lights / 背包提示灯**

Green means the listed components are present. Amber means you have some parts. Check scroll fees and gold in the shop. A hollow circle means no hero is selected. Prices in the shop panel come from the visible offer rows. This version does not scan the pointer.

绿灯表示已检测到所需配件，黄灯表示可搭配现有物品。请自行确认卷轴费用和金币。空心圆表示尚未选择英雄。商店提示使用画面中的商品价格。当前版本不会扫描鼠标周边。

Use the standard bottom HUD. The tracker checks six equipped slots at an adaptive interval and confirms each slot after two consistent reads. A custom area takes priority. Otherwise it follows the Dota 2 window or uses the monitor. Use full screen for browser replays.

请使用默认底部界面。程序动态调整扫描间隔，各格独立连续两次识别一致后更新。优先使用指定选区，否则跟随 Dota 2 窗口或使用所在显示器。浏览器回放请使用全屏。

| Control / 控件 | English | 简体中文 |
| --- | --- | --- |
| Auto / 自动 | Reads English or Chinese above the portrait. Choose a hero to override. An unreadable name may show all heroes. | 读取头像上方的中英文英雄名。可手动指定英雄，识别失败时可能显示全部英雄。 |
| ➜ / ✓ / + | Each build uses your items independently. Checks mark owned parts, plus signs show missing parts. Confirm gold and scroll costs in the shop. | 各路线独立计算，勾号表示已拥有，加号表示尚缺。请在商店确认金币和卷轴费用。 |
| Slots / 格子 | Click a named slot to see upgrades. Right-click to correct. Pins expire when the recognized item changes. Unpin clears all corrections. Pause freezes the inventory. | 点击查看升级，右键修正。识别物品变化后修正失效。取消锁定可清空修正，暂停会冻结背包。 |
| Matched / 已匹配 | Recognized ingredients out of six. Some recognized items have no Antique route. Cooldowns, overlays and alternate icons can interfere. | 六格中已识别的配件数。部分已识别物品没有古董路线，冷却、遮挡或不同图标会影响结果。 |
| Icons / 图标 | 118 offline recognition templates. Dagon 5 and Devil’s Will share artwork. | 内置 118 个离线识别模板，五级达贡之神力与魔鬼意志共用图标。 |

## Antiques / 古董图鉴

Scroll through the three-column hero and Antique grids with the mouse wheel or the right scrollbar. Click a tile to select it. **Back** keeps the previous selection. Expand **Details** to read item effects. Thumbnails are included for offline use. Artwork sources include [Steam](https://www.dota2.com/heroes) and [Dota Counter Pick](https://dotacounterpick.com/midway-of-madness/antiques) for Vermillion Robe.

用鼠标滚轮或右侧滚动条浏览三列英雄和古董图标。点击图标选择，点击**返回**保留原选择。展开**详情**查看效果。内置离线缩略图，图标来自 Steam，朱红长袍图标来自 Dota Counter Pick。

[Effects / 效果参考](https://midwaymadness.org/antiques) · [Shrine Codex / 技能参考](https://shrinecodex.com/midway-of-madness/antiques)

Search by hero, item or ingredient in either language. Select one route per branch and check off purchases. Costs include recipe scrolls. The panel uses the current hero when opened. Click **Open in browser** to read **Antiques.html** without Python. Its text works offline, images are included, and refreshing clears check marks.

可用中英文筛选英雄、搜索古董或配件。每个分支选择一条路线，勾选已购买物品，总价包含卷轴。内置图鉴打开时会使用当前英雄。点击**在浏览器中打开**即可查看 **Antiques.html**，无需 Python。文字可离线查看，图片已内置，刷新会清除勾选记录。

26 Antiques and 5 event components, checked December 15, 2026. Verify in the shop after updates. 共 26 件古董和 5 个活动配件，核对日期为 2026 年 12 月 15 日。更新后请以游戏商店为准。[English recipes 英文配方](https://dotacounterpick.com/midway-of-madness/antiques) · [Chinese recipes 中文配方](https://dotacounterpick.com/zh/midway-of-madness/antiques)

## Shuffle map / 洗牌地图

Click **× Close map** above the finished map to hide it across tabs. Items keeps running. Reopen **Shuffle** to view or save the result before resetting, starting another round or quitting.

洗牌结束后，点击地图上方的 **× 关闭地图**。切换页面时地图会保持隐藏，背包识别继续运行。重置、开始下一轮或退出前，可点击**洗牌**重新查看或保存结果。

**1.03d** checks unpaired movers against the other 23 boxes. It excludes occupied and stationary positions. A unique remaining path still needs visible movement and brightness evidence. Inferred swaps stay amber and are excluded from spoken GB picks. On the same 60 simulations, correct destinations increased from 1,351 to 1,355 of 1,440. There were still 46 unflagged errors.

**1.03d** 用其余 23 个箱子的轨迹交叉核对未配对的移动，排除已配对和静止的位置。即使只剩一条路径，也需要移动方向和亮度变化支持。推断的互换保留橙框，不参与大金袋语音推荐。同一组 60 轮模拟中，正确位置从 1,351 个增加到 1,355 个，共 1,440 个，仍有 46 个错误未标出。

**1.03c** checks small swaps in direct game captures by looking for lids that leave and return, then comparing their travel directions. When a hero covers one end, the tracker can use the visible lid. Close alternative paths get amber borders. The voice skips flagged GBs. A completely blocked swap can still be missed.

**1.03c** 在游戏直录画面中检测少量箱子互换，检查箱盖是否离开并归位，再比对移动方向。英雄挡住一端时，助手会参考另一端可见的箱盖。存在接近的其他路径时，相关位置会标为橙框。语音会跳过标记为不确定的大金袋。完全被遮挡的交换仍可能漏判。

**Test limits / 测试范围**  
Run `python Files/test_shuffle.py` with dependencies installed. The benchmark starts with known lid locations and compares 60 simulated waves, half with one simulated obstruction. It counts all 24 destinations per wave, including stationary boxes. Correct positions rose from 1,283 to 1,351 out of 1,440 versus 1.03b. Errors without an amber warning fell from 132 to 46. This measures the motion tracker only. One recorded game produced seven waves across four sampling rates, with some different final positions. The true final map and live Windows accuracy remain unverified.

安装依赖后运行 `python Files/test_shuffle.py`。测试从已知箱盖位置开始，共模拟 60 轮，其中一半有一处模拟遮挡。每轮统计全部 24 个位置，包括未移动的箱子。相比 1.03b，正确位置从 1,283 个增加到 1,351 个，共 1,440 个。没有橙框提示的错误从 132 个减少到 46 个。此测试仅评估移动追踪。同一段录像在四种采样率下都识别到七轮，但部分最终位置不同。真实答案和 Windows 实机准确率仍未验证。

Rows A–D run down, columns 1–6 run right. C2 is row 3, column 2. Amber borders indicate uncertainty. Any prediction may be wrong.

行号 A–D 从上到下，列号 1–6 从左到右。C2 表示第三行第二列。橙框表示结果不确定，其他位置也可能出错。

| Code / 代号 | English | 简体中文 |
| --- | --- | --- |
| GB | Big gold bag, 500 | 大金袋，500 金币 |
| GS | Small gold bag, 150 | 小金袋，150 金币 |
| BO | Book | 书 |
| HA | Red heart, extra life | 红心，额外生命 |
| ? | Unknown | 未知 |

Open **Settings → Monitor area**. Full screen is the default. Click **Select area** and drag on the preview. For an exact size, enter dimensions before clicking Select area, then click to place. Use Back to cancel. Include the banner. Keep a steady 16∶9 view. Stop keeps the latest map. Reset clears both maps and preserves the area and inventory. Start again before the next reveal.

打开**设置 → 监测区域**。默认全屏，点击框选区域可在预览图上拖动。也可先输入像素宽高，再点框选区域并在预览图上点击定位。点击返回可取消。请包含横幅，保持 16∶9 画面稳定。停止可保留最近的地图，重置会清空两张地图并保留选区与背包状态。下一轮展示奖励前请重新开始。

Voice announcements use available Windows System.Speech voices for English and Mandarin. Install both voices for both languages. Game banner detection still requires English **BEGIN** and **PLAYBACK PAUSED**.

语音播报使用 Windows System.Speech 可用的英语和普通话语音。双语播报需要安装两种语音。游戏横幅识别仍需要英文 **BEGIN** 和 **PLAYBACK PAUSED**。

## Test mode / 测试模式

Experimental features stay off at startup. Stop shuffle tracking and open **Settings → Test mode · Sideshows** to start a local preview. Keep the top-left title and play area clear. The dark rectangle masks the assistant. Leave the camera still. **Exit test** stops the preview. All game inputs remain manual.

实验功能默认关闭。停止洗牌追踪后，点击**设置 → 测试模式 · 杂耍表演**开启本地预览。不要遮挡左上角标题和游戏区域。深色矩形用于遮住助手窗口。保持镜头固定，点击**退出测试**停止预览。所有游戏操作均由玩家完成。

| Tool / 功能 | English | 简体中文 |
| --- | --- | --- |
| Auto / 自动 | Tries six title templates in the standard 16∶9 view. Two matches select a guide. Five misses after a lock close the preview. Use the dropdown if detection fails. | 在标准 16∶9 画面中尝试识别六种标题。连续两次匹配后显示提示，锁定后连续五次未识别则退出预览。也可手动选择。 |
| Hero Cannonball / 英雄大炮 | Click the cannon and target in the preview. Optionally mark a midpoint to bend the line. Orange flags red pixels along the sketch. This does not predict game physics or guarantee a hit. | 在预览里点击炮口和目标，可再点击弧线中点。橙色表示路径附近有红色像素。仅供画线参考，不能预测真实弹道或保证命中。 |
| Balance Act / 走钢丝 | Click both rope ends, then a distinctive point on the hero. The arrow points toward the marked line. Mark again after losing the target. | 依次点击绳子两端和英雄身上的明显特征。箭头指向参考线。丢失目标后请重新标记。 |
| Other shows / 其他小游戏 | Tips only. Mystery Shuffle still uses Start Shuffle. | 仅显示玩法提示。猜箱子仍需点击开始洗牌。 |

The new tools have synthetic tests only for Cannonball and Balance Act. Real gameplay accuracy is unknown. Chinese titles are working translations. The app has kept the previous settings folder for existing users.

大炮和走钢丝仅通过模拟测试，实战准确率未知。中文名称为暂译。为保留旧版用户设置，沿用原配置目录。

## Event games / 往期小游戏

**Settings → Test mode · Event games** opens a separate section in the same window. Stop shuffle tracking first. Select the event and game. Nothing starts automatically. The Exit button returns to an active inventory or the main view.

先停止猜箱子追踪，进入**设置 → 测试模式 · 往期小游戏**，选择活动和小游戏。面板默认隐藏，点击退出即可回到已开启的背包或主界面。

| Event / 活动 | Games / 小游戏 |
| --- | --- |
| Crownfall I / 倾天之战第一幕 | Gone Fishin’ 池塘钓鱼 |
| Crownfall II / 第二幕 | Bat Racer 蝙蝠竞速 · Oasis Fishing 绿洲钓鱼 · Sand Fishing 沙海捕鱼 |
| Crownfall III / 第三幕 | Sleet Fighter 冰原格斗 · Dragon Chess 龙棋 · Zaug’s Lair 扎格巢穴 |
| Crownfall IV / 第四幕 | Castle Carnage 城堡攻坚 · Spoon Man 炸弹迷宫 · Spleen Sweeper 扫雷 · Nest of Thorns 荆棘之巢 |
| Dark Carnival I / 暗黑狂欢第一幕 | Pick the Lock 开锁 · Boot Breaker 击靴打砖块 · Blimp Jump 飞艇跳跃 · Automaton Assembly 机械组装 · Automaton Attack 机械突袭 |

**Dragon Chess** — Set rows and columns first. Click Scan and drag around just the settled gems on the same monitor. The one-time crop is processed locally. Check and repaint any incorrect cells using the palette. Analyze highlights an adjacent swap favoring the longest immediate line, then the most matched cells. The first row is A. Columns start at 1. Rescan after moves. Unknown cells, special abilities, damage and cascades are excluded.

**龙棋** — 先设置行列数，再点截图，只框选同一屏幕上静止的宝石棋盘。截图仅在本地处理。用调色板核对并修正格子后点击分析。优先推荐直接连线最长、其次消除格数最多的相邻交换，白框标出交换位置。行从 A 开始，列从 1 开始。移动后请重新截图。未计算未知格、技能、伤害或连锁。

**Spleen Sweeper** — Enter the full board, including all edges, up to 20 × 20. Select a symbol and paint or drag. Use ? for covered cells, F for confirmed mines, 0–8 for clues and a dot for an open cell with no clue. Analyze uses neighboring counts and subset deductions. A check means safe and ! means mine only if all entries are accurate. No guess is made. Incorrect flags or missing edges can invalidate hints.

**扫雷** — 录入完整棋盘，最大 20 × 20。选好符号后点击或拖动填格。问号表示未翻开，F 表示已确认的雷，0–8 表示数字，点号表示无数字的已开格。根据邻格数和包含关系推理。输入正确时，✓ 表示安全，! 表示地雷。无法推断时不猜测。错误旗标或缺失边界会影响结果。

**Practice** — All 16 guides support manual positive scores, best and last score, and run count. Dark Carnival goals are historical milestones, with Blimp Jump using Endless Mode. Automaton Attack includes a 60-second practice timer. Scores stay in %LOCALAPPDATA%/SHUFFLE-Traker/event-scores.json. No input is sent to Dota. Live game recognition is unverified.

**练习** — 16 款游戏均可手动记录正整数分数，查看最高分、上次成绩和次数。暗黑狂欢目标参考历史分数线，飞艇跳跃使用无尽模式。机械突袭提供 60 秒练习计时。记录保存在本地上述文件。不会代替玩家操作游戏。实机识别仍待验证。

[Game list / 名单](https://www.esports.net/jp/wiki/guides/dota-2-crownfall-games-ranked/) · [Crownfall mechanics / 玩法](https://liquipedia.net/dota2/Crownfall/Minigames) · [Dark Carnival guide / 第一幕攻略](https://cyberscore.live/en/articles/how-to-complete-all-mini-games-in-dark-carnival/)

Names are working translations. These guides cannot unlock retired modes or rewards. 中文名为暂译。攻略无法解锁已下线的模式或奖励。

## Troubleshooting / 故障排查

| Issue / 问题 | English | 简体中文 |
| --- | --- | --- |
| No map / 无地图 | Check the area and restart before the reveal. | 检查选区，回到展示奖励前重新开始。 |
| Wrong rewards / 奖励错误 | Compare the start map with the reveal. Avoid covering the icons. | 对照初始地图与展示画面，避免遮住图标。 |
| Wrong positions / 位置错误 | Keep playback smooth and the camera still. Effects and heroes can obscure boxes. | 保持播放流畅、镜头稳定。英雄和特效可能遮挡箱子。 |
| Paused / 已暂停 | Resume normally. Reset after seeking or rewinding. | 正常继续播放即可。跳转或倒退后需要重置。 |
| Startup / 启动失败 | Keep Files beside the EXE. Run Files/run.cmd to check Python, pip, Tk and network errors. | 保留与程序同目录的 Files 文件夹。运行 Files/run.cmd 检查 Python、pip、Tk 和网络错误。 |

## Privacy and testing / 隐私与测试

The All You Can Eat edition runs its own bundled Python with NumPy, Pillow, OpenCV and MSS. The À La Carte edition creates a local Python environment on first launch. Screen analysis stays local. No automatic recording, screenshot uploads or game memory reads. Existing cached recognition icons are reused. See [testing notes / 测试说明](Files/README.txt) for limitations. Live Windows behavior still needs verification. Independent project, unaffiliated with Valve. Use only where allowed.

自助餐版内置 Python、NumPy、Pillow、OpenCV 和 MSS。单点版首次启动时创建本地 Python 环境。屏幕分析在本地进行，不自动录像、不上传截图、不读取游戏内存。已有识别图标缓存会继续使用。局限性见上方测试说明。Windows 实机运行仍需验证。本项目独立开发，与 Valve 无关，请仅在允许的场景使用。
