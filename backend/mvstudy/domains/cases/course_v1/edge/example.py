from pathlib import Path

from PIL import Image, ImageChops

folder = Path(__file__).parent
gray = Image.open(folder / "sample.png").convert("L")
width, height = gray.size
low, high = 50, 150

# 用 x 左右各一个像素的灰度差表示变化量，首尾两列不参与。
left = gray.crop((0, 0, width - 2, height))
right = gray.crop((2, 0, width, height))
delta = ImageChops.difference(left, right)
levels = delta.point(lambda d: 255 if d >= high else 128 if d >= low else 0)
result = Image.new("L", gray.size)
result.paste(levels, (1, 0))
print("弱边、强边像素：", result.histogram()[128], result.histogram()[255])
result.save(folder / "result.png")
