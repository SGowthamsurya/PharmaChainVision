import cv2
from PIL import Image

# ==============================
# IMAGE PROCESS FUNCTION
# ==============================
def process_image(image_path):

    img = Image.open(image_path)
    pixels = img.load()
    width, height = img.size

    red_img = Image.new("RGB", (width, height))
    blue_img = Image.new("RGB", (width, height))
    green_img = Image.new("RGB", (width, height))

    red_pixels = red_img.load()
    blue_pixels = blue_img.load()
    green_pixels = green_img.load()

    for x in range(width):
        for y in range(height):

            r, g, b = pixels[x, y]

            red_pixels[x, y] = (255, 255, 255) if r > 120 else (0, 0, 0)
            blue_pixels[x, y] = (255, 255, 255) if b > 120 else (0, 0, 0)
            green_pixels[x, y] = (255, 255, 255) if g > 120 else (0, 0, 0)

    red_img.save("red_reveal.png")
    blue_img.save("blue_reveal.png")
    green_img.save("green_reveal.png")


# ==============================
# CAMERA SECTION
# ==============================
cap = cv2.VideoCapture(0)

selected_image = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Camera", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('1'):
        selected_image = "test.png"
        cv2.putText(frame, "Image Captured", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Camera", frame)
        cv2.waitKey(700)
        break

    elif key == ord('2'):
        selected_image = "hidden_pan_format.png"
        cv2.putText(frame, "Image Captured", (50, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Camera", frame)
        cv2.waitKey(700)
        break

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

# Process silently after camera closes
if selected_image:
    process_image(selected_image)
