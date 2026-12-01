from PIL import Image

# Image size
width = 400
height = 400

# Base color (almost flat gray)
base_color = (120, 120, 120)

# Slightly different color for hidden number
hidden_color = (123, 120, 120)  # very tiny difference in Red channel

# Create new image
img = Image.new("RGB", (width, height), base_color)
pixels = img.load()

# Function to draw number 8 manually
for x in range(width):
    for y in range(height):

        # Top circle of 8
        if ((x - 200)**2 + (y - 140)**2 < 40**2 and
            (x - 200)**2 + (y - 140)**2 > 30**2):
            pixels[x, y] = hidden_color

        # Bottom circle of 8
        if ((x - 200)**2 + (y - 260)**2 < 40**2 and
            (x - 200)**2 + (y - 260)**2 > 30**2):
            pixels[x, y] = hidden_color

# Save image
img.save("hidden8.png")

print("Image created successfully.")
