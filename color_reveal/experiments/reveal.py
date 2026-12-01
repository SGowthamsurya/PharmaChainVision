from PIL import Image

# Open the hidden image
img = Image.open("hidden_code.png")
pixels = img.load()

width, height = img.size

# Create new image for output
revealed = Image.new("RGB", (width, height))
new_pixels = revealed.load()

for x in range(width):
    for y in range(height):
        r, g, b = pixels[x, y]

        # Amplify red difference
        if r > 121:   # threshold between 120 and 123
            new_pixels[x, y] = (255, 0, 0)  # make hidden part bright red
        else:
            new_pixels[x, y] = (0, 0, 0)    # background black

# Save result
revealed.save("revealed8.png")

print("Hidden number revealed successfully.")
