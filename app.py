import os
from flask import Flask, request, Response
import requests

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SECRET_KEY = os.environ.get("SECRET_KEY", "changeme")

STATUS = {"text": "available hai"}

GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={GEMINI_API_KEY}"

def ask_gemini(prompt):
    try:
        resp = requests.post(GEMINI_URL, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=15)
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return "Maaf kijiye, abhi jawab nahi de pa raha."

@app.route("/voice", methods=["GET", "POST"])
def voice():
    twiml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
<Gather input="speech" action="/handle-speech" method="POST" language="hi-IN" speechTimeout="auto">
<Say language="hi-IN">Namaste, main Sumit ka A I agent bol raha hoon. Boliye, kya kehna chahte hain?</Say>
</Gather>
<Say language="hi-IN">Kuch sunai nahi diya. Dhanyawad.</Say>
</Response>"""
    return Response(twiml, mimetype="text/xml")

@app.route("/handle-speech", methods=["POST"])
def handle_speech():
    speech_result = request.form.get("SpeechResult", "")
    prompt = (
        f"Tum Sumit ke personal AI call assistant ho, jab Sumit call nahi utha pate. "
        f"Sumit ka abhi status: {STATUS['text']}. "
        f"Caller ne bola: {speech_result}. "
        f"Ek chhota, natural Hindi jawab do jaise koi assistant caller ko phone pe bata raha ho, 2 sentence se zyada mat likho."
    )
    reply = ask_gemini(prompt)
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
<Say language="hi-IN">{reply}</Say>
<Gather input="speech" action="/handle-speech" method="POST" language="hi-IN" speechTimeout="auto">
<Say language="hi-IN">Aur kuch poochna hai?</Say>
</Gather>
<Say language="hi-IN">Dhanyawad, alvida.</Say>
</Response>"""
    return Response(twiml, mimetype="text/xml")

@app.route("/set-status")
def set_status():
    key = request.args.get("key")
    if key != SECRET_KEY:
        return "Unauthorized", 401
    msg = request.args.get("msg")
    if msg:
        STATUS["text"] = msg
    return f"Status ab: {STATUS['text']}"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
