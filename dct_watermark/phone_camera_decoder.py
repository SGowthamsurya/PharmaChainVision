import cv2
import numpy as np
from scipy.fftpack import dct
import time
import platform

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

def find_phone_camera():
    """
    Detect phone camera connected via USB
    Tests multiple camera indices and backend APIs
    """
    print("="*70)
    print("🔍 SEARCHING FOR PHONE CAMERA...")
    print("="*70)
    
    # Try different backends
    backends = [
        (cv2.CAP_DSHOW, "DirectShow (Windows)"),
        (cv2.CAP_MSMF, "Media Foundation (Windows)"),
        (cv2.CAP_V4L2, "V4L2 (Linux)"),
        (cv2.CAP_ANY, "Auto-detect"),
    ]
    
    available_cameras = []
    
    # Test camera indices 0-10
    print("\nTesting camera indices 0-10...")
    for idx in range(11):
        for backend, backend_name in backends:
            try:
                cap = cv2.VideoCapture(idx, backend)
                if cap.isOpened():
                    # Try to read a frame to verify it works
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        # Get camera info
                        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                        fps = int(cap.get(cv2.CAP_PROP_FPS))
                        
                        camera_info = {
                            'index': idx,
                            'backend': backend,
                            'backend_name': backend_name,
                            'resolution': f"{width}x{height}",
                            'fps': fps,
                            'capture': cap
                        }
                        
                        available_cameras.append(camera_info)
                        print(f"  ✓ Camera {idx} ({backend_name}): {width}x{height} @ {fps}fps")
                        
                        # Don't release yet, we might use it
                        break  # Found working backend for this index
                    else:
                        cap.release()
                else:
                    cap.release()
            except Exception as e:
                pass
    
    if not available_cameras:
        print("\n❌ NO CAMERAS FOUND!")
        print("\nTroubleshooting:")
        print("  1. Check USB connection")
        print("  2. Enable USB debugging on phone (Android)")
        print("  3. Install phone drivers")
        print("  4. Try DroidCam or IP Webcam app")
        return None
    
    print(f"\n✓ Found {len(available_cameras)} camera(s)")
    
    # If multiple cameras, let user choose
    if len(available_cameras) > 1:
        print("\nAvailable cameras:")
        for i, cam in enumerate(available_cameras):
            print(f"  [{i}] Camera {cam['index']} - {cam['resolution']} @ {cam['fps']}fps ({cam['backend_name']})")
        
        while True:
            try:
                choice = input(f"\nSelect camera [0-{len(available_cameras)-1}] or press Enter for 0: ").strip()
                if choice == "":
                    choice = 0
                else:
                    choice = int(choice)
                
                if 0 <= choice < len(available_cameras):
                    selected = available_cameras[choice]
                    # Close others
                    for i, cam in enumerate(available_cameras):
                        if i != choice:
                            cam['capture'].release()
                    return selected
                else:
                    print("Invalid choice!")
            except ValueError:
                print("Please enter a number!")
            except KeyboardInterrupt:
                # Cleanup all
                for cam in available_cameras:
                    cam['capture'].release()
                return None
    else:
        return available_cameras[0]

def phone_camera_decoder():
    """Camera decoder optimized for phone cameras"""
    
    # Find phone camera
    camera_info = find_phone_camera()
    
    if camera_info is None:
        return
    
    cap = camera_info['capture']
    
    print("\n" + "="*70)
    print(f"📱 USING: Camera {camera_info['index']} - {camera_info['resolution']}")
    print("="*70)
    print("\nCONTROLS:")
    print("  SPACE - Capture and extract code")
    print("  Q     - Quit")
    print("  ESC   - Quit")
    print("  F     - Flip camera (front/back)")
    print("\n" + "="*70)
    
    # Set higher resolution for phone cameras
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    
    # Enable autofocus if available
    cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
    
    print("\n📱 Camera ready! Point at watermarked image...")
    
    last_extraction_time = 0
    extraction_cooldown = 2.0
    flip_camera = False
    
    window_name = 'Phone Camera Decoder'
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 1280, 720)
    
    try:
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret or frame is None:
                print("⚠ Failed to read frame")
                time.sleep(0.1)
                continue
            
            frame_count += 1
            
            # Flip if requested
            if flip_camera:
                frame = cv2.flip(frame, 1)
            
            # Create display
            display = frame.copy()
            h, w = display.shape[:2]
            
            # Draw UI overlay
            overlay = display.copy()
            cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.5, display, 0.5, 0, display)
            
            cv2.putText(display, "SPACE: Extract | Q/ESC: Quit | F: Flip", (20, 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display, f"Camera {camera_info['index']} - {camera_info['resolution']}", (20, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 255, 100), 1)
            cv2.putText(display, "Align watermarked image in GREEN box", (20, 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Draw target box (larger for phone cameras)
            box_size = min(h, w) - 150
            x1 = (w - box_size) // 2
            y1 = (h - box_size) // 2
            x2 = x1 + box_size
            y2 = y1 + box_size
            
            # Animated border
            color = (0, 255, 0) if frame_count % 60 < 30 else (0, 200, 0)
            cv2.rectangle(display, (x1, y1), (x2, y2), color, 4)
            
            # Corner markers
            marker_len = 40
            cv2.line(display, (x1, y1), (x1 + marker_len, y1), (0, 255, 255), 4)
            cv2.line(display, (x1, y1), (x1, y1 + marker_len), (0, 255, 255), 4)
            cv2.line(display, (x2, y1), (x2 - marker_len, y1), (0, 255, 255), 4)
            cv2.line(display, (x2, y1), (x2, y1 + marker_len), (0, 255, 255), 4)
            cv2.line(display, (x1, y2), (x1 + marker_len, y2), (0, 255, 255), 4)
            cv2.line(display, (x1, y2), (x1, y2 - marker_len), (0, 255, 255), 4)
            cv2.line(display, (x2, y2), (x2 - marker_len, y2), (0, 255, 255), 4)
            cv2.line(display, (x2, y2), (x2, y2 - marker_len), (0, 255, 255), 4)
            
            # Show frame
            cv2.imshow(window_name, display)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q') or key == 27:  # Q or ESC
                print("\n👋 Quitting...")
                break
            
            elif key == ord('f') or key == ord('F'):
                flip_camera = not flip_camera
                print(f"📷 Camera flip: {'ON' if flip_camera else 'OFF'}")
            
            elif key == ord(' '):
                current_time = time.time()
                
                if current_time - last_extraction_time < extraction_cooldown:
                    print(f"⏳ Wait {extraction_cooldown:.0f}s between captures...")
                    continue
                
                print("\n" + "="*70)
                print("📸 CAPTURING FROM PHONE CAMERA...")
                print("="*70)
                
                # Extract ROI
                roi = frame[y1:y2, x1:x2]
                
                # Show processing
                processing = display.copy()
                cv2.rectangle(processing, (0, 0), (w, h), (0, 255, 255), 20)
                cv2.putText(processing, "PROCESSING...", (w//2 - 200, h//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)
                cv2.imshow(window_name, processing)
                cv2.waitKey(1)
                
                try:
                    # Denoise phone camera image
                    roi_denoised = cv2.fastNlMeansDenoisingColored(roi, None, 10, 10, 7, 21)
                    
                    print("🔍 Extracting watermark...")
                    bits = extract_watermark(roi_denoised, bit_count=81)
                    print(f"   Extracted {len(bits)} bits")
                    
                    code = binary_to_text(bits)
                    print(f"\n✅ EXTRACTED CODE: {code}")
                    
                    if validate_code(code):
                        print("✓ VALID FORMAT!")
                        print(f"   Letters: {code[:4]}")
                        print(f"   Digits:  {code[4:9]}")
                        print(f"   Letter:  {code[9]}")
                        
                        # Show success
                        success = display.copy()
                        cv2.rectangle(success, (0, 0), (w, h), (0, 255, 0), 30)
                        cv2.putText(success, f"SUCCESS!", (w//2 - 150, h//2 - 50),
                                   cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4)
                        cv2.putText(success, f"CODE: {code}", (w//2 - 200, h//2 + 50),
                                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                        cv2.imshow(window_name, success)
                        cv2.waitKey(3000)
                    else:
                        print("⚠ Warning: Invalid format")
                        print(f"   Got: {repr(code)}")
                        
                        # Show warning
                        warning = display.copy()
                        cv2.rectangle(warning, (0, 0), (w, h), (0, 165, 255), 20)
                        cv2.putText(warning, "INVALID FORMAT", (w//2 - 200, h//2),
                                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 165, 255), 3)
                        cv2.imshow(window_name, warning)
                        cv2.waitKey(2000)
                    
                    # Save capture
                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    filename = f"phone_capture_{code}_{timestamp}.png"
                    cv2.imwrite(filename, roi)
                    print(f"\n💾 Saved: {filename}")
                    
                except Exception as e:
                    print(f"❌ Extraction failed: {e}")
                    import traceback
                    traceback.print_exc()
                
                print("="*70 + "\n")
                last_extraction_time = current_time
    
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("\n✓ Camera released")
        print("✓ Windows closed")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("📱 PHONE CAMERA WATERMARK DECODER")
    print("="*70)
    print("\nThis program will find your USB-connected phone camera")
    print()
    
    try:
        phone_camera_decoder()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cv2.destroyAllWindows()