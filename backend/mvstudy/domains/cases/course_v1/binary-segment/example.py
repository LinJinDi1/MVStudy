from pathlib import Path

import numpy as np
from PIL import Image

folder = Path(__file__).parent
gray = np.asarray(Image.open(folder / "sample.png").convert("L"))

threshold, invert = 127, False
foreground = gray >= threshold
if invert:
    foreground = ~foreground
result = foreground.astype(np.uint8) * 255
print("前景面积（像素）：", int(foreground.sum()))
Image.fromarray(result).save(folder / "result.png")
