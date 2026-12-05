# 043 - Demo GIF in the README (Stage 22j)

`scripts/make_demo_gif.py` renders `docs/demo.gif` from the real output of `scripts/demo.py` (offline, scripted model; the
GIF says so on its first line). Only the random temp folder name is shortened. Needs Pillow (dev tool only, not a runtime
dependency). `scripts/stage22j_readme.py` places it in the README.
