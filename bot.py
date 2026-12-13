#!/usr/bin/env python3
"""KavachAI Telegram Bot — suspicious message bhejo, verdict pao.
Setup: Telegram me @BotFather se /newbot karke token lo, phir:
  TELEGRAM_BOT_TOKEN=<token> python3 telegram_bot.py
"""
import os, re, json, time, urllib.request

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"

RULES = [
    (r"block|freeze|suspend", "खाता बंद करने की धमकी / Account block threat", 22),
    (r"otp|pin|cvv|password", "OTP/PIN माँगा गया / OTP/PIN requested", 25),
    (r"kyc|verify immediately", "फ़र्ज़ी KYC का दबाव / Fake KYC pressure", 18),
    (r"digital arrest|cbi|police|arrest", "फ़र्ज़ी अधिकारी / डिजिटल अरेस्ट / Fake officer / digital arrest", 28),
    (r"upi|pay rs|transfer|fee", "पैसे माँगे गए / Money requested", 18),
    (r"https?://\S*\.(xyz|top|click|live|online)", "संदिग्ध लिंक / Suspicious link", 24),
    (r"urgent|immediately|turant|abhi", "जल्दी का दबाव / Urgency pressure", 14),
    (r"lottery|winner|prize|kbc|processing fee", "लॉटरी/इनाम का लालच / Lottery/prize temptation", 35),
    (r"registration fee|security deposit", "फ़र्ज़ी नौकरी की फीस / Fake job fee", 20),
    (r"parcel|delivery fee|courier", "पार्सल फीस घोटाला / Parcel fee scam", 18),
    (r"guaranteed return|double money", "गारंटीड रिटर्न का लालच / Guaranteed return temptation", 22),
    (r"do not disconnect|safe account", "कॉल नियंत्रण / सुरक्षित खाता / Call control / safe account", 24),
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
                    reply(chat, "🛡️ कवचAI में स्वागत है! Welcome to KavachAI!\n\n🇮🇳 संदिग्ध संदेश यहाँ पेस्ट/फॉरवर्ड करें, मैं बताऊँगा कि यह घोटाला है या सुरक्षित है।\n🇬🇧 Paste/forward any suspicious message here, I will tell you if it is a SCAM or SAFE.")
                    continue
                score, flags, verdict = analyze(text)
                reply(chat, f"{verdict} — Risk {score}%\n\n🚩 ख़तरे के निशान / Red flags:\n" +
                      ("\n".join("⚠️ " + f for f in flags) or "कोई बड़ा ख़तरा नहीं / No major red flag") +
                      "\n\n🇮🇳 लिंक पर क्लिक न करें, OTP किसी को न दें। घोटाला हो गया हो तो 1930 पर कॉल करें।\n🇬🇧 Do not click the link, never share your OTP. If scammed, call 1930.")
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
