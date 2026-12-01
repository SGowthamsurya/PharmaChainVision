import cv2
import sys

print("="*60)
print("SIMPLE CAMERA TEST")
print("="*60)

# Try all camera indices
for i in range(5):
    print(f"\nTrying camera {i}...")
    
    cap = cv2.VideoCapture(i)
    
    if cap.isOpened():
        ret, frame = cap.read()
        
        if ret and frame is not None:
            h, w = frame.shape[:2]
            print(f"✓ Camera {i} WORKS! Resolution: {w}x{h}")
            
            # Show the camera
            print(f"  Opening camera {i} window...")
            print(f"  Press 'q' to close and try next camera")
            
            cv2.namedWindow(f'Camera {i}', cv2.WINDOW_NORMAL)
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Add text
                cv2.putText(frame, f"Camera {i} - Press Q to exit", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                           1, (0, 255, 0), 2)
                
                cv2.imshow(f'Camera {i}', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
            # Ask if this is the phone camera
            answer = input(f"\nIs Camera {i} your PHONE camera? (y/n): ").lower()
            if answer == 'y':
                print(f"\n✓ Your phone camera is Camera {i}")
                print(f"\nUse this in your code:")
                print(f"  cap = cv2.VideoCapture({i})")
                sys.exit(0)
        else:
            print(f"✗ Camera {i} opened but couldn't read frame")
            cap.release()
    else:
        print(f"✗ Camera {i} not available")
        cap.release()

print("\n" + "="*60)
print("No more cameras found")
print("="*60)
print("\nIf you didn't see your phone camera:")
print("1. Make sure DroidCam is running on both phone and PC")
print("2. Click 'Start' in DroidCam PC client")
print("3. Run this script again")