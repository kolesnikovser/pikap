"""Объектное решение: коэффициенты и операции в одном классе."""
from dataclasses import dataclass
from decimal import Decimal

if __package__:
    from .common import real_roots, quadratic_values, run
else:
    from common import real_roots, quadratic_values, run


@dataclass(frozen=True)
class BiquadraticEquation:
    a: Decimal
    b: Decimal
    c: Decimal

    @property
    def discriminant(self):
        return self.b * self.b - 4 * self.a * self.c

    def solve(self):
        d = self.discriminant
        if self.a == 0:
            if self.b == 0:
                return d, None if self.c == 0 else ()
            return d, real_roots((-self.c / self.b,))
        if d < 0:
            return d, ()
        if d == 0:
            values = (-self.b / (2 * self.a),)
        else:
            values = quadratic_values(self.a, self.b, self.c, d)
        return d, real_roots(values)


if __name__ == "__main__":
    raise SystemExit(run(
        lambda a, b, c: BiquadraticEquation(a, b, c).solve()))
