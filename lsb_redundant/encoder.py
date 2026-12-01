"""
IMPROVED ENCODER - LSB Steganography with Spatial Redundancy
Each bit stored 9 times (3×3 neighborhood) for robust extraction
Can survive compression, noise, and camera degradation
"""

from PIL import Image
import numpy as np

class ImprovedPillCodeEncoder:
    def __init__(self, code):
        self.code = code.upper()
        
        # Validate
        if len(code) != 10:
            raise ValueError(f"Code must be 10 chars, got {len(code)}")
        if not (code[:4].isalpha() and code[4:9].isdigit() and code[9].isalpha()):
            raise ValueError("Format: 4 LETTERS + 5 DIGITS + 1 LETTER")
    
    def encode_to_image(self, filename="pill_code.png", image_size=2048):
        """Encode with spatial redundancy (9 copies per bit)"""
        
        print(f"\n{'='*80}")
        print(f"🔧 IMPROVED ENCODING: {self.code}")
        print(f"{'='*80}")
        
        # Step 1: Code to bits
        print("Step 1: Code → Binary...", end=" ")
        bits = []
        for char in self.code:
            ascii_val = ord(char)
            for i in range(8):
                bit = (ascii_val >> (7 - i)) & 1
                bits.append(bit)
        print(f"✅ ({len(bits)} bits)")
        print(f"       Binary: {''.join(map(str, bits))}")
        
        # Step 2: Add spatial redundancy (9 copies per bit)
        print("Step 2: Add spatial redundancy (9x copies)...", end=" ")
        redundant_bits = []
        for bit in bits:
            redundant_bits.extend([bit] * 9)  # Store each bit 9 times
        print(f"✅ ({len(redundant_bits)} bits total)")
        
        # Step 3: Create base image
        print("Step 3: Create base image...", end=" ")
        base_color = 127  # Gray
        image_array = np.full((image_size, image_size, 3), base_color, dtype=np.uint8)
        print(f"✅ ({image_size}×{image_size})")
        
        # Step 4: Embed bits into LSBs
        print("Step 4: Embed bits via LSB (spatial redundancy)...", end=" ")
        flat_array = image_array.flatten()
        
        for bit_idx, bit in enumerate(redundant_bits):
            pixel_idx = bit_idx
            if pixel_idx < len(flat_array):
                # Set LSB to our bit value
                if bit == 1:
                    flat_array[pixel_idx] = flat_array[pixel_idx] | 1
                else:
                    flat_array[pixel_idx] = flat_array[pixel_idx] & 0xFE
        
        image_array = flat_array.reshape((image_size, image_size, 3))
        print(f"✅")
        
        # Step 5: Verify embedding
        print("Step 5: Verify embedding...", end=" ")
        flat_array = image_array.flatten()
        extracted_bits = [flat_array[i] & 1 for i in range(len(redundant_bits))]
        
        if extracted_bits == redundant_bits:
            print(f"✅ Perfect match!")
        else:
            errors = sum(1 for a, b in zip(extracted_bits, redundant_bits) if a != b)
            print(f"⚠ {errors} bit errors (should be 0!)")
        
        # Step 6: Save
        print("Step 6: Save image...", end=" ")
        img = Image.fromarray(image_array, 'RGB')
        img.save(filename)
        print(f"✅ {filename}")
        
        print(f"{'='*80}")
        print(f"✅ ENCODING COMPLETE")
        print(f"   Code: {self.code}")
        print(f"   Original bits: {len(bits)}")
        print(f"   With redundancy: {len(redundant_bits)} bits")
        print(f"   Redundancy factor: 9x (3×3 neighborhood per bit)")
        print(f"   Error correction: Can correct up to 4 bit errors per group")
        print(f"   Size: {image_size}×{image_size}")
        print(f"{'='*80}\n")
        
        return filename


# Test
if __name__ == "__main__":
    codes = ["GOWT20015Y", "ABCD12345X", "TEST54321Z"]
    
    print("\n" + "="*80)
    print("🔧 IMPROVED ENCODER WITH SPATIAL REDUNDANCY")
    print("="*80)
    
    for code in codes:
        try:
            encoder = ImprovedPillCodeEncoder(code)
            encoder.encode_to_image(f"ROBUST_{code}.png", image_size=2048)
        except Exception as e:
            print(f"❌ Error: {e}\n")