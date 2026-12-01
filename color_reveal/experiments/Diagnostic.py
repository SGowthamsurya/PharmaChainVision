from PIL import Image
import numpy as np
import os

# Load the debug image from position 4
debug_img = Image.open("DEBUG_char_4_BLUE.png").convert('L')
extracted = np.array(debug_img)

# Load templates
template_1 = Image.open("templates/1.png").convert('L')
template_1 = template_1.resize((50, 100))
template_1_array = np.array(template_1)
template_1_array = np.where(template_1_array > 128, 255, 0).astype(np.uint8)

template_2 = Image.open("templates/2.png").convert('L')
template_2 = template_2.resize((50, 100))
template_2_array = np.array(template_2)
template_2_array = np.where(template_2_array > 128, 255, 0).astype(np.uint8)

# Compare
def compare(img1, img2):
    matches = np.sum(img1 == img2)
    total = img1.size
    return matches / total

score_1 = compare(extracted, template_1_array)
score_2 = compare(extracted, template_2_array)

print("="*60)
print("DIAGNOSTIC: Position 4 (Should be '2')")
print("="*60)
print(f"\nSimilarity to '1' template: {score_1:.2%}")
print(f"Similarity to '2' template: {score_2:.2%}")
print()

if score_1 > score_2:
    print(f"❌ Template '1' matches better by {(score_1-score_2)*100:.1f}%")
    print("\nPossible issues:")
    print("  1. The encoder might be creating '2' differently than expected")
    print("  2. The template for '2' doesn't match the encoder's pattern")
    print("  3. Check if templates/2.png matches the encoded '2' pattern")
else:
    print(f"✓ Template '2' matches better by {(score_2-score_1)*100:.1f}%")
    print("\nThe template matching should work - check the threshold logic")

print("\n" + "="*60)

# Create a visual comparison
comparison = Image.new('RGB', (150, 100))
pixels = comparison.load()

for y in range(100):
    for x in range(50):
        # Extracted (left)
        if extracted[y, x] > 128:
            pixels[x, y] = (255, 0, 0)  # Red
        
        # Template 1 (middle)
        if template_1_array[y, x] > 128:
            pixels[x + 50, y] = (0, 255, 0)  # Green
        
        # Template 2 (right)
        if template_2_array[y, x] > 128:
            pixels[x + 100, y] = (0, 0, 255)  # Blue

comparison.save("DIAGNOSTIC_comparison.png")
print("\n✓ Saved visual comparison: DIAGNOSTIC_comparison.png")
print("  Red = Extracted | Green = Template '1' | Blue = Template '2'")