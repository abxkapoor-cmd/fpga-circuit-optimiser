from translate import to_verilog
from measure import measure
from optimise import optimise
from check import check

formulas = [
    ("+", ("*", "a", "b"), ("*", "a", "c")),                          # a*b + a*c
    ("+", ("*", "a", "b"), ("*", "c", "b")),                          # a*b + c*b
    ("+", ("+", ("*", "a", "b"), ("*", "a", "c")), ("*", "a", "d")),  # a*b + a*c + a*d
    ("+", ("*", ("*", "a", "b"), "c"), ("*", "a", ("*", "b", "b"))),  # a*b*c + a*b*b
    ("+", ("*", "a", "b"), ("*", "c", "d")),                          # a*b + c*d
    ("+", ("*", "a", ("+", "b", "b")), ("*", "a", ("+", "c", "c"))),  # a*(b+b) + a*(c+c)
]

for f in formulas:
    best = optimise(f)                  # find the cheapest version
    before = measure(f)                 # real size of the original
    after = measure(best)               # real size of the new one
    saved = round(100 * (before - after) / before)
    print(to_verilog(f), "->", to_verilog(best))
    print("   ", before, "->", after, "LUTs,", saved, "% saved,", check(f, best), "wrong")