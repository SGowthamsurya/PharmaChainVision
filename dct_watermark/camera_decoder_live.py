import cv2
import numpy as np
from scipy.fftpack import dct
import time

def apply_dct(block):
    """2D DCT"""
    return dct(dct(block.T, norm='ortho').T, norm='ortho')

def extract_from_block(block):
    """Extract one bit from a DCT block"""
    dct_block = apply_dct(block)
    positions = [(3, 4), (4, 3), (3, 5), (5, 3), (4, 4)]
    votes = [1 if dct_block[pos] > 0 else 0 for pos in positions]
    return 1 if sum(votes) > len(votes) // 2 else 0

def extract_watermark(image, bit_count=81):
    """Extract watermark from image"""
    if len(image.shape) == 3:
        img_yuv = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)
        y_channel = img_yuv[:, :, 0].astype(np.float64)
    else:
        y_channel = image.astype(np.float64)
    
    h, w = y_channel.shape
    h = (h // 8) * 8
    w = (w // 8) * 8
    y_channel = y_channel[:h, :w]
    
    bits = []
    for i in range(0, h - 8, 8):
        for j in range(0, w - 8, 8):
            if len(bits) >= bit_count:
                break
            block = y_channel[i:i+8, j:j+8]
            bit = extract_from_block(block)
            bits.append(bit)
        if len(bits) >= bit_count:
            break
    
    return bits[:bit_count]

def binary_to_text(bits):
    """Convert bit list to text"""
    bits = bits[:-1]  # Remove checksum
    text = ""
    for i in range(0, len(bits), 8):
        if i + 8 <= len(bits):
            byte = bits[i:i+8]
            char_code = int(''.join(str(b) for b in byte), 2)
            if 32 <= char_code <= 126:
                text += chr(char_code)
            else:
                text += '?'
    return text

def validate_code(code):
    """Validate extracted code"""
    if len(code) != 10:
        return False
    try:
        return code[:4].isalpha() and code[4:9].isdigit() and code[9].isalpha()
    except:
        return False

def main():
    """Main decoder using Camera 1 (your phone camera)"""
    
    print("="*70)
    print("📱 PHONE CAMERA WATERMARK DECODER")
    print("="*70)
    print("\nUsing Camera 1 (your phone camera)")
    print()
    
    # Open Camera 1
    cap = cv2.VideoCapture(1)
    
    if not cap.isOpened():
        print("❌ ERROR: Could not open Camera 1")
        print("\nMake sure:")
        print("  1. DroidCam is running on phone")
        print("  2. DroidCam Client is started on PC")
        return
    
    # Set high resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
    
    print("✓ Camera opened successfully!")
    print("\n" + "="*70)
    print("INSTRUCTIONS:")
    print("  1. Display 'dct_watermarked.png' on a screen")
    print("  2. Point phone camera at the image")
    print("  3. Align image inside the GREEN box")
    print("  4. Press SPACE to capture and decode")
    print("\nCONTROLS:")
    print("  SPACE - Capture and extract code")
    print("  Q/ESC - Quit")
    print("="*70)
    print()
    
    window_name = 'Phone Camera Decoder'
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 1280, 720)
    
    last_extraction = 0
    cooldown = 2.0
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("⚠ Lost camera connection")
                time.sleep(0.1)
                continue
            
            frame_count += 1
            display = frame.copy()
            h, w = display.shape[:2]
            
            # Draw UI overlay
            overlay = display.copy()
            cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, display, 0.4, 0, display)
            
            # Instructions
            cv2.putText(display, "SPACE: Capture & Extract | Q: Quit", 
                       (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.putText(display, "Align watermarked image in GREEN box", 
                       (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            # Target box
            box_size = min(h, w) - 200
            x1 = (w - box_size) // 2
            y1 = (h - box_size) // 2
            x2 = x1 + box_size
            y2 = y1 + box_size
            
            # Animated border
            color = (0, 255, 0) if frame_count % 40 < 20 else (0, 200, 0)
            cv2.rectangle(display, (x1, y1), (x2, y2), color, 5)
            
            # Corner markers
            marker = 50
            thickness = 6
            # Top-left
            cv2.line(display, (x1, y1), (x1+marker, y1), (0, 255, 255), thickness)
            cv2.line(display, (x1, y1), (x1, y1+marker), (0, 255, 255), thickness)
            # Top-right
            cv2.line(display, (x2, y1), (x2-marker, y1), (0, 255, 255), thickness)
            cv2.line(display, (x2, y1), (x2, y1+marker), (0, 255, 255), thickness)
            # Bottom-left
            cv2.line(display, (x1, y2), (x1+marker, y2), (0, 255, 255), thickness)
            cv2.line(display, (x1, y2), (x1, y2-marker), (0, 255, 255), thickness)
            # Bottom-right
            cv2.line(display, (x2, y2), (x2-marker, y2), (0, 255, 255), thickness)
            cv2.line(display, (x2, y2), (x2, y2-marker), (0, 255, 255), thickness)
            
            # Show frame
            cv2.imshow(window_name, display)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q') or key == 27:
                print("\n👋 Exiting...")
                break
            
            elif key == ord(' '):
                current_time = time.time()
                
                if current_time - last_extraction < cooldown:
                    print(f"⏳ Please wait {cooldown:.0f} seconds between captures...")
                    continue
                
                print("\n" + "="*70)
                print("📸 CAPTURING AND EXTRACTING...")
                print("="*70)
                
                # Extract ROI
                roi = frame[y1:y2, x1:x2]
                
                # Show processing
                proc = display.copy()
                cv2.rectangle(proc, (0, 0), (w, h), (0, 255, 255), 25)
                cv2.putText(proc, "EXTRACTING...", (w//2-200, h//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 255, 255), 5)
                cv2.imshow(window_name, proc)
                cv2.waitKey(100)
                
                try:
                    # Denoise
                    print("  → Denoising image...")
                    roi_clean = cv2.fastNlMeansDenoisingColored(roi, None, 10, 10, 7, 21)
                    
                    # Extract watermark
                    print("  → Extracting DCT watermark...")
                    bits = extract_watermark(roi_clean, bit_count=81)
                    print(f"  → Got {len(bits)} bits")
                    
                    # Decode
                    print("  → Decoding to text...")
                    code = binary_to_text(bits)
                    
                    print(f"\n{'='*70}")
                    print(f"✅ EXTRACTED CODE: {code}")
                    print(f"{'='*70}")
                    
                    # Validate
                    if validate_code(code):
                        print("\n✓ VALID FORMAT!")
                        print(f"  • Letters: {code[:4]}")
                        print(f"  • Digits:  {code[4:9]}")
                        print(f"  • Letter:  {code[9]}")
                        
                        # Success animation
                        success = display.copy()
                        cv2.rectangle(success, (0, 0), (w, h), (0, 255, 0), 35)
                        cv2.putText(success, "SUCCESS!", (w//2-200, h//2-80),
                                   cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 255, 0), 6)
                        cv2.putText(success, f"CODE: {code}", (w//2-250, h//2+80),
                                   cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4)
                        cv2.imshow(window_name, success)
                        cv2.waitKey(3000)
                    else:
                        print("\n⚠ WARNING: Format validation failed")
                        print(f"  Expected: 4 letters + 5 digits + 1 letter")
                        print(f"  Got: {repr(code)}")
                        
                        # Warning
                        warn = display.copy()
                        cv2.rectangle(warn, (0, 0), (w, h), (0, 165, 255), 25)
                        cv2.putText(warn, "INVALID FORMAT", (w//2-250, h//2),
                                   cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 165, 255), 4)
                        cv2.imshow(window_name, warn)
                        cv2.waitKey(2000)
                    
                    # Save
                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    filename = f"decoded_{code}_{timestamp}.png"
                    cv2.imwrite(filename, roi)
                    print(f"\n💾 Saved capture: {filename}")
                    
                except Exception as e:
                    print(f"\n❌ EXTRACTION FAILED!")
                    print(f"Error: {e}")
                    import traceback
                    traceback.print_exc()
                
                print("="*70 + "\n")
                last_extraction = current_time
    
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("\n✓ Camera closed")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cv2.destroyAllWindows()