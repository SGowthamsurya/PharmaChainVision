import cv2
import numpy as np
from scipy.fftpack import dct
from collections import Counter

# DCT function
def apply_dct(block):
    """Apply 2D DCT to an 8x8 block"""
    return dct(dct(block.T, norm='ortho').T, norm='ortho')

def extract_watermark_dct(image, bit_length=80):
    """
    Extract watermark from DCT coefficients
    
    Args:
        image: Watermarked image (can be from camera)
        bit_length: Expected length of binary watermark (10 chars = 80 bits)
    
    Returns:
        Extracted binary string
    """
    
    # Convert to YCrCb
    if len(image.shape) == 3:
        img_ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        y_channel = img_ycrcb[:, :, 0].astype(np.float32)
    else:
        y_channel = image.astype(np.float32)
    
    height, width = y_channel.shape
    
    # Ensure dimensions are multiples of 8
    height = (height // 8) * 8
    width = (width // 8) * 8
    y_channel = y_channel[:height, :width]
    
    # Extract positions (must match encoder.embed_in_block)
    embed_positions = [(3, 4), (4, 3), (3, 5), (5, 3), (4, 4)]
    
    extracted_bits = []
    
    for i in range(0, height - 8, 8):
        for j in range(0, width - 8, 8):
            if len(extracted_bits) >= bit_length:
                break
            
            # Extract 8x8 block
            block = y_channel[i:i+8, j:j+8]
            
            # Apply DCT
            dct_block = apply_dct(block)
            
            # Extract bit using majority voting from multiple positions
            votes = []
            for pos in embed_positions:
                # Positive coefficient suggests bit=1, negative suggests bit=0
                votes.append(1 if dct_block[pos] > 0 else 0)
            
            # Majority vote
            bit = Counter(votes).most_common(1)[0][0]
            extracted_bits.append(str(bit))
        
        if len(extracted_bits) >= bit_length:
            break
    
    return ''.join(extracted_bits[:bit_length])

def binary_to_text(binary_str):
    """Convert binary string back to text"""
    # Split into 8-bit chunks
    chars = []
    for i in range(0, len(binary_str), 8):
        byte = binary_str[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    return ''.join(chars)

def preprocess_camera_image(image):
    """
    Preprocess camera-captured image for better extraction
    """
    # Resize if too large (cameras often capture high-res)
    max_size = 1000
    height, width = image.shape[:2]
    if max(height, width) > max_size:
        scale = max_size / max(height, width)
        new_width = int(width * scale)
        new_height = int(height * scale)
        image = cv2.resize(image, (new_width, new_height))
    
    # Denoise (camera noise reduction)
    image = cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
    
    # Enhance contrast slightly
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    enhanced = cv2.merge([l, a, b])
    image = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
    
    return image

def extract_code(image_path, from_camera=False):
    """
    Extract code from watermarked image
    
    Args:
        image_path: Path to image file
        from_camera: Set True if image was captured by camera
    """
    
    print("="*60)
    print("DCT WATERMARK EXTRACTOR")
    print("="*60)
    
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print(f"ERROR: Could not load image: {image_path}")
        return None
    
    print(f"\n✓ Loaded image: {img.shape}")
    
    # Preprocess if from camera
    if from_camera:
        print("📸 Preprocessing camera image...")
        img = preprocess_camera_image(img)
        print(f"   Preprocessed size: {img.shape}")
    
    # Extract watermark
    print("\n🔍 Extracting watermark from DCT coefficients...")
    binary = extract_watermark_dct(img, bit_length=80)
    
    print(f"   Extracted {len(binary)} bits")
    
    # Convert to text
    code = binary_to_text(binary)
    
    # Validate and clean
    code = ''.join(c for c in code if c.isprintable())
    
    return code

# Main execution
if __name__ == "__main__":
    import sys
    
    # Check if image file provided
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        from_camera = "--camera" in sys.argv
    else:
        image_path = "dct_watermarked.png"
        from_camera = False
    
    try:
        extracted = extract_code(image_path, from_camera=from_camera)
        
        print("\n" + "="*60)
        print(f"EXTRACTED CODE: {extracted}")
        print("="*60)
        
        # Validate format
        if len(extracted) == 10:
            if extracted[:4].isalpha() and extracted[4:9].isdigit() and extracted[9].isalpha():
                print("✓ VALID FORMAT!")
                print(f"  Code breakdown:")
                print(f"    Letters: {extracted[:4]}")
                print(f"    Digits:  {extracted[4:9]}")
                print(f"    Letter:  {extracted[9]}")
            else:
                print("⚠ Extracted but format may be corrupted")
        else:
            print(f"⚠ Unexpected length: {len(extracted)} (expected 10)")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    print("\nUSAGE:")
    print("  Direct file:   python dct_decoder.py dct_watermarked.png")
    print("  Camera photo:  python dct_decoder.py camera_photo.jpg --camera")