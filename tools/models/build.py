"""blender -b --factory-startup --python build.py -- <outdir> <names...>"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base
A = sys.argv[sys.argv.index("--") + 1:]; out = A[0]; os.makedirs(out, exist_ok=True)
import chars
try: import props
except ImportError: props = None
for n in A[1:]: t = time.time(); (getattr(chars, n, None) or getattr(props, n))().write(out); print(f"TIME {n} {time.time() - t:.1f}s")
