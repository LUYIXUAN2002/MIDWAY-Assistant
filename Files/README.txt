Updates / 软件更新
Settings → Updates → Auto-update. The default only checks at startup.
Stop Items and Shuffle to download. Choose Restart Now or Update on Exit.
Save any needed maps before restarting. Open the original EXE next time.
Choose Manual only to turn off startup checks.
设置 → 更新 → 自动更新。默认只在启动时检查。
请先停止背包识别和洗牌。更新就绪后选择“立即重启”或“退出后更新”。
重启前请保存所需地图。下次仍打开原来的 EXE。
选择“仅手动检查”可关闭启动检查。

Home → Check Items / 首页 → 开始识别
Shuffle → Start Shuffle / 洗牌 → 开始洗牌

All You Can Eat ZIP includes Python. Skip the Python installation instructions below. See START-HERE.txt.
自助餐版已包含 Python，请跳过下方安装 Python 的步骤，参阅 START-HERE.txt。

Quick start / 快速开始
See README.md in the main folder for the full bilingual guide.
完整双语说明请查看主目录的 README.md。

Drag Opacity to adjust visibility. Press [ to hide or restore without stopping.
拖动不透明度滑块调节透明效果。按 [ 隐藏或恢复窗口，追踪不会停止。
Settings → Shortcuts → Show / Hide changes the global key. Click Record, press the shortcut, then click Done to save. Click Clear to disable.
设置 → 快捷键 → 显示或隐藏可修改全局按键。点击 Record，按下快捷键，点击 Done 保存。点击清除可禁用。

English / 英文
MIDWAY Assistant 1.03i for Windows x64

Extract the whole ZIP. Double-click MIDWAY Assistant.exe with the box icon.
Keep the Files folder beside it. A desktop shortcut can point to the EXE.
Install Python 3.12 with pip and Tk first. Initial setup needs internet.

Move this window to the monitor showing the game. Open Settings before
starting if you want to change the capture region.

Full screen uses the entire monitor and is the default on launch.
Select area lets you drag a rectangle. For an exact size, fill in Width
and Height in pixels, click Select area, then click the top-left corner
of the game view. A right-click cancels selection. Include the whole
game or video frame, including the BEGIN text. Cropping to just the boxes
can prevent recognition. A 16:9 view works best.

Press Start before the reveal. Stop keeps the latest available result.
Reset stops capture and clears both maps. Your selected region remains
in use until you change it or close the app. Reset or stop before changing
Settings. If the game window moves, reselect its area.
Keep the game visible and the camera still. The map appears in the tracker window. The counter shows processed frames.

SCANNING means the reward grid has not been located.
REWARDS means the initial items have been sampled. The lid count shows
how many closed boxes have been found. This is not the final result.
LIDS means the detector is waiting for movement.
TRACKING means motion has been detected. The live map estimates movement between slots. Each wave is committed once boxes settle.

Leave it running until the English BEGIN banner appears. It stops and
expands to the final map. Stop ends capture manually. If no movement was
tracked, the app says so instead of showing the initial layout as a result.
Start always clears the previous round. If you restart a replay, rewind
to the visible rewards before pressing Start. Closed boxes alone do not
provide the information needed to recover hidden items.

Rows A-D run down. Columns 1-6 run right. GB = 500, GS = 150,
BO = book, HA = life. Amber borders mean uncertain. ? means unknown.
The classifier estimates rewards by appearance. Camera motion, effects,
compression, missed frames and overlap can still lead to wrong guesses.
Clicking Save after capture saves the available maps as a PNG.

The program samples the entire selected monitor. Processing is local.
No automatic recording. Close to exit. Use where allowed.

MIDWAY Assistant uses local contrast to locate the board and a separate check for
washed-out BEGIN text. It estimates simultaneous exchanges between
neighboring slots, including diagonals. Long-distance moves, camera pans,
low frame rates and overlapping effects can cause errors even in cells
without an amber border. Speech lists up to three estimated GB positions.
The app reads pixels only. It does not interact with the game.

Icon recognition
Two Extra Trees classifiers in rewards.npz are trained on two direct game
screenshots and early frames of a recording of the first round. Training
includes changes in rotation, size, brightness and blur, plus examples
of the board without items. The direct model uses size relative to
row spacing, color and texture. The video model also checks the bag
size and page colors across frames. The app does not train on your PC.
All recognition runs locally.

Evaluation on eight short segments from later in that recording
(two brightness versions of four overlapping windows) gave 185 of 192
correct starting labels against the manually read reveal, up from 164.
These checks were used during development. They measure repeated reads
of one board. They do not measure final positions or new-round accuracy.

After capture stops, click the result map to inspect the starting items.
Click again to return to the result. Start clears both for the next round.

Tracking changes in 0.16
The tracker checks the direction of motion from the start and end of
each exchange using optical flow. Amber marks include cases where
the direction check changes the original pairing. The result includes
the wave count and average processing rate during tracking.

On 12 timing and brightness variations of one recording with identical
starting labels, 18 of 24 final labels stayed the same across every run.
Version 0.15 had 12 stable labels. A stable label can still be wrong.
Both versions placed all 288 boxes in a separate controlled simulation
of adjacent swaps. The simulation omits live effects and camera motion.

For troubleshooting, click Save after the result appears to save
both maps. Check the top map against the visible rewards. If that map
matches but the bottom one is wrong, a recording from the reveal through
the opened boxes is the best evidence for checking the missed exchange.

Replay pause in 0.17
The English PLAYBACK PAUSED message freezes the map, item votes and
shuffle count. Resume the replay to continue automatically. Keep the
camera fixed. If you rewind or seek, press Stop and Start again before
the rewards disappear. A visible BEGIN still ends capture immediately.
If there is no pause banner, the tracker also holds when the lids are
still. Other languages and obscured banners may be missed.

Hero obstruction
For direct game captures, paired green and blue bars indicate a possible
hero. The tracker excludes covered item readings and keeps earlier clear
ones. If it never saw the reward, it can still show ?. During exchanges,
it checks point tracks in reverse and uses the unobstructed lid to
estimate a hidden partner. Such exchanges are marked amber.
This works best with health and mana bars visible. Effects, missing
bars, camera movement or multiple heroes can still cause errors.

Controlled test with two hero patches from the supplied screenshots
and randomized adjacent swaps, comparing 0.17 and 0.18
Stationary hero, correct hidden destinations    22/36 to 35/36
Moving hero, correct hidden destinations        22/36 to 32/36
These are simulated single exchanges. They do not measure live gameplay
or whole-round accuracy. No external footage was used for training.

简体中文 / Chinese

Windows x64 安装与操作
请完整解压，保留 Files 文件夹，双击带有宝箱图标的 MIDWAY Assistant.exe。可以创建桌面快捷方式。请先安装带 pip 和 Tk 的 Python 3.12。首次启动需要联网。
把窗口放在游戏所在的显示器上，默认全屏。开始前可在设置中框选范围，或输入像素宽高后点击左上角定位。右键取消。请包含游戏或视频的完整画面和 BEGIN 横幅，建议使用 16∶9。游戏窗口移动后请重新框选。停止会保留最近的结果。重置会清除两张地图，保留选区直至更改或退出。

在展示奖励之前点击开始洗牌。保持游戏可见、镜头稳定。追踪窗口显示地图和已处理帧数。扫描中代表正在寻找奖励。奖励已记录代表已采集初始布局，箱盖数量表示已识别的盖箱数。盖箱后等待移动，实时跟踪时估计位置，每轮移动结束后确认交换。
出现英文 BEGIN 时自动停止并显示结果。没有跟踪到移动时会显示提示。重新开始会清空上一轮，回放时先倒回展示前。仅凭盖住的箱子无法恢复奖励。

行号 A–D 自上向下，列号 1–6 自左向右。GB 大金袋 500，GS 小金袋 150，BO 书，HA 生命。橙框待确认，问号表示未知。点击地图切换初始和最终位置。保存可导出 PNG。若初始识别正确而最终位置错误，可用从展示到开箱的录像排查交换过程。
程序只在本地分析选区像素，不自动录像，不操作游戏。关闭窗口即可退出，请仅在允许的情况下使用。

识别与测试
程序使用局部对比度定位棋盘，另行检查过亮的 BEGIN 横幅，估计相邻位置及对角线上的同步交换。长距离移动、低帧率、压缩、镜头移动及重叠特效可能使无橙框的格子也出错。语音最多播报三个大金袋候选位置。
rewards.npz 中两个极端随机树分类器使用两张游戏截图和首轮录像早期画面训练，样本包括旋转、缩放、亮度、模糊变化和空棋盘。实机模型检查相对行距的尺寸、颜色和纹理，视频模型还跨帧比较钱袋大小和书页颜色。不会在用户电脑上训练。
同一录像后续四段重叠画面的两个亮度版本共八次开发测试中，初始标签正确数从 164/192 提高到 185/192。这是同一棋盘的重复识别，不能代表最终位置或新一轮准确率。

0.16 版通过光流比较交换起止方向，重新配对时标橙框，并显示轮数及平均处理帧率。同一录像十二种时间和亮度变化中，初始标签相同，最终有 18/24 个标签始终一致，0.15 版为 12 个。一致并不保证正确。另一次相邻交换模拟中两版均正确定位 288 个箱子，模拟未包括特效或镜头移动。
0.17 版识别到英文 PLAYBACK PAUSED 时会冻结地图、奖励统计和轮次。恢复播放后自动继续，跳转后请回到奖励展示前重新启动。BEGIN 仍会结束监测。无暂停横幅时也会检查箱盖是否静止。被遮挡或其他语言的横幅可能无法识别。
实机模式通过成对血条和蓝条判断英雄遮挡，保留先前清晰的奖励读数。始终不可见时可能显示问号。交换期间反向检查轨迹，并用可见箱盖估计被遮挡的另一方，标记为橙框。血条不可见、多个英雄遮挡或特效可能导致误判。
使用两张截图中的英雄区域模拟随机相邻交换，0.17 到 0.18 版的遮挡位置正确数在静止英雄场景从 22/36 提升到 35/36，在移动英雄场景从 22/36 提升到 32/36。这些单次交换模拟不代表实战或整轮准确率。未使用外部录像训练。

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


**1.03i** checks small swaps in direct game captures by looking for lids that leave and return, then comparing their travel directions. When a hero covers one end, the tracker can use the visible lid. Close alternative paths get amber borders. The voice skips flagged GBs. A completely blocked swap can still be missed.

**1.03i** 在游戏直录画面中检测少量箱子互换，检查箱盖是否离开并归位，再比对移动方向。英雄挡住一端时，助手会参考另一端可见的箱盖。存在接近的其他路径时，相关位置会标为橙框。语音会跳过标记为不确定的大金袋。完全被遮挡的交换仍可能漏判。

**Test limits / 测试范围**  
Run `python Files/test_shuffle.py` with dependencies installed. The benchmark starts with known lid locations and compares 60 simulated waves, half with one simulated obstruction. It counts all 24 destinations per wave, including stationary boxes. Correct positions rose from 1,283 to 1,351 out of 1,440 versus 1.03b. Errors without an amber warning fell from 132 to 46. This measures the motion tracker only. One recorded game produced seven waves across four sampling rates, with some different final positions. The true final map and live Windows accuracy remain unverified.

安装依赖后运行 `python Files/test_shuffle.py`。测试从已知箱盖位置开始，共模拟 60 轮，其中一半有一处模拟遮挡。每轮统计全部 24 个位置，包括未移动的箱子。相比 1.03b，正确位置从 1,283 个增加到 1,351 个，共 1,440 个。没有橙框提示的错误从 132 个减少到 46 个。此测试仅评估移动追踪。同一段录像在四种采样率下都识别到七轮，但部分最终位置不同。真实答案和 Windows 实机准确率仍未验证。

