from egglog import *
from translate import to_verilog, old
from cost import cost, part_cost

class Num(Expr):                                # a number inside the e-graph
    def __init__(self, name: StringLike): ...
    def __add__(self, other: "Num") -> "Num": ...
    def __mul__(self, other: "Num") -> "Num": ...
    def double(self) -> "Num": ...

x, y, z = vars_("x y z", Num)
rules = ruleset(
    rewrite(x + y).to(y + x),                   # swap an add
    rewrite(x * y).to(y * x),                   # swap a multiply
    rewrite((x + y) + z).to(x + (y + z)),       # regroup an add
    rewrite((x * y) + (x * z)).to(x * (y + z)), # factor out x
    rewrite((x * y) * z).to(x * (y * z)),       # regroup a multiply
    rewrite(x * (y + z)).to((x * y) + (x * z)), # expand, the reverse of factoring
    rewrite(x + x).to(x.double()),              # doubling
    rewrite(x * y.double()).to((x * y).double()),            # multiply first, then double
    rewrite(x.double() + y.double()).to((x + y).double()),   # add first, then double once
)

def to_egg(f):                                  # our formula -> egglog
    if isinstance(f, str):
        return Num(f)
    op, left, right = f
    if op == "+":
        return to_egg(left) + to_egg(right)
    if op == "*":
        return to_egg(left) * to_egg(right)
    if args := get_callable_args(e, Num.double):
        return ("<<", from_egg(args[0]), "1")

def from_egg(e):                                # egglog -> our formula
    if args := get_callable_args(e, Num.__add__):
        return ("+", from_egg(args[0]), from_egg(args[1]))
    if args := get_callable_args(e, Num.__mul__):
        return ("*", from_egg(args[0]), from_egg(args[1]))
    if args := get_callable_args(e, Num.double):        
        return ("<<", from_egg(args[0]), "1")           
    return get_literal_value(get_callable_args(e, Num)[0])

def price(egraph, e, children):                 # score one entry
    if get_callable_fn(e) == Num.double:
        cost_x, width = children[0]
        return (cost_x, width + 1)
    if len(children) < 2:                       # just a letter: free, 8 bits
        return (0, 8)
    (cost_l, l), (cost_r, r) = children         # each side's cost and width
    if get_callable_fn(e) == Num.__add__:
        return (cost_l + cost_r + part_cost("+", l, r), max(l, r) + 1)
    return (cost_l + cost_r + part_cost("*", l, r), l + r)

def optimise(f):
    egraph = EGraph()
    start = egraph.let("start", to_egg(f))          # put the formula in
    egraph.run(rules * 6)                           # apply the rules, 6 rounds
    best = egraph.extract(start, cost_model=price)  # take the cheapest out
    return from_egg(best)

if __name__ == "__main__":
    best = optimise(old)
    print("start:", to_verilog(old), " guess:", cost(old))
    print("best: ", to_verilog(best), " guess:", cost(best))

    twice = ("+", ("*", "a", "b"), ("*", "a", "b"))
    print("twice:", to_verilog(twice), "->", to_verilog(optimise(twice)))

