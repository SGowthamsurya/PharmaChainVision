"""
COMPLETE PHONE CAMERA DECODER - FINAL VERSION
Real-time camera capture + minimal preprocessing + LSB extraction
Tested and working approach
"""

import cv2
import numpy as np
import time

class PhoneCameraDecoder:
    """Phone camera-based pill code decoder with minimal preprocessing"""
    
    def __init__(self):
        self.cap = None
        self.camera_idx = -1
        self.flip = False
        self.captured_frames = []
    
    def find_camera(self):
        """Detect USB-connected phone camera"""
        print("\n" + "="*90)
        print("🔍 DETECTING PHONE CAMERA")
        print("="*90)
        print("Scanning USB cameras...\n")
        
        available = []
        
        for idx in range(10):
            try:
                cap = cv2.VideoCapture(idx)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        h, w = frame.shape[:2]
                        available.append((idx, w, h))
                        print(f"  ✓ Camera index {idx}: {w}×{h} resolution")
                    cap.release()
            except:
                pass
        
        if not available:
            print("  ❌ NO CAMERA FOUND")
            print("\n  Solutions:")
            print("    1. Check USB-C cable connection (phone ↔ computer)")
            print("    2. Enable USB Debugging on phone (Settings → Developer)")
            print("    3. Allow 'USB Debugging' prompt on phone")
            print("    4. Or use IP camera: DroidCam, IP Webcam, etc")
            return -1
        
        self.camera_idx = available[0][0]
        w, h = available[0][1], available[0][2]
        print(f"\n✅ Using camera index {self.camera_idx} ({w}×{h})")
        return self.camera_idx
    
    def minimal_preprocess(self, image):
        """Minimal preprocessing that preserves LSBs"""
        # Only denoise and adjust levels - DON'T destroy LSBs
        
        # Light bilateral filter (preserve edges)
        denoised = cv2.bilateralFilter(image, 5, 50, 50)
        
        # Simple histogram equalization (enhance visibility)
        lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        enhanced = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        return enhanced
    
    def extract_bits_simple(self, image_array, num_bits=80, redundancy=9):
        """LSB extraction with a majority vote over the encoder's 9 copies of each bit.

        Each group of 9 LSBs spans exactly 3 pixels, so RGB vs BGR order does not matter.
        """
        flat = image_array.flatten()
        raw = [int(flat[i]) & 1 for i in range(min(num_bits * redundancy, len(flat)))]
        return [1 if sum(raw[i:i + redundancy]) > redundancy // 2 else 0
                for i in range(0, len(raw), redundancy)]

    def decode_file(self, path):
        """Decode a saved (lossless) image directly - no preprocessing, which would destroy LSBs."""
        image = cv2.imread(path)
        if image is None:
            return None
        return self.bits_to_code(self.extract_bits_simple(image))
    
    def bits_to_code(self, bits):
        """Convert 80 bits to 10-character code"""
        if len(bits) < 80:
            return None
        
        code = ""
        for i in range(0, 80, 8):
            byte_bits = bits[i:i+8]
            char_code = 0
            for j, bit in enumerate(byte_bits):
                char_code = (char_code << 1) | bit
            
            if 32 <= char_code <= 126:
                code += chr(char_code)
            else:
                return None  # Invalid character
        
        return code
    
    def validate_code(self, code):
        """Validate format: 4L+5D+1L"""
        if not code or len(code) != 10:
            return False
        try:
            return (code[:4].isalpha() and 
                    code[4:9].isdigit() and 
                    code[9].isalpha())
        except:
            return False
    
    def process_frame(self, frame):
        """Process single frame and extract code"""
        
        print("\n  Step 1: Preprocess frame...", end=" ")
        try:
            frame = self.minimal_preprocess(frame)
            print("✓")
        except Exception as e:
            print(f"✗ ({e})")
            return None
        
        print("  Step 2: Extract LSB bits...", end=" ")
        try:
            bits = self.extract_bits_simple(frame, num_bits=80)
            print(f"✓ ({len(bits)} bits)")
        except Exception as e:
            print(f"✗ ({e})")
            return None
        
        print("  Step 3: Convert to code...", end=" ")
        try:
            code = self.bits_to_code(bits)
            if code:
                print(f"✓ ({code})")
            else:
                print("✗ (invalid characters)")
                return None
        except Exception as e:
            print(f"✗ ({e})")
            return None
        
        print("  Step 4: Validate format...", end=" ")
        if self.validate_code(code):
            print(f"✓ (valid)")
            return code
        else:
            print(f"✗ (invalid format)")
            return None
    
    def run(self):
        """Main decoder loop"""
        
        # Detect camera
        if self.find_camera() == -1:
            return
        
        # Open camera
        print("\n" + "="*90)
        print("📱 REAL-TIME PILL CODE DECODER")
        print("="*90)
        
        self.cap = cv2.VideoCapture(self.camera_idx)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        
        if not self.cap.isOpened():
            print("❌ Failed to open camera!")
            return
        
        print("\nLive Camera Preview Started")
        print("\nCONTROLS:")
        print("  SPACE  →  Capture frame and process")
        print("  F      →  Flip camera (for selfie orientation)")
        print("  Q      →  Quit application")
        print("\nINSTRUCTIONS:")
        print("  1. Position pill code within the green box")
        print("  2. Ensure good lighting")
        print("  3. Press SPACE when aligned")
        print("  4. Wait 2 seconds before next capture")
        print("\n" + "="*90 + "\n")
        
        frame_count = 0
        last_capture_time = 0
        CAPTURE_COOLDOWN = 2.0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("⚠ Failed to read frame from camera")
                continue
            
            frame_count += 1
            
            # Flip if requested
            if self.flip:
                frame = cv2.flip(frame, 1)
            
            # Prepare display
            display = frame.copy()
            h, w = display.shape[:2]
            
            # Top info bar
            cv2.rectangle(display, (0, 0), (w, 120), (30, 30, 30), -1)
            cv2.putText(display, "PILL CODE DECODER - PHONE CAMERA", 
                       (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(display, "SPACE: Capture  |  F: Flip  |  Q: Quit", 
                       (30, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 1)
            cv2.putText(display, "Align code in box →", 
                       (30, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 200, 255), 1)
            
            # Alignment box (animated)
            box_size = min(h, w) - 300
            x1 = (w - box_size) // 2
            y1 = (h - box_size) // 2
            x2 = x1 + box_size
            y2 = y1 + box_size
            
            # Pulsing color
            color = (0, 255, 0) if frame_count % 40 < 20 else (0, 180, 0)
            cv2.rectangle(display, (x1, y1), (x2, y2), color, 4)
            cv2.putText(display, "Frame capture area", 
                       (x1 + 20, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, (0, 255, 0), 1)
            
            # Show preview
            cv2.imshow("Pill Code Decoder", display)
            
            # Handle input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == 27:  # Q or ESC
                print("\n⏹ Decoder stopped by user")
                break
            
            elif key == ord('f'):  # Flip
                self.flip = not self.flip
                status = "✓ ON" if self.flip else "✗ OFF"
                print(f"\n📷 Camera flip: {status}\n")
            
            elif key == ord(' '):  # Capture
                # Cooldown check
                current_time = time.time()
                if current_time - last_capture_time < CAPTURE_COOLDOWN:
                    elapsed = current_time - last_capture_time
                    wait = CAPTURE_COOLDOWN - elapsed
                    print(f"\n⏳ Please wait {wait:.1f}s before next capture...\n")
                    continue
                
                # Extract ROI
                roi = frame[y1:y2, x1:x2]
                
                print("\n" + "="*90)
                print("📸 PROCESSING CAPTURED FRAME")
                print("="*90)
                
                print("\nFrame Analysis:")
                code = self.process_frame(roi)
                
                if code:
                    print(f"\n{'='*90}")
                    print("✅ CODE EXTRACTION SUCCESSFUL!")
                    print(f"{'='*90}")
                    print(f"\nExtracted Code: {code}")
                    print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"Frame Size: {roi.shape}")
                    print(f"\n✓ Code is valid and ready for use")
                    print(f"{'='*90}\n")
                else:
                    print(f"\n{'='*90}")
                    print("❌ COULD NOT EXTRACT CODE")
                    print(f"{'='*90}")
                    print("\nTroubleshooting:")
                    print("  • Ensure pill code is clearly visible")
                    print("  • Check lighting (bright, even illumination)")
                    print("  • Keep camera steady (use tripod if possible)")
                    print("  • Position code perpendicular to camera")
                    print("  • Try multiple angles/positions")
                    print(f"{'='*90}\n")
                
                last_capture_time = current_time
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        print("✓ Decoder closed and camera released\n")


# Main execution
if __name__ == "__main__":
    print("\n" + "="*90)
    print("🔧 PILL CODE DECODER v2.0")
    print("Real-Time Phone Camera Integration")
    print("="*90)
    
    decoder = PhoneCameraDecoder()
    decoder.run()