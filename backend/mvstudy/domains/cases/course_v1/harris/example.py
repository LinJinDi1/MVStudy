from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

quality = 10
response = cv.cornerHarris(gray, blockSize=2, ksize=3, k=0.04)
# 放大强响应区域以便观察；这些像素不能逐一当作独立角点。
peaks = cv.dilate(response, None)
mask = peaks > max(0, response.max()) * (quality / 100)
result = cv.cvtColor(gray, cv.COLOR_GRAY2RGB)
result[mask] = (255, 70, 0)
print("标记像素：", int(mask.sum()))
Image.fromarray(result).save(folder / "result.png")
