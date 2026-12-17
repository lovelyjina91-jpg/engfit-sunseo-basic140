"""전체 빌드: 회차 세트(s01~s10, 14문제씩) + 전체 데이터(all.js) + 목록(index.html) + QR.
usage: python3 tools/build_all.py"""
import json, os, subprocess, sys, html
import qrcode
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://lovelyjina91-jpg.github.io/engfit-sunseo-basic140/quiz/"
sys.path.insert(0, os.path.join(R, "tools"))
TYPE = {"order": "글의 순서", "insert": "문장 삽입", "irrel": "무관한 문장"}
CIRC = "①②③④⑤"
SETS = [(i + 1, i * 14 + 1, i * 14 + 14) for i in range(10)]
for s, a, b in SETS:
    subprocess.run([sys.executable, os.path.join(R, "tools", "build_set.py"), "%02d" % s, str(a), str(b)], check=True)
# 전체 데이터
allq = []
for s, a, b in SETS:
    txt = open(os.path.join(R, "quiz", "data", "s%02d.js" % s), encoding="utf8").read()
    d = json.loads(txt[len("var SET = "):].rstrip().rstrip(";"))
    for q in d["questions"]:
        q["set"] = s; allq.append(q)
open(os.path.join(R, "quiz", "data", "all.js"), "w", encoding="utf8").write("var ALL = " + json.dumps(allq, ensure_ascii=False) + ";\n")
# QR
qd = os.path.join(R, "quiz", "qr"); os.makedirs(qd, exist_ok=True)
def mkqr(url, path):
    img = qrcode.make(url, box_size=8, border=2); img.save(path)
for q in allq:
    mkqr(BASE + "watch.html?q=%d" % q["no"], os.path.join(qd, "q%03d.png" % q["no"]))
for s, a, b in SETS:
    mkqr(BASE + "play.html?s=%02d" % s, os.path.join(qd, "set%02d.png" % s))
mkqr(BASE, os.path.join(qd, "index.png"))
# 목록 페이지
have = {q["no"] for q in allq}
vids = {n for n in have if os.path.exists(os.path.join(R, "quiz", "v", "q%03d.mp4" % n))}
rows = ""
for s, a, b in SETS:
    qs = [q for q in allq if q["set"] == s]
    rows += '<section class="set"><div class="sh"><img src="qr/set%02d.png" alt="QR"><div><h2>%d회차 · %d~%d번</h2><p>%s</p><a class="go" href="play.html?s=%02d">▶ 5분 타이머 퀴즈 시작</a></div></div><ul>' % (
        s, s, a, b, " · ".join(sorted({TYPE[q["type"]] for q in qs})), s)
    for q in qs:
        rows += '<li><a href="watch.html?q=%d"><b>%03d</b> <span>%s</span> <i>%s</i> %s</a></li>' % (
            q["no"], q["no"], TYPE[q["type"]], html.escape(q["src"]), "" if q["no"] in vids else ' <u>영상 준비중</u>')
    rows += "</ul></section>"
idx = open(os.path.join(R, "tools", "index.tpl.html"), encoding="utf8").read().replace("{{ROWS}}", rows).replace("{{N}}", str(len(allq))).replace("{{V}}", str(len(vids)))
open(os.path.join(R, "quiz", "index.html"), "w", encoding="utf8").write(idx)
# QR 인쇄 모음
cards = "".join('<div class="c"><img src="qr/q%03d.png"><b>%03d</b><span>%s</span></div>' % (q["no"], q["no"], TYPE[q["type"]]) for q in allq)
sets = "".join('<div class="c big"><img src="qr/set%02d.png"><b>%d회차 퀴즈</b><span>%d~%d번</span></div>' % (s, s, a, b) for s, a, b in SETS)
pr = open(os.path.join(R, "tools", "qrprint.tpl.html"), encoding="utf8").read().replace("{{SETS}}", sets).replace("{{CARDS}}", cards)
open(os.path.join(R, "quiz", "qr.html"), "w", encoding="utf8").write(pr)
print("all:", len(allq), "videos:", len(vids))
