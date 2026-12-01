from PIL import Image

img = Image.open("hidden_pan_format.png")
pixels = img.load()

width, height = img.size

# Create separate images
red_img = Image.new("RGB", (width, height))
blue_img = Image.new("RGB", (width, height))
green_img = Image.new("RGB", (width, height))

red_pixels = red_img.load()
blue_pixels = blue_img.load()
green_pixels = green_img.load()

for x in range(width):
    for y in range(height):

        r, g, b = pixels[x, y]

        # Red reveal
        if r > 120:
            red_pixels[x, y] = (255, 255, 255)
        else:
            red_pixels[x, y] = (0, 0, 0)

        # Blue reveal
        if b > 120:
            blue_pixels[x, y] = (255, 255, 255)
        else:
            blue_pixels[x, y] = (0, 0, 0)

        # Green reveal
        if g > 120:
            green_pixels[x, y] = (255, 255, 255)
        else:
            green_pixels[x, y] = (0, 0, 0)

red_img.save("red_reveal.png")
blue_img.save("blue_reveal.png")
green_img.save("green_reveal.png")

print("Separate reveal images created.")
