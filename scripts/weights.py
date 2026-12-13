"""Convert an untrusted JSON vector to an exact Lean certificate expression."""
from fractions import Fraction
import json, sys

def certificate(xs):
    if not isinstance(xs, list) or not xs or any(type(x) not in (int, str) for x in xs):
        raise ValueError("Expected nonempty list of integers or quoted fractions")
    def render(x):
        q = Fraction(x)
        return f"({q.numerator} / {q.denominator} : ℚ)"
    result = render(xs[-1])
    for i in reversed(range(len(xs)-1)):
        result = f"if i.val = {i} then {render(xs[i])} else {result}"
    return f"(⟨fun i => {result}⟩ : ResearchMath.Separation.Certificate (Fin {len(xs)}) ℚ)"

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    print(certificate(json.load(sys.stdin)))
