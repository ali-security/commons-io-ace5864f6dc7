# Surefire prints only per-class skip counts: list every skipped test with its reason
# (assumption skips also quote the assume call from the test source) and the passed count.
import glob, os, re, xml.etree.ElementTree as ET
run = fail = skip = 0
lines = []
for f in sorted(glob.glob("target/surefire-reports/TEST-*.xml")):
    for tc in ET.parse(f).getroot().iter("testcase"):
        run += 1
        if tc.find("failure") is not None or tc.find("error") is not None:
            fail += 1
        s = tc.find("skipped")
        if s is None:
            continue
        skip += 1
        cls, name = tc.get("classname"), tc.get("name")
        msg = (s.get("message") or (s.text or "").strip() or "no message given").splitlines()[0]
        src = os.path.join("src", "test", "java", *cls.split(".")) + ".java"
        if msg.startswith("Assumption failed") and os.path.exists(src):
            body = open(src, encoding="utf-8", errors="replace").read().split("void " + name + "(", 1)
            m = re.search(r"assume\w*\(.*?\);", body[1], re.S) if len(body) > 1 else None
            if m:
                msg += " [" + " ".join(m.group(0).split()) + "]"
        lines.append("SKIPPED: %s.%s -- %s" % (cls, name, msg))
for l in lines:
    print(l)
print("Test summary: %d run, %d passed, %d failed/errored, %d skipped" % (run, run - fail - skip, fail, skip))
