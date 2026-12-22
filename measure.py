import subprocess
from translate import make_module, old, new

def measure(f):
    # save the formula as a Verilog file
    with open("temp.v", "w") as file:
        file.write(make_module("top", f))

    # run Yosys on it and keep what it prints
    command = "read_verilog temp.v; synth_xilinx -flatten -top top; stat"
    result = subprocess.run(["yosys", "-p", command], capture_output=True, text=True)

    # keep only the last parts list and add up LUTs to get a total
    report = result.stdout.split("Printing statistics")[-1]
    total = 0
    for line in report.splitlines():
        words = line.split()
        if len(words) == 2 and words[0].startswith("LUT"):
            total = total + int(words[1])
    return total

print("old:", measure(old))
print("new:", measure(new))