from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
image = Image.open(folder / "sample.png").convert("RGB")

# Pillow 给出 RGB 排列，转换时不能误用 COLOR_BGR2HSV。
hue_min, hue_max, min_saturation = 35, 85, 80
hsv = cv.cvtColor(np.asarray(image), cv.COLOR_RGB2HSV)
result = cv.inRange(hsv, (hue_min, min_saturation, 50), (hue_max, 255, 255))
print("选中像素：", cv.countNonZero(result))
Image.fromarray(result).save(folder / "result.png")
