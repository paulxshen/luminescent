# run setups (<name>/<name>.py) then solve, in order; outputs in <name>/runs; usage: python3 run.py pn heater ring:gap=0.15
import os, sys
import luminescent as lumi

here = os.path.dirname(os.path.abspath(__file__))
for arg in sys.argv[1:]:  # name or name:k=v,k=v (overrides globals the script reads)
    name, _, kv = arg.partition(":")
    g = {k: eval(v) for k, v in (x.split("=") for x in kv.split(",") if x)}
    os.chdir(os.path.join(here, name))
    exec(open(f"{name}.py").read(), g)
    lumi.solve(g["path"])
