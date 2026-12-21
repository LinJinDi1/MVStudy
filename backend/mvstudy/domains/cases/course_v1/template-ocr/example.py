from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

min_area, invert = 20, False
mode = cv.THRESH_BINARY_INV if invert else cv.THRESH_BINARY
_, mask = cv.threshold(gray, 0, 255, mode | cv.THRESH_OTSU)
_, _, stats, _ = cv.connectedComponentsWithStats(mask, connectivity=8)
result = cv.cvtColor(gray, cv.COLOR_GRAY2RGB)

# 第 0 个标签是背景。连通域面积指像素数，不是外框的面积。
for x, y, width, height, area in stats[1:]:
    if area >= min_area:
        cv.rectangle(result, (x, y), (x + width - 1, y + height - 1), (255, 70, 0), 1)
        print("候选区：", x, y, width, height, "面积：", area)
Image.fromarray(result).save(folder / "result.png")
