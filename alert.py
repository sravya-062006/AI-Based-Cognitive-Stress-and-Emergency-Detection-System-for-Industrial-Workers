from twilio.rest import Client

ACCOUNT_SID = "AC71c1bae1944903f9c0d948a3ac474395"
AUTH_TOKEN  = "54db797088a47031f49288258c3597c1"
TWILIO_NUM  = "+12603772709"
YOUR_NUM    = "+917780384475"  # replace with YOUR mobile number

def send_alert(score, status):
    client = Client(ACCOUNT_SID, AUTH_TOKEN)
    message = client.messages.create(
        body=f"NEUROWATCH ALERT! Stress score: {score}/100 | Status: {status} | Immediate attention required!",
        from_=TWILIO_NUM,
        to=YOUR_NUM
    )
    print(f"SMS sent! ID: {message.sid}")

if __name__ == "__main__":
    send_alert(60, "STRESSED!")