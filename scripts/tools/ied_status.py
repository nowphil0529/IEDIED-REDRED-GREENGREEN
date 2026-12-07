"""WP1 work status on the MacBook: who runs which job, at which stage, and the results so far.

Usage: python3 scripts/tools/ied_status.py [--no-fetch] [--all]
Reads origin/queue (job states, workers), origin/progress (stage of running jobs, written by run_wp1_job.ps1) and
origin/main results/<id>/result.json. Prints Markdown tables. --all also lists jobs that are not in the queue yet.
"""
import datetime as dt
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATES = ("running", "queue", "review", "failed", "done")
LABEL = {"running": "계산중", "queue": "대기", "review": "완료(검토 대기)", "failed": "실패", "done": "완료", None: "미투입"}
STAGE = {"start": "시작", "geometry": "1/4 형상", "mesh": "2/4 메시", "setup": "3/4 설정", "solve": "4/4 계산",
         "post": "저장", "error": "오류"}


def git(*a):
    r = subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def files(ref, path):
    return [l for l in git("ls-tree", "-r", "--name-only", ref, "--", path).splitlines() if l.endswith(".json")]


def show(ref, path):
    t = git("show", "%s:%s" % (ref, path))
    try:
        return json.loads(t) if t else None
    except ValueError:
        return None


def ago(iso):
    if not iso:
        return ""
    t = dt.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    m = (dt.datetime.now(dt.timezone.utc) - t).total_seconds() / 60
    return "%d분 전" % m if m < 120 else "%.1f시간 전" % (m / 60)


def minutes(iso):
    if not iso:
        return ""
    t = dt.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    return "%d분" % ((dt.datetime.now(dt.timezone.utc) - t).total_seconds() / 60)


def main():
    if "--no-fetch" not in sys.argv:
        git("fetch", "-q", "origin", "queue", "progress", "main")
    jobs = {}
    for st in STATES:
        for f in files("origin/queue", "jobs/%s" % st):
            j = show("origin/queue", f)
            if j and str(j.get("group", "")).startswith(("D", "wp1")) or (j and str(j.get("id", "")).startswith("wp1")):
                jobs[j["id"]] = (st, j)
    prog = {}
    for f in files("origin/progress", "jobs"):
        p = show("origin/progress", f)
        if p:
            prog[p["id"]] = p
    ids = sorted(jobs)
    if "--all" in sys.argv:
        src = os.path.join(REPO, "jobs_src", "WP1_edges")
        ids = sorted(set(ids) | {f[:-5] for f in os.listdir(src) if f.endswith(".json")})
    now = dt.datetime.now().strftime("%m-%d %H:%M")
    print("## WP1 작업 현황 (%s)\n" % now)
    print("| 작업 | 상태 | 노트북 | 단계 | 내용 | 경과 | Cd | F (N) |")
    print("|---|---|---|---|---|---|---|---|")
    count = {}
    for i in ids:
        st, j = jobs.get(i, (None, {}))
        count[LABEL[st]] = count.get(LABEL[st], 0) + 1
        claim = j.get("claim") or {}
        p = prog.get(i, {})
        who = claim.get("worker") or p.get("worker", "")
        stage, detail, el = "", "", ""
        if st == "running":
            if p and p.get("started", "") >= claim.get("started", ""):
                stage, detail = STAGE.get(p.get("stage"), p.get("stage", "")), p.get("detail", "")
                detail += " (%s)" % ago(p.get("updated"))
            else:
                stage = "시작 전 보고 없음"
            el = minutes(claim.get("started"))
        elif st == "failed":
            att = (j.get("attempts") or [{}])[-1]
            detail = str(att.get("error", ""))[:60]
        cd = f = ""
        if st in ("review", "done"):
            r = show("origin/main", "results/%s/result.json" % i)
            if r:
                cd = "%.4f" % r["Cd"] if r.get("Cd") is not None else ""
                f = "%.1f" % r["F_N"] if r.get("F_N") is not None else ""
                if r.get("status") != "Done":
                    detail = r.get("status", "")
        print("| %s | %s | %s | %s | %s | %s | %s | %s |" % (i, LABEL[st], who, stage, detail, el, cd, f))
    print("\n" + ", ".join("%s %d" % kv for kv in sorted(count.items())))
    print("\n## 노트북\n")
    print("| 노트북 | ANSYS | 상태 | 작업 | 마지막 신호 |")
    print("|---|---|---|---|---|")
    for f in files("origin/queue", "workers"):
        w = show("origin/queue", f)
        if w:
            print("| %s | %s | %s | %s | %s |" % (w.get("name"), ", ".join(w.get("ansys") or []), w.get("state", ""),
                                                 w.get("job") or "", ago(w.get("last_seen"))))


if __name__ == "__main__":
    main()
