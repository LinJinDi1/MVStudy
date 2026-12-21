from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

# 只用零与非零区分背景和前景。
_, mask = cv.threshold(gray, 0, 255, cv.THRESH_BINARY)
kernel = np.ones((3, 3), np.uint8)
result = cv.morphologyEx(mask, cv.MORPH_OPEN, kernel,
                         borderType=cv.BORDER_CONSTANT, borderValue=0)
print("前景像素：", cv.countNonZero(mask), "→", cv.countNonZero(result))
Image.fromarray(result).save(folder / "result.png")
