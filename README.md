# SHUFFLE-Traker

[Download the Windows ZIP](https://github.com/LUYIXUAN2002/SHUFFLE-Traker/raw/refs/heads/main/SHUFFLE-Traker-1.01a-Windows.zip)

**Version 1.01a · Windows x64 · Dota 2 Mystery Shuffle**

SHUFFLE-Traker reads the visible rewards during **REMEMBER**, follows the covered boxes, and estimates where the rewards land on a 4 × 6 map. It stops when it detects the English **BEGIN** banner.

## Antiques · 古董合成

Open **Antiques / 古董合成** or press **F2** with the tracker focused. You can also open **Antiques.html** directly in your browser without installing Python. The guide works offline.

Choose English, 简体中文 or both. Filter by hero and search by item or ingredient in either language. Select a result to see its components, total cost and eligible heroes. Pick one route at each fork. Check off items as you buy them. Check marks last until you close or refresh the page.

点击 **古董合成**，或在追踪器窗口按 **F2**。也可以直接打开 **Antiques.html**，无需安装 Python。选择英雄后，用中文或英文搜索古董或配件。选择一种合成路线，勾选已有物品。总价已含卷轴，刷新或关闭页面会清空勾选记录。

Includes 26 Antiques and 5 event components. Standard shop items appear as individual ingredients. Hero selection is manual. The guide uses a fixed [English](https://dotacounterpick.com/midway-of-madness/antiques) and [Chinese](https://dotacounterpick.com/zh/midway-of-madness/antiques) recipe snapshot checked December 15, 2026. Check the in-game shop after updates.

## Start here

1. Install [Python 3.12 for Windows](https://www.python.org/downloads/windows/) with pip and Tk. The first launch needs internet access to install dependencies.
2. Extract the entire ZIP into a writable folder. **Double-click SHUFFLE-Traker.exe**, the blue and orange box with swords. Keep the Files folder beside it.
3. Move the tracker to the monitor showing the game or replay. Keep it away from the boxes.
4. Click **Start before the rewards appear**. Keep the camera still and the entire game visible through BEGIN.
5. Click the finished map to switch between the starting rewards and estimated destinations. Press **Ctrl+S** in the app to save the maps as a PNG.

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
