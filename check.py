import subprocess
from translate import make_module, letters, old
from cost import bits
from optimise import optimise

def check(before, after):
    width = bits(before)
    names = ", ".join(sorted(letters(before)))
    randoms = " ".join(f"{n} = $random;" for n in sorted(letters(before)))

    test = f"""module test;
  reg  [7:0] {names};
  wire [{width - 1}:0] y1, y2;
  integer i, wrong;
  circuit1 c1({names}, y1);
  circuit2 c2({names}, y2);
  initial begin
    wrong = 0;
    for (i = 0; i < 100000; i = i + 1) begin
      {randoms}
      #1 if (y1 !== y2) wrong = wrong + 1;
    end
    $display("%0d", wrong);
  end
endmodule
"""
    with open("temp_check.v", "w") as file:
        file.write(make_module("circuit1", before, width))
        file.write(make_module("circuit2", after, width))
        file.write(test)

    subprocess.run(["iverilog", "-o", "temp_check", "temp_check.v"], check=True)
    result = subprocess.run(["vvp", "temp_check"], capture_output=True, text=True, check=True)
    return int(result.stdout.split()[0])        # how many answers were different

if __name__ == "__main__":
    bad = ("+", "a", ("*", "b", "c"))           # wrong on purpose
    print("optimised:", check(old, optimise(old)), "wrong out of 100000")
    print("bad swap: ", check(old, bad), "wrong out of 100000")