"""슬라이드별 내레이션 MP3 생성 (ElevenLabs API).
키는 환경변수 ELEVEN_KEY 로만 받는다 (저장소에 저장하지 않음).
usage: ELEVEN_KEY=... python3 tools/tts.py 1 140   → build/audio/qNNN/i.mp3"""
import json, os, sys, time, urllib.request
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = "YqC99jwBYfaDjlBypyn8"   # Mia - Calm & Friendly (한국어)
MODEL = "eleven_multilingual_v2"
KEY = os.environ["ELEVEN_KEY"]
OUT = os.environ.get("AUDIO_DIR", "/tmp/sq-build/audio")
def tts(text, path):
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": MODEL,
                         "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode(),
        headers={"xi-api-key": KEY, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    for t in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            open(path, "wb").write(data); return len(data)
        except Exception as e:
            print("  retry", t, e, flush=True); time.sleep(3 * (t + 1))
    raise SystemExit("TTS failed: " + path)
a, b = int(sys.argv[1]), int(sys.argv[2])
for n in range(a, b + 1):
    f = os.path.join(R, "questions", "q%03d.json" % n)
    if not os.path.exists(f): print("skip", n); continue
    q = json.load(open(f, encoding="utf8"))
    d = os.path.join(OUT, "q%03d" % n); os.makedirs(d, exist_ok=True)
    for i, s in enumerate(q["slides"]):
        p = os.path.join(d, "%d.mp3" % i)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        tts(s["say"], p)
    print("ok", n, flush=True)
