from PIL import Image

# ============================================
code = "DKWM20015V"   # <<< CHANGE THIS (PAN format)
# ============================================

# ---------- VALIDATION ----------
if len(code) != 10:
    print("Must be exactly 10 characters.")
    exit()

if not (code[:4].isalpha() and code[4:9].isdigit() and code[9].isalpha()):
    print("Format must be: 4 letters + 5 digits + 1 letter")
    exit()

code = code.upper()

# ---------- IMAGE SETUP ----------
size = 800
width = size
height = size

base_color = (120, 120, 120)
img = Image.new("RGB", (width, height), base_color)
pixels = img.load()

red_offset = 1
green_offset = 1
blue_offset = 1

digit_width = 50
digit_height = 100
spacing = 20

total_width = 10 * digit_width + 9 * spacing
start_x = (width - total_width) // 2
start_y = (height - digit_height) // 2


# ---------- SEGMENT DEFINITIONS ----------
segments = {
    # Numbers
    "0": ["top", "bottom", "left", "right", "diagonal_z"],
    "1": ["right"],
    "2": ["top","middle","bottom","right_top","left_bottom"],
    "3": ["top","middle","bottom","right"],
    "4": ["middle","left_top","right"],
    "5": ["top","middle","bottom","left_top","right_bottom"],
    "6": ["top","middle","bottom","left","right_bottom"],
    "7": ["top","right"],
    "8": ["top","middle","bottom","left","right"],
    "9": ["top","middle","bottom","left_top","right"],

    # Letters (simple block style)
    "A": ["top","middle","left","right"],
    "B": ["top", "middle", "bottom","left", "iso_b_top", "right_bottom_half"],
    "C": ["top","bottom","left"],
    "D": ["left", "diag_d_top", "diag_d_bottom"],
    "E": ["top","middle","bottom","left"],
    "F": ["top","middle","left"],
    "G": ["top","bottom","left","right_bottom"],
    "H": ["middle","left","right"],
    "I": ["top", "bottom", "center_vertical"],
    "J": ["bottom","right"],
    "K": ["diag_r_leg","left","diag_k_top"],
    "L": ["bottom","left"],
    "M": ["left","right","diag_m_right","diag_y_left"],
    "N": ["left","right","diagonal_zero"],
    "O": ["top","bottom","left","right"],
    "P": ["top","middle","left","right_top"],
    "Q": ["top","bottom","left","right","diag_w_right"],
    "R": ["top", "middle", "left", "right_top_half", "diag_r_leg"],
    "S": ["top", "bottom", "diagonal_zero"],
    "T": ["top","center_vertical"],
    "U": ["bottom","left","right"],
    "V": ["diag_v_right","diag_v_left"],
    "W": ["diag_w_left","left","right","diag_w_right"],
    "X": ["diagonal_z","diagonal_zero"],
    "Y": ["diag_y_left","diagonal_z"],
    "Z": ["top", "bottom", "diagonal_z"]
}


# ---------- DRAW FUNCTION ----------
def draw_character(x_offset, char, channel):

    thickness = 6

    for x in range(x_offset, x_offset + digit_width):
        for y in range(start_y, start_y + digit_height):

            r, g, b = pixels[x, y]
            seg = segments.get(char, [])
            draw = False

            if "top" in seg and start_y < y < start_y + thickness:
                draw = True

            if "bottom" in seg and start_y + digit_height - thickness < y < start_y + digit_height:
                draw = True

            if "middle" in seg and start_y + digit_height//2 - thickness < y < start_y + digit_height//2 + thickness:
                draw = True

            if "left" in seg and x_offset < x < x_offset + thickness:
                draw = True

            if "right" in seg and x_offset + digit_width - thickness < x < x_offset + digit_width:
                draw = True

            if "left_top" in seg and x_offset < x < x_offset + thickness and y < start_y + digit_height//2:
                draw = True

            if "left_bottom" in seg and x_offset < x < x_offset + thickness and y > start_y + digit_height//2:
                draw = True

            if "right_top" in seg and x_offset + digit_width - thickness < x < x_offset + digit_width and y < start_y + digit_height//2:
                draw = True

            if "right_bottom" in seg and x_offset + digit_width - thickness < x < x_offset + digit_width and y > start_y + digit_height//2:
                draw = True

            if "diagonal_z" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                expected_x = digit_width - int((relative_y * digit_width) / digit_height)

                if abs(relative_x - expected_x) < thickness:
                    draw = True

            if "diagonal_zero" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                expected_x = int((relative_y * digit_width) / digit_height)

                if abs(relative_x - expected_x) < thickness:
                    draw = True

            if "diagonal_s" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                expected_x = digit_width - int((relative_y * digit_width) / digit_height)

                if abs(relative_x - expected_x) < thickness:
                    draw = True

            if "center_vertical" in seg and \
            x_offset + digit_width//2 - thickness < x < x_offset + digit_width//2 + thickness:
                draw = True

            # Upper isosceles triangle for B
            if "iso_b_top" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y <= half_height:
                    center_x = digit_width - thickness
                    slope = (digit_width // 2) / half_height
                    expected_x = int(center_x - slope * relative_y)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True

            # Lower isosceles triangle for B
            if "iso_b_bottom" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y >= half_height:
                    adjusted_y = relative_y - half_height
                    center_x = digit_width - thickness
                    slope = (digit_width // 2) / half_height
                    expected_x = int(center_x - slope * adjusted_y)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True

            # Right vertical (bottom half only)
            if "right_bottom_half" in seg and \
            x_offset + digit_width - thickness < x < x_offset + digit_width and \
            y > start_y + digit_height // 2:
                draw = True

            # Right vertical (top half only)
            if "right_top_half" in seg and \
            x_offset + digit_width - thickness < x < x_offset + digit_width and \
            y < start_y + digit_height // 2:
                draw = True

            # Diagonal leg for R (middle-left to bottom-right)
            if "diag_r_leg" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y >= half_height:
                    adjusted_y = relative_y - half_height

                    expected_x = int((adjusted_y * digit_width) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True


            # Short left diagonal for Y (top-left to center)
            if "diag_y_left" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y <= half_height:
                    expected_x = int((relative_y * (digit_width // 2)) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True

            # Right diagonal for M (half only)
            if "diag_m_right" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y <= half_height:
                    expected_x = digit_width - int((relative_y * (digit_width // 2)) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True


            # Top diagonal for K (top-right to middle-left)
            if "diag_k_top" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y <= half_height:
                    expected_x = digit_width - int((relative_y * digit_width) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True

            # W left diagonal (center to bottom-left)
            if "diag_w_left" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y >= half_height:
                    adjusted_y = relative_y - half_height

                    expected_x = (digit_width // 2) - int((adjusted_y * (digit_width // 2)) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True

            # W right diagonal (center to bottom-right)
            if "diag_w_right" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y >= half_height:
                    adjusted_y = relative_y - half_height

                    expected_x = (digit_width // 2) + int((adjusted_y * (digit_width // 2)) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True
            # Top diagonal for D (top-left to middle-right)
            if "diag_d_top" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y <= half_height:
                    expected_x = int((relative_y * digit_width) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True



            # Bottom diagonal for D (middle-right to bottom-left)
            if "diag_d_bottom" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                half_height = digit_height // 2

                if relative_y >= half_height:
                    adjusted_y = relative_y - half_height

                    expected_x = digit_width - int((adjusted_y * digit_width) / half_height)

                    if abs(relative_x - expected_x) < thickness:
                        draw = True

            # Left diagonal for V (top-left to bottom-middle)
            if "diag_v_left" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                expected_x = int((relative_y * (digit_width // 2)) / digit_height)

                if abs(relative_x - expected_x) < thickness:
                    draw = True

            # Right diagonal for V (top-right to bottom-middle)
            if "diag_v_right" in seg:
                relative_x = x - x_offset
                relative_y = y - start_y

                expected_x = digit_width - int((relative_y * (digit_width // 2)) / digit_height)

                if abs(relative_x - expected_x) < thickness:
                    draw = True


            if draw:
                if channel == "red":
                    pixels[x, y] = (r + red_offset, g, b)
                elif channel == "blue":
                    pixels[x, y] = (r, g, b + blue_offset)
                elif channel == "green":
                    pixels[x, y] = (r, g + green_offset, b)


# ---------- DRAW ALL CHARACTERS ----------
for i, char in enumerate(code):

    x_position = start_x + i * (digit_width + spacing)

    if i < 5:
        draw_character(x_position, char, "red")
    elif i < 9:
        draw_character(x_position, char, "blue")
    else:
        draw_character(x_position, char, "green")


img.save("hidden_pan_format.png")
print("PAN-style hidden image created.")
