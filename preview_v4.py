# -*- coding: utf-8 -*-
import importlib.util, os

def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

HERE = os.path.dirname(os.path.abspath(__file__))
bf = load(os.path.join(HERE, "build_final.py"), "bf")
b = bf.b
anim = load(os.path.join(HERE, "end_anim.py"), "anim")

logo = b.make_logo()
ec = b.end_card(bf.intro_base(), logo, b.NAME).convert("RGBA")
b._base_card = ec
anim.b._base_card = ec

targets = {int(0.5 * bf.FPS): "p_0.5", int(3.5 * bf.FPS): "p_3.5", int(6.2 * bf.FPS): "p_6.2"}
n = int(bf.INTRO_DUR * bf.FPS)
for i, f in enumerate(bf.intro_frames(n)):
    if i in targets:
        f.save("%s.png" % targets[i])
        print("saved", targets[i])

for t, nm in ((4.82, "p_end65.5"), (5.30, "p_end66.0")):
    anim.frame(t).save("%s.png" % nm)
    print("saved", nm, t)
