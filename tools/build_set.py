"""questions/qNNN.json 들을 모아 quiz/data/sNN.js 를 만든다.
usage: python3 tools/build_set.py <세트번호> <첫문항> <끝문항> [--preview]"""
import json, re, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHO = ["(A) - (C) - (B)", "(B) - (A) - (C)", "(B) - (C) - (A)", "(C) - (A) - (B)", "(C) - (B) - (A)"]
INST = {"order": "주어진 글 다음에 이어질 글의 순서로 가장 적절한 것은?",
        "insert": "글의 흐름으로 보아, 주어진 문장이 들어가기에 가장 적절한 곳은?",
        "irrel": "다음 글에서 전체 흐름과 관계 없는 문장은?"}
def plain(h):  # 학생 화면에는 단서 표시(형광펜)를 지운다
    return re.sub(r'</?(b|em|mark)[^>]*>', '', h or '')
def body(q):
    t = q["type"]
    if t == "order":
        h = '<div class="given">' + plain(q["given"]) + '</div>'
        for k in "ABC":
            h += '<div class="para"><b class="lab">(' + k + ')</b> ' + plain(q[k]) + '</div>'
        return h, CHO
    if t == "insert":
        return ('<div class="given">' + plain(q["given"]) + '</div><div class="para">' + plain(q["passage"]) + '</div>'), ["①", "②", "③", "④", "⑤"]
    return '<div class="para">' + plain(q["passage"]) + '</div>', ["①", "②", "③", "④", "⑤"]
def chain(q):
    if q["type"] == "order":
        return ['<b>(' + p + ')</b> ' + re.sub(r'^\(' + p + r'\)\s*', '', re.sub(r'</?em>', '', s)) for p, s in q["chain"]]
    return q.get("chain", [])
sno, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
preview = "--preview" in sys.argv
out = []
for n in range(a, b + 1):
    f = os.path.join(R, "questions", "q%03d.json" % n)
    if not os.path.exists(f): continue
    q = json.load(open(f, encoding="utf8"))
    bd, ch = body(q)
    if q.get("note"): bd += '<p class="note">' + q["note"] + '</p>'
    out.append({"no": q["no"], "type": q["type"], "src": q["src"], "inst": INST[q["type"]], "body": bd, "choices": ch,
                "ans": q["ans"], "video": "v/q%03d.mp4" % n, "notes": q["notes"], "chain": chain(q)})
SET = {"id": "sunseo-basic-s" + sno, "title": "순서는 과학이다 Basic · " + ("샘플" if sno == "00" else str(int(sno)) + "회차"),
       "subtitle": "%d~%d번 · 문제당 5분 + 설명 영상" % (a, b), "preview": preview, "questions": out}
open(os.path.join(R, "quiz", "data", "s%s.js" % sno), "w", encoding="utf8").write("var SET = " + json.dumps(SET, ensure_ascii=False, indent=1) + ";\n")
print("s%s: %d문제" % (sno, len(out)))
