from cost import bits

# Turns formula(f) into text 
def to_verilog(f):  
    if isinstance(f, str):    # is formula only text?
        return f
    op, left, right = f       # formula is by default written with operation first, then left and right
    return f"({to_verilog(left)} {op} {to_verilog(right)})"  # formula is returned as left , op , right 

def letters(f):
    if isinstance(f, str):
        return {f}
    op, left, right = f
    if op == "<<":
        return letters(left)
    return letters(left) | letters(right)  # combines the two sets

def make_module(name, f, width = None):
    if width is None:
        width = bits(f)
    
    inputs = ", ".join(sorted(letters(f)))
    return f"""module {name}(
  input  [7:0]  {inputs},
  output [{width - 1}:0] y
);
  assign y = {to_verilog(f)};
endmodule
"""

old = ("+", ("*", "a", "b"), ("*", "a", "c"))
new = ("*", "a", ("+", "b", "c"))

if __name__ == "__main__":
    print(make_module("old", old))
    print(make_module("new", new))