# Touch-Free Air Canvas / Drawing App

**Computer Vision Project, Project No. 27**

Using OpenCV and MediaPipe

| Prepared by | Student ID |
| --- | --- |
| Nora Al-Dossary | 202301351 |
| Zain Alsharif | 202301257 |
| Jawaher Alsaidy | 202401925 |

## About the project

Air Canvas lets you draw in the air with your finger in front of a webcam. The
program uses MediaPipe to find your hand in each frame, follows the tip of your
index finger, smooths its movement, and draws a line along its path. Holding up two
fingers lets you pick a color or the eraser from the header at the top.

The project brief describes tracking a colored marker in HSV color space. This
project tracks the hand with MediaPipe instead, so no marker object is needed, and
objects of the same color in the background can't be mistaken for the pen. The
brush size is fixed (`BRUSH_SIZE` in `air_canvas.py`).

This README is the project's user guide.

## What you need

- A webcam
- Python 3 with the packages in `requirements.txt` (MediaPipe, which also installs OpenCV and NumPy)
- `hand_landmarker.task`, MediaPipe's hand model. It is already in this folder.

Tested on Windows 11 with Python 3.15.

## Files

| File | What it is |
| --- | --- |
| `air_canvas.py` | The program |
| `header_black.jpg`, `header_pink.jpg`, `header_blue.jpg`, `header_eraser.jpg` | The header shown at the top, one for each selected tool |
| `hand_landmarker.task` | MediaPipe's hand model |
| `requirements.txt` | The Python packages the program needs |

## Setup and running

1. Open a terminal in this folder. Create a virtual environment and install the packages:
   ```
   py -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```
2. Start the program:
   ```
   .venv\Scripts\python air_canvas.py
   ```

On a Mac, use `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements.txt`
and `.venv/bin/python air_canvas.py`.

### In VS Code

1. Open this folder (**File > Open Folder...**), not just the file, and click
   **Yes, I trust the authors** if VS Code asks.
2. Install the **Python** extension from Microsoft if VS Code asks for it.
3. Run step 1 above in the VS Code terminal (**Terminal > New Terminal**).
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
between your two fingertips shows you are in select mode. The green number in the
bottom-left corner is the frame rate (FPS): about 25 to 30 feels smooth.

## Tips

- Keep your whole hand in view, with your palm facing the camera and your fingers pointing up.
- Use good, even lighting.
- To move without drawing, switch to two fingers, move, then go back to one finger.
- If the lines look shaky, raise `SMOOTHING` near the top of `air_canvas.py` (for
  example to `0.7`). If they lag behind your finger, lower it.
- If the FPS is low, close other programs and use brighter light. Many webcams
  deliver fewer frames per second in dim light.
