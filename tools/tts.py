"""슬라이드별 설명 MP3 생성 (ElevenLabs, 2026-12-19 지나티처 규칙).
- 모델: eleven_v4 만 · 안정성 0.5 · 유사성 0.75 · 스타일 0
- 한국어 설명 구간            → 지나티처 (agb9i5ILZ8cRJ2wDSstF) 속도 1.0
- <<English sentence>> 구간 → 원어민 8명 중 md5(문장) % 8 로 고정 (같은 문장은 늘 같은 목소리) 속도 0.9
- 한 줄을 구간으로 나눠 만들고 0.3초 쉼을 두고 이어 붙임
키는 환경변수 ELEVEN_KEY 또는 ELEVEN_KEY_FILE(키가 든 파일 경로)로만 받는다. 저장소에 저장하지 않음.
usage: ELEVEN_KEY=... python3 tools/tts.py 1 140   → $AUDIO_DIR/qNNN/i.mp3"""
import hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "eleven_v4"
SET = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0}
KO = ("agb9i5ILZ8cRJ2wDSstF", 1.0)          # 지나티처
EN_POOL = ["XrExE9yKIg1WjnnlVkGX", "bIHbv24MWmeRgasZH58o", "cgSgspJ2msm6clMCkdW9", "cjVigY5qzO86Huf0OWal",
           "oClOrzqamOXmtcB8iqTj", "iP95p4xoKVk53GoZ742B", "oQLHEm9vpoAmo5ogYfr6", "TX3LPaxmHKxFdv7VOQHJ"]
QUIET = {"oQLHEm9vpoAmo5ogYfr6"}            # 다른 목소리보다 작게 나와서 크기 맞춤
EN_SPEED = 0.9
GAP = 0.30
OUT = os.environ.get("AUDIO_DIR", "/tmp/sq-build/audio")


def key():
    k = os.environ.get("ELEVEN_KEY")
    if not k and os.environ.get("ELEVEN_KEY_FILE"):
        k = open(os.environ["ELEVEN_KEY_FILE"]).read()
    if not k:
        raise SystemExit("ELEVEN_KEY 또는 ELEVEN_KEY_FILE 이 필요해요")
    return k.strip()


def segs(t):
    out, last = [], 0
    for m in re.finditer(r"<<(.+?)>>", t):
        if m.start() > last:
            out.append(("ko", t[last:m.start()]))
        out.append(("en", m.group(1)))
        last = m.end()
    if last < len(t):
        out.append(("ko", t[last:]))
    return [(l, s.strip()) for l, s in out if re.search(r"[가-힣A-Za-z0-9]", s)]


def sino(n):
    D, s = "영일이삼사오육칠팔구", ""
    for v, w in ((1000, "천"), (100, "백"), (10, "십")):
        q, n = divmod(n, v)
        if q:
            s += ("" if q == 1 else D[q]) + w
    return (s + (D[n] if n else "")) or "영"


def ko_read(t):   # 4번 → 사번 (한자어 수)
    return re.sub(r"(\d+)\s*(쪽|번|단원|과)", lambda m: sino(int(m.group(1))) + m.group(2), t).strip()


def ff(args, data):
    return subprocess.run(["ffmpeg", "-v", "error"] + args, input=data, capture_output=True, check=True).stdout


def tts(text, voice, speed, lang):
    body = {"text": text, "model_id": MODEL, "voice_settings": dict(SET, speed=speed), "language_code": lang}
    url = "https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_64" % voice
    for t in range(5):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": key(), "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if voice in QUIET:
                data = ff(["-i", "pipe:0", "-af", "loudnorm=I=-21", "-ar", "44100", "-ac", "1", "-b:a", "64k", "-f", "mp3", "pipe:1"], data)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 400 and "language_code" in body:
                body.pop("language_code")
                continue
            print("  retry", t, e.code, flush=True)
        except Exception as e:  # noqa
            print("  retry", t, e, flush=True)
        time.sleep(3 * (t + 1))
    raise SystemExit("TTS failed: " + text[:40])


def pcm(mp3):
    return ff(["-i", "pipe:0", "-ac", "1", "-ar", "44100", "-f", "s16le", "pipe:1"], mp3)


def line(t):
    parts = []
    for l, s in segs(t):
        if l == "ko":
            parts.append(tts(ko_read(s), KO[0], KO[1], "ko"))
        else:
            v = EN_POOL[int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16) % 8]
            parts.append(tts(s, v, EN_SPEED, "en"))
    if len(parts) == 1:
        return parts[0]
    buf = (b"\x00\x00" * int(44100 * GAP)).join(pcm(p) for p in parts)
    return ff(["-f", "s16le", "-ar", "44100", "-ac", "1", "-i", "pipe:0", "-codec:a", "libmp3lame", "-b:a", "64k", "-f", "mp3", "pipe:1"], buf)


if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for n in range(a, b + 1):
        f = os.path.join(R, "questions", "q%03d.json" % n)
        if not os.path.exists(f):
            print("skip", n)
            continue
        q = json.load(open(f, encoding="utf8"))
        d = os.path.join(OUT, "q%03d" % n)
        os.makedirs(d, exist_ok=True)
        for i, s in enumerate(q["slides"]):
            p = os.path.join(d, "%d.mp3" % i)
            if os.path.exists(p) and os.path.getsize(p) > 1000:
                continue
            open(p, "wb").write(line(s["say"]))
        print("ok", n, flush=True)
