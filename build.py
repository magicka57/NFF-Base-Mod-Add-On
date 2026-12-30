"""Builds NFF More Home Bases from your own copy of NFF 2.8.6b.

    python build.py "<folder of the extracted NFF 2.8.6b download>" [--bases 60]

Output goes to build/mod. Then run compile.bat to compile the scripts.
"""
import argparse, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(description="Build NFF More Home Bases")
ap.add_argument("nff", help="folder of the extracted NFF 2.8.6b download")
ap.add_argument("--bases", type=int, default=60, help="total bases, 21 to 128 (default 60)")
a = ap.parse_args()
if not 21 <= a.bases <= 128:
    ap.error("--bases must be from 21 to 128")

def find(name):
    hits = [os.path.join(d, name) for d, _, files in os.walk(a.nff) if name in files]
    # the download also holds the original-Skyrim (LE) plugin; use the SSE one
    hits = [h for h in hits if "Main LE" not in h]
    if not hits:
        sys.exit("Could not find %s inside %s" % (name, a.nff))
    return sorted(hits, key=lambda h: "SSE" not in h)[0]

esp = find("nwsFollowerFramework.esp")
src = os.path.dirname(find("nwsFollowerHomeScript.psc"))
mod = os.path.join(here, "build", "mod")
scripts = os.path.join(mod, "Source", "Scripts")
os.makedirs(scripts, exist_ok=True)
out = os.path.join(mod, "nwsFF_MoreHomeBases.esp")
extra = str(a.bases - 20)
print("NFF plugin: ", esp)
print("NFF scripts:", src)

def run(tool, *args):
    subprocess.run([sys.executable, os.path.join(here, "tools", tool), *args], check=True)

run("build_esp.py", esp, out, extra)
run("verify.py", esp, out, extra)
run("patch_scripts.py", src, scripts)
print("\nDone. Now run compile.bat.")
