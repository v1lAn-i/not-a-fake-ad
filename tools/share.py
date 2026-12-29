"""Builds share/: the same game as a page without <html> or <head>, for hosts that add their own.   python3 tools/share.py
The models travel as base64 in a .json there, because some hosts refuse .bin files."""
import base64, json, os, re, shutil
here = os.path.dirname(os.path.abspath(__file__)); web = os.path.join(here, "..", "web"); out = os.path.join(here, "..", "share")
shutil.rmtree(out, ignore_errors=True); os.makedirs(os.path.join(out, "data"))
for d in ("js", "css"): shutil.copytree(os.path.join(web, d), os.path.join(out, d))
shutil.copy(os.path.join(web, "data", "fx.png"), os.path.join(out, "data"))
pack = os.path.join(out, "data", "models.json"); json.dump({"data": base64.b64encode(open(os.path.join(web, "data", "models.pack"), "rb").read()).decode()}, open(pack, "w"))
body = re.search(r"<body[^>]*>(.*)</body>", open(os.path.join(web, "index.html")).read(), re.S).group(1).strip()
head = f'''<title>Not a fake ad</title>
<meta name="claude:search" content="A playable 3D bridge shooter in the style of the crowd-runner ads that never match the real game. Drag to steer a blue-helmet squad, shoot gates to grow their numbers, burst tyre stacks for guns and vehicles, then beat the giant boss. Mobile game, gate runner, fake ad game.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="css/game.css">
<script>document.documentElement.dataset.pack = 'data/models.json'; document.documentElement.dataset.size = {os.path.getsize(pack)}; document.body && (document.body.dataset.at = 'title');</script>
'''
open(os.path.join(out, "page.html"), "w").write(head + body + "\n"); print("share/", round(sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(out) for f in fs) / 1e6, 1), "MB")
