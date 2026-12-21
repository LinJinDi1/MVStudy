from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

strength = 100
enhanced = cv.equalizeHist(gray)
alpha = strength / 100
result = cv.addWeighted(enhanced, alpha, gray, 1 - alpha, 0)
print("灰度范围：", (int(gray.min()), int(gray.max())), "→",
      (int(result.min()), int(result.max())))
Image.fromarray(result).save(folder / "result.png")
