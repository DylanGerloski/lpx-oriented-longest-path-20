"""One command for the bundle: python run.py   (Python 3, standard library only).
Runs verify_dl.py on four inputs and checks each verdict against the expected one written here before the run:
  gadget_hit1.json at l = 20  -> PASS  (the claim: oriented D_20, 460 vertices)
  paper at l = 28             -> PASS  (positive control: the 14-vertex gadget of arXiv 2611.36316, its D_28)
  plant_i.json at l = 20      -> FAIL  (a check that can fail: longest path becomes 21)
  plant_ii.json at l = 20     -> FAIL  (a check that can fail: the certificate is missing)
Prints ALL AS EXPECTED only if all four match."""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
CASES = [("gadget_hit1.json", 20, True, {"vertices": 460, "lambda": 20}),
         ("paper", 28, True, {"vertices": 868, "lambda": 28}),
         ("plant_i.json", 20, False, {"lambda": 21}),
         ("plant_ii.json", 20, False, {"lambda": 20, "certificate_B": False})]
allok = True
for src, l, want, facts in CASES:
    arg = src if src == "paper" else os.path.join(here, src)
    r = subprocess.run([sys.executable, "-I", os.path.join(here, "verify_dl.py"), arg, str(l)],
                       capture_output=True, text=True)
    rep = json.loads(r.stdout.splitlines()[0])
    ok = r.returncode == 0 and rep["PASS"] == want and all(rep.get(k) == v for k, v in facts.items())
    allok = allok and ok
    print("%-18s l=%-3d vertices=%-4d lambda=%-3d verdict=%-4s expected=%-4s %s" % (
        src, l, rep["vertices"], rep["lambda"], "PASS" if rep["PASS"] else "FAIL", "PASS" if want else "FAIL",
        "ok" if ok else "MISMATCH"))
print("TRIAGE g126 bundle:", "ALL AS EXPECTED" if allok else "MISMATCH")
sys.exit(0 if allok else 1)
