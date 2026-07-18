import cv2
from deepface import DeepFace

# Global variables
stress_score = 0
emotion_result = "analyzing..."
frame_count = 0

# Open camera
cap = cv2.VideoCapture(0)
print("Stress detector started! Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # Analyze every 20 frames
    if frame_count % 20 == 0:
        try:
            result = DeepFace.analyze(
                frame,
                actions=["emotion"],
                enforce_detection=False,
                silent=True
            )
            emotions = result[0]["emotion"]
            emotion_result = result[0]["dominant_emotion"]

            # Calculate stress score
            stress_score = round(
                emotions.get("angry", 0)   * 1.0 +
                emotions.get("fear", 0)    * 1.0 +
                emotions.get("disgust", 0) * 0.8 +
                emotions.get("sad", 0)     * 0.6
            )
            # Cap at 100
            stress_score = min(stress_score, 100)

            # Print in terminal so you can see it working
            print(f"Emotion: {emotion_result} | Stress: {stress_score}")

        except Exception as e:
            print(f"Error: {e}")
            emotion_result = "no face"
            stress_score = 0

    # Pick color based on stress score
    if stress_score < 30:
        color = (0, 255, 0)
        status = "CALM"
    elif stress_score < 60:
        color = (0, 165, 255)
        status = "MODERATE"
    else:
        color = (0, 0, 255)
        status = "STRESSED!"

    # Show on screen
    cv2.putText(frame, f"Emotion: {emotion_result}",
                (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(frame, f"Stress Score: {stress_score}/100",
                (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    cv2.putText(frame, f"Status: {status}",
                (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

    # Warning if very stressed
    if stress_score > 60:
        cv2.putText(frame, "HIGH STRESS DETECTED!",
                    (20, 175), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    # Stress bar
    bar_width = int((stress_score / 100) * 380)
    cv2.rectangle(frame, (20, 210), (400, 235), (50, 50, 50), -1)
    cv2.rectangle(frame, (20, 210), (20 + bar_width, 235), color, -1)
    cv2.putText(frame, "Stress level",
                (20, 258), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

    cv2.imshow("NEUROWATCH - Stress Detector", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"Final stress score: {stress_score}")
