
# Turns formula(f) into text 
def to_verilog(f):  
    if isinstance(f, str):    # is formula only text?
        return f
    op, left, right = f       # formula is by default written with operation first, then left and right
    return f"({to_verilog(left)} {op} {to_verilog(right)})"  ## formula is returned as left , op , right 

def make_module(name, f):
    return f"""module {name}(
  input  [7:0]  a, b, c,
  output [16:0] y
);
  assign y = {to_verilog(f)};
endmodule
"""

old = ("+", ("*", "a", "b"), ("*", "a", "c"))
new = ("*", "a", ("+", "b", "c"))

if __name__ == "__main__":
    print(make_module("old", old))
    print(make_module("new", new))