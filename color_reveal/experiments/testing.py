from PIL import Image

width = 400
height = 400

base_color = (120, 120, 120)
img = Image.new("RGB", (width, height), base_color)
pixels = img.load()

red_offset = 3
blue_offset = 3

# -------- Draw 7 in RED channel --------

# Top horizontal line
for x in range(120, 280):
    for y in range(100, 110):
        r, g, b = pixels[x, y]
        pixels[x, y] = (r + red_offset, g, b)

# Diagonal line
for i in range(0, 160):
    x = 280 - i
    y = 110 + i
    if 0 <= x < width and 0 <= y < height:
        r, g, b = pixels[x, y]
        pixels[x, y] = (r + red_offset, g, b)

# -------- Draw 8 in BLUE channel --------

center_x = 200
top_outer = 40
bottom_outer = 50
thickness = 10

top_inner = top_outer - thickness
bottom_inner = bottom_outer - thickness

top_center_y = 170
bottom_center_y = top_center_y + top_outer + bottom_outer

for x in range(width):
    for y in range(height):

        # Top circle
        top_dist = (x - center_x)**2 + (y - top_center_y)**2
        if top_inner**2 < top_dist < top_outer**2:
            r, g, b = pixels[x, y]
            pixels[x, y] = (r, g, b + blue_offset)

        # Bottom circle
        bottom_dist = (x - center_x)**2 + (y - bottom_center_y)**2
        if bottom_inner**2 < bottom_dist < bottom_outer**2:
            r, g, b = pixels[x, y]
            pixels[x, y] = (r, g, b + blue_offset)

img.save("hidden_code.png")
print("Hidden image created.")
