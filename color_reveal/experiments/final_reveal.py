from PIL import Image

img = Image.open("test.png")
pixels = img.load()

width, height = img.size   # width == height now

# 3 side-by-side reveal panels
output = Image.new("RGB", (width * 3, height))
new_pixels = output.load()

for x in range(width):
    for y in range(height):

        r, g, b = pixels[x, y]

        # LEFT → Red digits (first 5)
        if r > 120:
            new_pixels[x, y] = (255, 0, 0)
        else:
            new_pixels[x, y] = (0, 0, 0)

        # CENTER → Blue digits (next 4)
        if b > 120:
            new_pixels[x + width, y] = (0, 0, 255)
        else:
            new_pixels[x + width, y] = (0, 0, 0)

        # RIGHT → Green digit (last)
        if g > 120:
            new_pixels[x + width * 2, y] = (0, 255, 0)
        else:
            new_pixels[x + width * 2, y] = (0, 0, 0)

output.save("REVEALED_pan_format.png")
print("Revealed image created.")
