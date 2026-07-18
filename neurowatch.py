import cv2
import mediapipe as mp
from twilio.rest import Client
from flask import Flask, render_template_string
from flask_socketio import SocketIO
import threading

# ── Flask Dashboard ───────────────────────────
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# ── Global variables ──────────────────────────
final_score  = 0
status_label = "analyzing..."

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>NEUROWATCH Dashboard</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: #0a0a1a;
            color: white;
            font-family: monospace;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 30px;
        }
        h1 {
            font-size: 36px;
            color: #00ffff;
            margin-bottom: 10px;
            letter-spacing: 4px;
        }
        .subtitle {
            color: #aaa;
            margin-bottom: 40px;
            font-size: 14px;
        }
        .score-box {
            width: 220px;
            height: 220px;
            border-radius: 50%;
            border: 6px solid #00ffff;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            margin-bottom: 30px;
            transition: border-color 0.5s;
        }
        .score-number {
            font-size: 72px;
            font-weight: bold;
            transition: color 0.5s;
        }
        .score-label {
            font-size: 14px;
            color: #aaa;
        }
        .status {
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 30px;
            letter-spacing: 2px;
            transition: color 0.5s;
        }
        .bar-container {
            width: 500px;
            background: #1a1a2e;
            border-radius: 10px;
            height: 30px;
            margin-bottom: 30px;
            overflow: hidden;
        }
        .bar-fill {
            height: 100%;
            border-radius: 10px;
            transition: width 0.5s, background 0.5s;
        }
        .metrics {
            display: flex;
            gap: 30px;
            margin-bottom: 30px;
        }
        .metric-box {
            background: #1a1a2e;
            border: 1px solid #333;
            border-radius: 10px;
            padding: 20px 30px;
            text-align: center;
        }
        .metric-value {
            font-size: 32px;
            color: #00ffff;
        }
        .metric-label {
            font-size: 12px;
            color: #aaa;
            margin-top: 5px;
        }
        .alert-banner {
            width: 500px;
            background: #cc0000;
            border-radius: 10px;
            padding: 15px;
            text-align: center;
            font-size: 18px;
            font-weight: bold;
            display: none;
            animation: pulse 1s infinite;
        }
        @keyframes pulse {
            0%   { opacity: 1;   }
            50%  { opacity: 0.6; }
            100% { opacity: 1;   }
        }
        .timestamp {
            color: #555;
            font-size: 12px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <h1>NEUROWATCH</h1>
    <p class="subtitle">AI-Powered Cognitive Stress & Emergency Detection</p>

    <div class="score-box" id="scoreBox">
        <div class="score-number" id="scoreNum">0</div>
        <div class="score-label">Stress Score</div>
    </div>

    <div class="status" id="statusLabel">ANALYZING...</div>

    <div class="bar-container">
        <div class="bar-fill" id="barFill" style="width:0%"></div>
    </div>

    <div class="metrics">
        <div class="metric-box">
            <div class="metric-value" id="blinkVal">0</div>
            <div class="metric-label">Total Blinks</div>
        </div>
        <div class="metric-box">
            <div class="metric-value" id="earVal">0.00</div>
            <div class="metric-label">Eye Openness</div>
        </div>
        <div class="metric-box">
            <div class="metric-value" id="alertVal">NO</div>
            <div class="metric-label">Alert Sent</div>
        </div>
    </div>

    <div class="alert-banner" id="alertBanner">
        EMERGENCY! SUPERVISOR ALERTED!
    </div>

    <div class="timestamp" id="timestamp">Waiting for data...</div>

    <script>
        const socket = io();
        socket.on('update', function(data) {
            const score   = data.score;
            const status  = data.status;
            const blinks  = data.blinks;
            const ear     = data.ear;
            const alerted = data.alerted;

            document.getElementById('scoreNum').innerText    = score;
            document.getElementById('blinkVal').innerText    = blinks;
            document.getElementById('earVal').innerText      = ear.toFixed(2);
            document.getElementById('statusLabel').innerText = status;
            document.getElementById('barFill').style.width   = score + '%';
            document.getElementById('alertVal').innerText    = alerted ? 'YES' : 'NO';
            document.getElementById('alertVal').style.color  = alerted ? '#ff0000' : '#00ffff';
            document.getElementById('timestamp').innerText   = 'Last updated: ' + new Date().toLocaleTimeString();

            let color = '#00ff00';
            if      (score >= 50) color = '#ff0000';
            else if (score >= 30) color = '#ffa500';

            document.getElementById('scoreNum').style.color       = color;
            document.getElementById('statusLabel').style.color    = color;
            document.getElementById('scoreBox').style.borderColor = color;
            document.getElementById('barFill').style.background   = color;

            document.getElementById('alertBanner').style.display =
                score >= 50 ? 'block' : 'none';
        });
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

# ── ESP32 status endpoint ─────────────────────
@app.route("/status")
def status():
    return f"score:{final_score},status:{status_label}"

def run_dashboard():
    socketio.run(app, port=5000, allow_unsafe_werkzeug=True)

# ── Twilio ────────────────────────────────────
ACCOUNT_SID = "AC71c1bae1944903f9c0d948a3ac474395"
AUTH_TOKEN  = "54db797088a47031f49288258c3597c1"
TWILIO_NUM  = "+12603772709"
YOUR_NUM    = "+91XXXXXXXXXX"  # replace with your number
alert_sent  = False

def send_alert(score):
    try:
        client = Client(ACCOUNT_SID, AUTH_TOKEN)
        client.messages.create(
            body=f"NEUROWATCH ALERT! Stress score: {score}/100. Immediate attention required!",
            from_=TWILIO_NUM,
            to=YOUR_NUM
        )
        print("SMS SENT to supervisor!")
    except Exception as e:
        print(f"SMS error: {e}")

# ── Mediapipe ─────────────────────────────────
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

LEFT_EYE   = [159, 145, 33, 133]
RIGHT_EYE  = [386, 374, 362, 263]
LEFT_BROW  = [70,  63,  105, 66 ]
RIGHT_BROW = [296, 334, 293, 300]

# ── Variables ─────────────────────────────────
blink_count    = 0
eye_closed     = False
frame_count    = 0
alert_sent     = False
color          = (100, 100, 100)
avg_ear        = 0.15

baseline_ears  = []
baseline_brows = []
baseline_ear   = 0.15
baseline_brow  = 0.0
warmup_done    = False
WARMUP_FRAMES  = 90

def get_ear(lm, pts, w, h):
    p  = [(int(lm[i].x * w), int(lm[i].y * h)) for i in pts]
    v  = abs(p[0][1] - p[1][1])
    hz = abs(p[2][0] - p[3][0])
    return v / (hz + 0.0001)

def get_avg_y(lm, pts, h):
    return sum(lm[i].y * h for i in pts) / len(pts)

# ── Start dashboard thread ────────────────────
t = threading.Thread(target=run_dashboard, daemon=True)
t.start()
print("Dashboard started!")
print("Open http://localhost:5000 in browser")
print("ESP32 should call http://YOUR_IP:5000/status")

# ── Camera ────────────────────────────────────
cap = cv2.VideoCapture(0)
print("NEUROWATCH started!")
print("Stay CALM for 3 seconds to calibrate...")
print("Press Q to quit")
print("━" * 40)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1
    h, w = frame.shape[:2]
    rgb  = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        lm = results.multi_face_landmarks[0].landmark

        # Signals
        left_ear  = get_ear(lm, LEFT_EYE,  w, h)
        right_ear = get_ear(lm, RIGHT_EYE, w, h)
        avg_ear   = (left_ear + right_ear) / 2

        left_brow_y  = get_avg_y(lm, LEFT_BROW,  h)
        right_brow_y = get_avg_y(lm, RIGHT_BROW, h)
        avg_brow_y   = (left_brow_y + right_brow_y) / 2

        # ── Warmup phase ──────────────────────
        if not warmup_done:
            baseline_ears.append(avg_ear)
            baseline_brows.append(avg_brow_y)

            remaining = WARMUP_FRAMES - frame_count
            cv2.rectangle(frame, (0, 0), (w, 65), (30, 30, 30), -1)
            cv2.putText(frame, "NEUROWATCH",
                        (10, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
            cv2.putText(frame, f"Calibrating... {max(0, remaining//30)+1}s",
                        (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.putText(frame, "Stay calm and look at camera!",
                        (20, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 1)

            prog = int((frame_count / WARMUP_FRAMES) * (w - 40))
            cv2.rectangle(frame, (20, 165), (w - 20, 185), (50, 50, 50), -1)
            cv2.rectangle(frame, (20, 165), (20 + prog, 185), (0, 255, 255), -1)

            if frame_count >= WARMUP_FRAMES:
                baseline_ear  = sum(baseline_ears)  / len(baseline_ears)
                baseline_brow = sum(baseline_brows) / len(baseline_brows)
                warmup_done   = True
                print(f"Calibration done! EAR: {baseline_ear:.3f}")

            cv2.imshow("NEUROWATCH - Cognitive Stress Monitor", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            continue

        # ── Blink detection ───────────────────
        if avg_ear < baseline_ear * 0.6:
            eye_closed = True
        elif eye_closed:
            blink_count += 1
            eye_closed = False

        # ── Scores ────────────────────────────
        ear_change  = baseline_ear - avg_ear
        ear_score   = max(0, min(100, int(ear_change * 600)))

        brow_change = abs(avg_brow_y - baseline_brow)
        brow_score  = max(0, min(100, int(brow_change * 3)))

        elapsed     = max(1, (frame_count - WARMUP_FRAMES) / 30)
        blink_rate  = (blink_count / elapsed) * 60
        blink_score = max(0, min(100, int((15 - blink_rate) * 4)))

        # Final score
        final_score = int(
            ear_score   * 0.45 +
            brow_score  * 0.35 +
            blink_score * 0.20
        )
        final_score = max(0, min(100, final_score))

        # ── Status ────────────────────────────
        if final_score < 30:
            color        = (0, 255, 0)
            status_label = "CALM"
        elif final_score < 50:
            color        = (0, 165, 255)
            status_label = "MODERATE"
        else:
            color        = (0, 0, 255)
            status_label = "STRESSED!"

        # ── SMS alert ─────────────────────────
        if final_score > 50 and not alert_sent:
            send_alert(final_score)
            alert_sent = True
        if final_score < 30:
            alert_sent = False

        # ── Send to dashboard ─────────────────
        socketio.emit("update", {
            "score":   final_score,
            "status":  status_label,
            "blinks":  blink_count,
            "ear":     round(avg_ear, 3),
            "alerted": alert_sent
        })

        # Terminal print
        if frame_count % 30 == 0:
            print(f"Score: {final_score} | Blinks: {blink_count} | Status: {status_label}")

    else:
        color        = (100, 100, 100)
        status_label = "No face detected"
        final_score  = 0
        avg_ear      = 0.0

    # ── Draw camera UI ────────────────────────
    cv2.rectangle(frame, (0, 0), (w, 65), (30, 30, 30), -1)
    cv2.putText(frame, "NEUROWATCH",
                (10, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
    cv2.putText(frame, f"Score: {final_score}/100",
                (w - 230, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)

    cv2.putText(frame, f"Status : {status_label}",
                (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    cv2.putText(frame, f"Blinks : {blink_count}",
                (20, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.rectangle(frame, (20, 165), (w - 20, 190), (50, 50, 50), -1)
    bar_w = int((final_score / 100) * (w - 40))
    cv2.rectangle(frame, (20, 165), (20 + bar_w, 190), color, -1)
    cv2.putText(frame, "Cognitive stress level",
                (20, 212), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1)

    if final_score > 50:
        cv2.rectangle(frame, (0, h - 60), (w, h), (0, 0, 180), -1)
        cv2.putText(frame, "EMERGENCY! SUPERVISOR ALERTED!",
                    (20, h - 22), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    cv2.imshow("NEUROWATCH - Cognitive Stress Monitor", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("NEUROWATCH stopped!")
