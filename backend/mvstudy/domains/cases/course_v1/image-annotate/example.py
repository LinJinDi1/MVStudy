from pathlib import Path

from PIL import Image, ImageDraw

folder = Path(__file__).parent
image = Image.open(folder / "sample.png").convert("RGB")
width, height, label = 40, 40, "object"
x = (image.width - width) // 2
y = (image.height - height) // 2

# Pillow 矩形包含两个端点，所以右下角各减一。
box = (x, y, x + width - 1, y + height - 1)
draw = ImageDraw.Draw(image)
draw.rectangle(box, outline="#ff4422", width=2)
draw.multiline_text((x, max(0, y - 18)), label, fill="white",
                    stroke_width=1, stroke_fill="black")
print("边框：", box)
image.save(folder / "result.png")
