from PIL import Image

img = Image.open("hidden_012.png")
pixels = img.load()

width, height = img.size

output = Image.new("RGB", (width * 2, height))
new_pixels = output.load()

for x in range(width):
    for y in range(height):
        r, g, b = pixels[x, y]

        # LEFT SIDE → reveal 7 (Red)
        if r > 121:
            new_pixels[x, y] = (255, 0, 0)
        else:
            new_pixels[x, y] = (0, 0, 0)

        # RIGHT SIDE → reveal 8 (Blue)
        if b > 121:
            new_pixels[x + width, y] = (0, 0, 255)
        else:
            new_pixels[x + width, y] = (0, 0, 0)

output.save("revealed_both.png")
print("Revealed image created.")
