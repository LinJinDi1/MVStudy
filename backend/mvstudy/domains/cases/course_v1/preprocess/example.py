from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

# 先平滑，再按亮度划分前景。把 k 改为 1 可以关闭平滑。
k, threshold = 3, 128
blurred = cv.GaussianBlur(gray, (k, k), 0)
result = (blurred >= threshold).astype(np.uint8) * 255
print("亮区像素：", cv.countNonZero(result))
Image.fromarray(result).save(folder / "result.png")
