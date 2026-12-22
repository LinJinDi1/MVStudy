from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

# 先用浮点数保留梯度方向和大于 255 的幅值。
dx = cv.Sobel(gray, cv.CV_32F, 1, 0)
dy = cv.Sobel(gray, cv.CV_32F, 0, 1)
magnitude = cv.magnitude(dx, dy)  # 改为 np.abs(dx) 或 np.abs(dy) 查看单方向。
result = (magnitude >= 80).astype(np.uint8) * 255
print("边缘像素：", cv.countNonZero(result))
Image.fromarray(result).save(folder / "result.png")
