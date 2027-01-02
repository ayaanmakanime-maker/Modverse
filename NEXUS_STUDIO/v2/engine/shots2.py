"""All shots of version 2, chapter by chapter. usage: see film2.py"""
import importlib, os
from film2 import *
for _m in ("sh1", "sh2", "sh3", "sh4", "sh5", "sh6"):
    if os.path.exists(f"{H_}/{_m}.py"): importlib.import_module(_m)
if __name__ == "__main__": main(sys.argv)
