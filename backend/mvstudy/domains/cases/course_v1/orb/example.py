from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

limit = 300
detector = cv.ORB_create(nfeatures=limit, edgeThreshold=5, patchSize=15, fastThreshold=5)
points, descriptors = detector.detectAndCompute(gray, None)
# 多尺度检测可能出现同分点，按响应排序后再截断。
points = sorted(points, key=lambda point: point.response, reverse=True)[:limit]
result = cv.drawKeypoints(gray, points, None, color=(0, 255, 0))
print("保留的关键点：", len(points))
Image.fromarray(result).save(folder / "result.png")
