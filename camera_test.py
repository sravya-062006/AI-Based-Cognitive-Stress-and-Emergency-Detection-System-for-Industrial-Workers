import cv2

# Open camera
cap = cv2.VideoCapture(0)

print("Camera opened! Press Q to quit")

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Camera not working!")
        break
    
    # Show the video
    cv2.imshow("NEUROWATCH - Camera Test", frame)
    
    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Camera closed!")