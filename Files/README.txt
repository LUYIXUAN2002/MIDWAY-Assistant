SHUFFLE-Traker 1.01e for Windows x64

Extract the whole ZIP. Double-click SHUFFLE-Traker.exe with the box icon.
Keep the Files folder beside it. A desktop shortcut can point to the EXE.
Install Python 3.12 with pip and Tk first. Initial setup needs internet.

Move this window to the monitor showing the game. Open Settings before
starting if you want to change the capture region.

Full screen uses the entire monitor and is the default on launch.
Select area lets you drag a rectangle. For an exact size, fill in Width
and Height in pixels, click Select area, then click the top-left corner
of the game view. Esc or right-click cancels selection. Include the whole
game or video frame, including the BEGIN text. Cropping to just the boxes
can prevent recognition. A 16:9 view works best.

Press Start before the reveal. Stop keeps the latest available result.
Reset stops capture and clears both maps. Your selected region remains
in use until you change it or close the app. Reset or stop before changing
Settings. If the game window moves, reselect its area.
Keep the game visible and the camera still. A small map appears at the
bottom left. The counter shows processed frames.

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
Ctrl+S after capture saves the available maps as a PNG.

The program samples the entire selected monitor. Processing is local.
No automatic recording. Close to exit. Use where allowed.

SHUFFLE-Traker uses local contrast to locate the board and a separate check for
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

For troubleshooting, press Ctrl+S after the result appears to save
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
