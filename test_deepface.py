import cv2
from deepface import DeepFace

cap = cv2.VideoCapture(0)
print("Starting... Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    try:
        result = DeepFace.analyze(
            frame,
            actions=["emotion"],
            enforce_detection=False,
            silent=True
        )
        emotion = result[0]["dominant_emotion"]
        score = result[0]["emotion"]
        print(f"Emotion: {emotion}")
        print(f"All scores: {score}")
        print("---")

    except Exception as e:
        print(f"Error: {e}")

    cv2.imshow("Test", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
