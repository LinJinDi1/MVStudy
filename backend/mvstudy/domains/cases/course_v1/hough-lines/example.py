from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
image = Image.open(folder / "sample.png").convert("RGB")

min_length, max_gap = 60, 10
edges = cv.Canny(np.asarray(image.convert("L")), 50, 150)
lines = cv.HoughLinesP(edges, 1, np.pi / 180, 30,
                       minLineLength=min_length, maxLineGap=max_gap)

# 线两侧都可能被检测到，线段条数不等于车道条数。
result = np.array(image)
if lines is not None:
    for x1, y1, x2, y2 in lines[:, 0]:
        cv.line(result, (x1, y1), (x2, y2), (255, 70, 0), 2)
        print("线段端点：", x1, y1, x2, y2)
Image.fromarray(result).save(folder / "result.png")
