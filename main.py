import ast
import sys
from translate import to_verilog, make_module
from measure import measure
from optimise import optimise
from check import check

def read_formula(node):             # Python's version of the formula -> ours
    if isinstance(node, ast.Name) and node.id in list("abcdefgh"):
        return node.id
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return ("+", read_formula(node.left), read_formula(node.right))
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        return ("*", read_formula(node.left), read_formula(node.right))
    sys.exit("Please only use the letters a to h, +, * and brackets")

if len(sys.argv) != 2:
    sys.exit('Usage: python3 main.py "a*b + a*c"')

f = read_formula(ast.parse(sys.argv[1], mode="eval").body)
best = optimise(f)

print("You typed:", to_verilog(f), "=", measure(f), "LUTs")
print("Best:     ", to_verilog(best), "=", measure(best), "LUTs")
print("Check:    ", check(f, best), "wrong out of 100000")

with open("best.v", "w") as file:
    file.write(make_module("best", best))
print("Saved the circuit to best.v")