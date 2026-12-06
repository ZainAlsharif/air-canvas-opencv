# Air Canvas: draw in the air with your finger, using OpenCV and MediaPipe.
#
#   - Index finger up:            draw (or erase, if the eraser is selected)
#   - Index + middle finger up:   select mode. Move your fingers into the header
#                                 at the top to pick a color or the eraser.
#   - Any other hand pose:        the pen is lifted
#   - Press Q or close the window to quit.

import os
import time

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision


# ---------------------------------------------------------------------------
# 1. Settings
# ---------------------------------------------------------------------------

# Size of the camera image. The header images are 1280 pixels wide, so we match them.
WIDTH, HEIGHT = 1280, 720

# The tools in the header, from left to right.
TOOLS = ["black", "pink", "blue", "eraser"]

# Color of each tool in BGR (OpenCV's color order), taken from the header images.
# The eraser simply paints white, the color of the empty canvas.
COLORS = {
    "black": (64, 58, 59),
    "pink": (196, 172, 244),
    "blue": (233, 198, 164),
    "eraser": (255, 255, 255),
}

BRUSH_SIZE = 15
ERASER_SIZE = 50

# How much to smooth the finger's movement: 0 = no smoothing, 0.9 = very smooth.
SMOOTHING = 0.5

# MediaPipe numbers the 21 points of the hand. These are the ones we use.
INDEX_TIP, INDEX_JOINT = 8, 6
MIDDLE_TIP, MIDDLE_JOINT = 12, 10

WINDOW = "Air Canvas"


# ---------------------------------------------------------------------------
# 2. Load the header images (one for each selected tool)
# ---------------------------------------------------------------------------

folder = os.path.dirname(os.path.abspath(__file__))
headers = {}
for tool_name in TOOLS:
    image = cv2.imread(os.path.join(folder, f"header_{tool_name}.jpg"))
    if image is None:
        raise SystemExit(f"Could not find header_{tool_name}.jpg next to air_canvas.py")
    headers[tool_name] = image

header_height = headers["black"].shape[0]


# ---------------------------------------------------------------------------
# 3. Set up the hand tracker
# ---------------------------------------------------------------------------
# MediaPipe finds the hand in each frame and gives us 21 points on it, such as
# the fingertips and knuckles. It needs the model file hand_landmarker.task.

options = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(folder, "hand_landmarker.task")),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
)
hand_tracker = vision.HandLandmarker.create_from_options(options)


# ---------------------------------------------------------------------------
# 4. Set up the webcam, the window and the canvas
# ---------------------------------------------------------------------------

camera = cv2.VideoCapture(0)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)

# The canvas is a white "sheet of paper" that we draw on. It is kept separate
# from the camera image so the drawing stays on screen between frames.
canvas = np.full((HEIGHT, WIDTH, 3), 255, np.uint8)

tool = "black"        # the tool that is currently selected
smooth_point = None   # the fingertip position after smoothing
prev_point = None     # the fingertip position in the previous frame (start of the next line)
frame_number = 0      # MediaPipe needs a number that goes up with every frame
prev_time = time.perf_counter()   # when the previous frame was shown, for the FPS counter


while True:

    # -----------------------------------------------------------------------
    # 5. Read a frame from the webcam
    # -----------------------------------------------------------------------
    ok, frame = camera.read()
    if not ok:
        print("Could not read from the webcam.")
        break

    frame = cv2.flip(frame, 1)                   # mirror it, so moving right draws to the right
    frame = cv2.resize(frame, (WIDTH, HEIGHT))   # make sure it matches the header width

    # -----------------------------------------------------------------------
    # 6. Find the hand
    # -----------------------------------------------------------------------
    # MediaPipe expects RGB colors, while OpenCV uses BGR.
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame_number += 1
    result = hand_tracker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb),
                                           frame_number)

    # -----------------------------------------------------------------------
    # 7. Put the drawing and the header on the camera image
    # -----------------------------------------------------------------------
    # Copy every pixel that is not white paper from the canvas onto the camera image.
    drawn = np.any(canvas != 255, axis=2)
    frame[drawn] = canvas[drawn]

    # Show the header of the selected tool at the top.
    frame[:header_height] = headers[tool]

    if not result.hand_landmarks:
        # No hand in view, so the current line ends.
        smooth_point = None
        prev_point = None

    else:
        hand = result.hand_landmarks[0]

        # -------------------------------------------------------------------
        # 8. Check which fingers are up
        # -------------------------------------------------------------------
        # A finger is up when its tip is higher than its middle joint.
        # (In images, y gets smaller as you go up.)
        index_up = hand[INDEX_TIP].y < hand[INDEX_JOINT].y
        middle_up = hand[MIDDLE_TIP].y < hand[MIDDLE_JOINT].y

        # MediaPipe gives positions from 0 to 1, so multiply by the image size to get pixels.
        index_tip = (int(hand[INDEX_TIP].x * WIDTH), int(hand[INDEX_TIP].y * HEIGHT))
        middle_tip = (int(hand[MIDDLE_TIP].x * WIDTH), int(hand[MIDDLE_TIP].y * HEIGHT))

        # -------------------------------------------------------------------
        # 9. Smooth the fingertip position
        # -------------------------------------------------------------------
        # Mixing the new position with the previous one removes jitter, so the
        # lines come out smooth instead of shaky.
        if smooth_point is None:
            smooth_point = index_tip
        else:
            x = int(SMOOTHING * smooth_point[0] + (1 - SMOOTHING) * index_tip[0])
            y = int(SMOOTHING * smooth_point[1] + (1 - SMOOTHING) * index_tip[1])
            smooth_point = (x, y)
        x, y = smooth_point

        # -------------------------------------------------------------------
        # 10. Index + middle finger up: select a color or the eraser
        # -------------------------------------------------------------------
        if index_up and middle_up:
            prev_point = None   # lift the pen

            # The header is split into 4 equal parts, one for each tool.
            if y < header_height:
                section = x * len(TOOLS) // WIDTH
                section = min(max(section, 0), len(TOOLS) - 1)   # stay in range at the edges
                tool = TOOLS[section]

            # Show a rectangle between the two fingertips in the selected color.
            cv2.rectangle(frame, (x, y - 25), (middle_tip[0], middle_tip[1] + 25),
                          COLORS[tool], cv2.FILLED)

        # -------------------------------------------------------------------
        # 11. Only the index finger up: draw or erase
        # -------------------------------------------------------------------
        # We connect the previous fingertip position to the current one with a line.
        elif index_up:
            size = ERASER_SIZE if tool == "eraser" else BRUSH_SIZE

            if y < header_height:
                prev_point = None   # don't draw underneath the header
            else:
                if prev_point is None:
                    prev_point = smooth_point
                cv2.line(canvas, prev_point, smooth_point, COLORS[tool], size)
                prev_point = smooth_point

            # Show a dot at the fingertip in the selected color.
            cv2.circle(frame, smooth_point, size // 2, COLORS[tool], cv2.FILLED)

        # Any other hand pose: lift the pen.
        else:
            prev_point = None

    # -----------------------------------------------------------------------
    # 12. Show the result and quit when Q is pressed or the window is closed
    # -----------------------------------------------------------------------
    # FPS (frames per second): 1 divided by the time this frame took.
    # max(..., 1e-9) avoids dividing by zero.
    current_time = time.perf_counter()
    fps = 1 / max(current_time - prev_time, 1e-9)
    prev_time = current_time

    # Write the FPS in green in the bottom-left corner.
    cv2.putText(frame, f"FPS: {fps:.1f}",
                (20, HEIGHT - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8, (0, 255, 0), 2)

    cv2.imshow(WINDOW, frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

    # If the window was closed with the X button, stop. Otherwise imshow would open it again.
    if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
        break


hand_tracker.close()
camera.release()
cv2.destroyAllWindows()
