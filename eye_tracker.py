import cv2
import mediapipe as mp

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

LEFT_EYE = [159, 145, 33, 133]
RIGHT_EYE = [386, 374, 362, 263]

blink_count = 0
eye_closed = False

def get_ear(landmarks, eye_points, w, h):
    pts = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in eye_points]
    vertical = abs(pts[0][1] - pts[1][1])
    horizontal = abs(pts[2][0] - pts[3][0])
    ear = vertical / (horizontal + 0.0001)
    return ear

cap = cv2.VideoCapture(0)
print("Eye tracker started! Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark

        left_ear  = get_ear(landmarks, LEFT_EYE, w, h)
        right_ear = get_ear(landmarks, RIGHT_EYE, w, h)
        avg_ear = (left_ear + right_ear) / 2

        if avg_ear < 0.04:
            eye_closed = True
        elif eye_closed:
            blink_count += 1
            eye_closed = False

        color = (0, 255, 0) if avg_ear > 0.04 else (0, 0, 255)
        cv2.putText(frame, f"Eye openness: {avg_ear:.3f}",
                    (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        cv2.putText(frame, f"Blinks: {blink_count}",
                    (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        if avg_ear < 0.04:
            cv2.putText(frame, "EYES CLOSED!",
                        (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
    else:
        cv2.putText(frame, "No face detected",
                    (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    cv2.imshow("NEUROWATCH - Eye Tracker", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"Total blinks detected: {blink_count}")