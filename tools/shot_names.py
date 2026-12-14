"""Print the still shots' names and the loop camera's name as the source defines them
(`cpb.shots`), for the Node tools: `[shots] hero,cafe,... loop=loop`.

  blender -b --factory-startup --python-exit-code 1 -P tools/shot_names.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from cpb import shots  # noqa: E402

print("[shots] %s loop=%s" % (",".join(shots.shot_names()), shots.LOOP.name))
