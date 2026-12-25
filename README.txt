HAND CONTROLS | Windows x64, Python 3.11 x64 and webcam

Extract this ZIP to a new folder. Double-click Start.bat. First launch
needs internet for dependencies. The launcher uses py -3.11 and installs
packages into a private .venv. Check py -3.11 --version if setup fails.
If needed, install Python 3.11 x64 with the Windows Python launcher.

PREVIEW
Show your right palm near the middle of the camera image. Keep it still
until Right / Volume says ready. Move up to increase, down to decrease.
Try the same with your left palm for brightness. Both can work together.
If the sides are reversed, press S. This returns to preview.
Preview never writes changes. If a device cannot be read, preview uses 50%.

LIVE
Click the camera window and press Space. The app reads current settings
again. Hold briefly until ready, then move. Stay still to keep the level.
If you run out of room, remove the hand, wait for waiting, then bring it
back to the middle. Only the missing hand resets. Tracking resumes
automatically after detection. Press Space for preview before stepping away.
Q exits. Last applied settings remain. Start with headphones off.
Volume range is 0 to 100%. The app leaves the Windows mute switch alone.
Brightness requests are limited to 10 to 100%. Hardware may round values.
The live percentages show requested levels. No video is saved.

TROUBLESHOOTING
If brightness is unavailable, volume can still work. Check the Windows
brightness slider. External displays may require DDC/CI in the monitor menu.
Display 0 is the first detected brightness device. To list devices, open
PowerShell inside the extracted folder after setup and run
.\.venv\Scripts\python.exe -c "import screen_brightness_control as s; print(s.list_monitors())"
To select the second display run .\Start.bat --display 1
To select the second webcam run .\Start.bat --camera 1
Close other webcam apps and allow camera access for desktop apps.

PROJECT LOGIC
OpenCV mirrors frames. MediaPipe Hands tracks two hands. main.py averages
five palm landmarks and smooths vertical movement separately for each hand.
Moving about 5% of the image height changes the setting by 4 points per
step. Small movements are ignored. Pycaw controls the default Windows audio
output. screen-brightness-control sends brightness commands.
Run py -3.11 -m unittest -v for simulated checks without hardware.
