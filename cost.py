

def bits(f):                    # how wide is this answer?
    if isinstance(f, str):
        return 8
    op, left, right = f
    if op == "<<":
        return bits(left) + int(right)
    if op == "+":
        return max(bits(left), bits(right)) + 1
    if op == "*":
        return bits(left) + bits(right)

def part_cost(op, l, r):        # one part, with inputs l and r bits wide
    if op == "<<":
        return 0
    if op == "+":
        return max(l, r)
    if op == "*":
        return round(103 * l * r / 64)

def cost(f):                    # the whole formula
    if isinstance(f, str):
        return 0
    op, left, right = f
    return part_cost(op, bits(left), bits(right)) + cost(left) + cost(right)

if __name__ == "__main__":
    from translate import old, new
    print("old guess:", cost(old))
    print("new guess:", cost(new))
    print(make_module("shift", ("<<", "a", "1")))