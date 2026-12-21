from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

# 这里传入的是内角点数，不是黑白方格数。
shape = (7, 7)
padded = cv.copyMakeBorder(gray, 8, 8, 8, 8, cv.BORDER_CONSTANT, value=255)
found, points = cv.findChessboardCorners(padded, shape)
if not found:
    raise ValueError("未找到指定的内角点网格，请检查行列数和白边。")

overlay = cv.cvtColor(gray, cv.COLOR_GRAY2BGR)
cv.drawChessboardCorners(overlay, shape, points - 8, found)
result = cv.cvtColor(overlay, cv.COLOR_BGR2RGB)
print("内角点：", len(points))
Image.fromarray(result).save(folder / "result.png")
