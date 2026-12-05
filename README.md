# Air Canvas: User Guide

Draw in the air with your finger in front of your webcam. The program uses
MediaPipe to find your hand in each frame, follows the tip of your index finger,
and draws a line along its path.

## What you need

- A webcam
- Python 3 with the packages in `requirements.txt` (MediaPipe, which also installs OpenCV and NumPy)
- `hand_landmarker.task`, MediaPipe's hand model. It is already in this folder.

## Files

| File | What it is |
| --- | --- |
| `air_canvas.py` | The program |
| `header_black.jpg`, `header_pink.jpg`, `header_blue.jpg`, `header_eraser.jpg` | The header shown at the top, one for each selected tool |
| `hand_landmarker.task` | MediaPipe's hand model |
| `requirements.txt` | The Python packages the program needs |

## Setup in VS Code

1. Open this folder in VS Code (**File > Open Folder...**).
2. Install the **Python** extension from Microsoft if VS Code asks for it.
3. The project already has a virtual environment in `.venv` with the packages
   installed, and VS Code is set to use it. If you ever need to rebuild it, run
   this in the VS Code terminal:
   ```
   py -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```
4. Open `air_canvas.py` and click the **Run** button (the triangle at the top right).

## How to use it

| Action | How |
| --- | --- |
| Draw | Hold up only your **index finger** and move it below the header |
| Pick a color or the eraser | Hold up your **index and middle fingers** and move them into the header, over Black, Pink, Blue or Eraser |
| Erase | Pick Eraser, then draw over what you want to remove with your index finger |
| Stop drawing | Hold up two fingers, or close your hand |
| Quit | Press **Q**, or close the window with the **X** button |

A dot at your fingertip shows the selected color while drawing. A filled rectangle
between your two fingertips shows you are in select mode.

## Tips

- Keep your whole hand in view, with your palm facing the camera and your fingers pointing up.
- Use good, even lighting.
- To move without drawing, switch to two fingers, move, then go back to one finger.
- If the lines look shaky, raise `SMOOTHING` near the top of `air_canvas.py` (for
  example to `0.7`). If they lag behind your finger, lower it.

## Recording the demonstration

While the program is running, press **Win + Alt + R** to start and stop recording the
window with the Xbox Game Bar. The video is saved in `Videos\Captures`.
