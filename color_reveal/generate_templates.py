from PIL import Image

# Encoder settings
digit_width = 50
digit_height = 100
thickness = 6
half_height = digit_height // 2

# Segment definitions from YOUR encoder
segments = {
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

    "A": ["top","middle","left","right"],
    "B": ["top","middle","bottom","left","iso_b_top","right_bottom_half"],
    "C": ["top","bottom","left"],
    "D": ["left","diag_d_top","diag_d_bottom"],
    "E": ["top","middle","bottom","left"],
    "F": ["top","middle","left"],
    "G": ["top","bottom","left","right_bottom"],
    "H": ["middle","left","right"],
    "I": ["top","bottom","center_vertical"],
    "J": ["bottom","right"],
    "K": ["left","diag_k_top","diag_r_leg"],
    "L": ["bottom","left"],
    "M": ["left","right","diag_m_right","diag_y_left"],
    "N": ["left","right","diagonal_zero"],
    "O": ["top","bottom","left","right"],
    "P": ["top","middle","left","right_top"],
    "Q": ["top","bottom","left","right","diag_w_right"],
    "R": ["top","middle","left","right_top_half","diag_r_leg"],
    "S": ["top","bottom","diagonal_zero"],
    "T": ["top","center_vertical"],
    "U": ["bottom","left","right"],
    "V": ["diag_v_right","diag_v_left"],
    "W": ["left","right","diag_w_left","diag_w_right"],
    "X": ["diagonal_z","diagonal_zero"],
    "Y": ["diag_y_left","diagonal_z"],
    "Z": ["top","bottom","diagonal_z"]
}

def draw_character_template(char):
    """Draw a character exactly as the encoder does"""
    img = Image.new("L", (digit_width, digit_height), 0)  # Black background
    pixels = img.load()
    
    seg = segments.get(char, [])
    
    for x in range(digit_width):
        for y in range(digit_height):
            draw = False
            
            # Basic segments (EXACTLY from encoder)
            if "top" in seg and y < thickness:
                draw = True
            
            if "bottom" in seg and y > digit_height - thickness:
                draw = True
            
            if "middle" in seg and half_height - thickness < y < half_height + thickness:
                draw = True
            
            if "left" in seg and x < thickness:
                draw = True
            
            if "right" in seg and x > digit_width - thickness:
                draw = True
            
            if "left_top" in seg and x < thickness and y < half_height:
                draw = True
            
            if "left_bottom" in seg and x < thickness and y > half_height:
                draw = True
            
            if "right_top" in seg and x > digit_width - thickness and y < half_height:
                draw = True
            
            if "right_bottom" in seg and x > digit_width - thickness and y > half_height:
                draw = True
            
            if "center_vertical" in seg and digit_width//2 - thickness < x < digit_width//2 + thickness:
                draw = True
            
            if "right_bottom_half" in seg and x > digit_width - thickness and y > half_height:
                draw = True
            
            if "right_top_half" in seg and x > digit_width - thickness and y < half_height:
                draw = True
            
            # Diagonals
            if "diagonal_z" in seg:
                expected_x = digit_width - int((y * digit_width) / digit_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diagonal_zero" in seg:
                expected_x = int((y * digit_width) / digit_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_r_leg" in seg and y >= half_height:
                adjusted = y - half_height
                expected_x = int((adjusted * digit_width) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_y_left" in seg and y <= half_height:
                expected_x = int((y * (digit_width // 2)) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_m_right" in seg and y <= half_height:
                expected_x = digit_width - int((y * (digit_width // 2)) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_k_top" in seg and y <= half_height:
                expected_x = digit_width - int((y * digit_width) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_w_left" in seg and y >= half_height:
                adjusted = y - half_height
                expected_x = (digit_width // 2) - int((adjusted * (digit_width // 2)) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_w_right" in seg and y >= half_height:
                adjusted = y - half_height
                expected_x = (digit_width // 2) + int((adjusted * (digit_width // 2)) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_d_top" in seg and y <= half_height:
                expected_x = int((y * digit_width) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_d_bottom" in seg and y >= half_height:
                adjusted = y - half_height
                expected_x = digit_width - int((adjusted * digit_width) / half_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_v_left" in seg:
                expected_x = int((y * (digit_width // 2)) / digit_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if "diag_v_right" in seg:
                expected_x = digit_width - int((y * (digit_width // 2)) / digit_height)
                if abs(x - expected_x) < thickness:
                    draw = True
            
            if draw:
                pixels[x, y] = 255  # White
    
    return img


# Generate templates for all characters
import os
os.makedirs("templates_corrected", exist_ok=True)

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
ALL_CHARS = LETTERS + DIGITS

print("="*60)
print("GENERATING CORRECTED TEMPLATES FROM ENCODER")
print("="*60)
print()

for char in ALL_CHARS:
    img = draw_character_template(char)
    filename = f"templates_corrected/{char}.png"
    img.save(filename)
    print(f"✓ Generated: {filename}")

print()
print("="*60)
print("DONE!")
print("="*60)
print()
print("Next steps:")
print("1. Compare templates_corrected/2.png with templates/2.png")
print("2. Replace your templates folder with templates_corrected")
print("3. Re-run the extractor")