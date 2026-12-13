#!/usr/bin/env python3
"""KavachAI Telegram Bot — suspicious message bhejo, verdict pao.
Setup: Telegram me @BotFather se /newbot karke token lo, phir:
  TELEGRAM_BOT_TOKEN=<token> python3 telegram_bot.py
"""
import os, re, json, time, urllib.request

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"

RULES = [
    (r"block|freeze|suspend", "Account block ki dhamki", 22),
    (r"otp|pin|cvv|password", "OTP/PIN maanga gaya", 25),
    (r"kyc|verify immediately", "Fake KYC pressure", 18),
    (r"digital arrest|cbi|police|arrest", "Fake officer / digital arrest", 28),
    (r"upi|pay rs|transfer|fee", "Paise maange gaye", 18),
    (r"https?://\S*\.(xyz|top|click|live|online)", "Suspicious link", 24),
    (r"urgent|immediately|turant|abhi", "Urgency pressure", 14),
    (r"lottery|winner|prize|kbc|processing fee", "Lottery/prize lalach", 35),
    (r"registration fee|security deposit", "Fake job fee", 20),
    (r"parcel|delivery fee|courier", "Parcel fee scam", 18),
    (r"guaranteed return|double money", "Guaranteed return lalach", 22),
    (r"do not disconnect|safe account", "Call control / safe account", 24),
]

def analyze(text):
    score, flags = 0, []
    for pat, label, pts in RULES:
        if re.search(pat, text, re.I):
            score += pts; flags.append(label)
    if re.search(r"debited|credited|available balance", text, re.I) and score < 25:
        score = max(5, score - 10)
    score = min(98, score)
    verdict = "🔴 SCAM" if score >= 60 else "🟠 SUSPICIOUS" if score >= 35 else "🟢 LOOKS SAFE"
    return score, flags, verdict

def reply(chat_id, text):
    data = json.dumps({"chat_id": chat_id, "text": text}).encode()
    req = urllib.request.Request(API + "/sendMessage", data=data,
                                 headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=20)

def main():
    if not TOKEN:
        print("TELEGRAM_BOT_TOKEN set karo pehle"); return
    offset = 0
    print("KavachAI bot chal raha hai...")
    while True:
        try:
            with urllib.request.urlopen(f"{API}/getUpdates?offset={offset}&timeout=30", timeout=40) as r:
                updates = json.load(r).get("result", [])
            for u in updates:
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                text, chat = msg.get("text", ""), msg.get("chat", {}).get("id")
                if not chat or not text:
                    continue
                if text.startswith("/start"):
                    reply(chat, "🛡️ KavachAI me swagat hai! Welcome to KavachAI!\n\n🇮🇳 Suspicious message yahan paste/forward karo, main bataunga SCAM hai ya SAFE.\n🇬🇧 Paste/forward any suspicious message here, I will tell you if it is a SCAM or SAFE.")
                    continue
                score, flags, verdict = analyze(text)
                reply(chat, f"{verdict} — Risk {score}%\n\n🚩 Red flags / Khatre ke nishan:\n" +
                      ("\n".join("⚠️ " + f for f in flags) or "Koi bada red flag nahi / No major red flag") +
                      "\n\n🇮🇳 Link pe click mat karo, OTP kisi ko mat do. Scam ho gaya ho to 1930 call karo.\n🇬🇧 Do not click the link, never share your OTP. If scammed, call 1930.")
        except Exception as e:
            print("error", e); time.sleep(5)

if __name__ == "__main__":
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"KavachAI bot running")
        def log_message(self, *a): pass
    threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), H).serve_forever(), daemon=True).start()
    main()
