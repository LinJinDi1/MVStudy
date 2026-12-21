from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

# 在这幅合成图上直接计算梯度。真实噪声较大时可先平滑。
low, high = 50, 150
result = cv.Canny(gray, low, high)
print("左半边、右半边的边缘像素：",
      cv.countNonZero(result[:, :192]), cv.countNonZero(result[:, 192:]))
Image.fromarray(result).save(folder / "result.png")
