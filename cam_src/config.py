import math
import cv2
import numpy as np


cam2 = f"v4l2src device=/dev/video-cam2 io-mode=2 " \
              f"! image/jpeg, width=1280, height=720, framerate=30/1, format=MJPG " \
              f"! nvv4l2decoder mjpeg=1 " \
              f"! nvvidconv " \
              f"! video/x-raw, format=BGRx " \
              f"! videoconvert " \
              f"! video/x-raw, format=BGR " \
              f"! appsink max-buffers=1 drop=1"

