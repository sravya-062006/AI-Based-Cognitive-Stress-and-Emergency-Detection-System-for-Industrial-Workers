from flask import Flask, render_template_string
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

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
            0%   { opacity: 1; }
            50%  { opacity: 0.6; }
            100% { opacity: 1; }
        }
    </style>
</head>
<body>
    <h1>NEUROWATCH</h1>
    <p class="subtitle">AI-Powered Cognitive Stress Monitor</p>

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
            <div class="metric-label">Blinks</div>
        </div>
        <div class="metric-box">
            <div class="metric-value" id="earVal">0.00</div>
            <div class="metric-label">Eye Openness</div>
        </div>
    </div>

    <div class="alert-banner" id="alertBanner">
        EMERGENCY! SUPERVISOR ALERTED!
    </div>

    <script>
        const socket = io();

        socket.on('update', function(data) {
            const score  = data.score;
            const status = data.status;
            const blinks = data.blinks;
            const ear    = data.ear;

            // Update score
            document.getElementById('scoreNum').innerText  = score;
            document.getElementById('blinkVal').innerText  = blinks;
            document.getElementById('earVal').innerText    = ear.toFixed(2);
            document.getElementById('statusLabel').innerText = status;
            document.getElementById('barFill').style.width = score + '%';

            // Color based on score
            let color = '#00ff00';
            if (score >= 50) color = '#ff0000';
            else if (score >= 30) color = '#ffa500';

            document.getElementById('scoreNum').style.color       = color;
            document.getElementById('statusLabel').style.color    = color;
            document.getElementById('scoreBox').style.borderColor = color;
            document.getElementById('barFill').style.background   = color;

            // Alert banner
            const banner = document.getElementById('alertBanner');
            banner.style.display = score >= 50 ? 'block' : 'none';
        });
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

def send_update(score, status, blinks, ear):
    socketio.emit("update", {
        "score":  score,
        "status": status,
        "blinks": blinks,
        "ear":    ear
    })

if __name__ == "__main__":
    socketio.run(app, port=5000)