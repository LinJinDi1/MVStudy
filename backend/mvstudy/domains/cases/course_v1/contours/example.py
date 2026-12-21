from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

threshold, min_area = 127, 300
_, mask = cv.threshold(gray, threshold, 255, cv.THRESH_BINARY)
contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
kept = [curve for curve in contours if cv.contourArea(curve) >= min_area]

# 仅勾画外边界，零件中间的孔不另计。
result = cv.cvtColor(gray, cv.COLOR_GRAY2RGB)
cv.drawContours(result, kept, -1, (255, 70, 0), 2)
print("外轮廓面积：", sorted(cv.contourArea(curve) for curve in kept))
Image.fromarray(result).save(folder / "result.png")
