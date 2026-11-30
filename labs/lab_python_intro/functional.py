"""Чистая функция решения с сопоставлением с образцом."""
if __package__:
    from .common import real_roots, quadratic_values, run
else:
    from common import real_roots, quadratic_values, run


def solve(a, b, c):
    d = b * b - 4 * a * c
    match (a, b, c):
        case (0, 0, 0):
            return d, None
        case (0, 0, _):
            return d, ()
        case (0, _, _):
            return d, real_roots((-c / b,))
        case _ if d < 0:
            return d, ()
        case _ if d == 0:
            return d, real_roots((-b / (2 * a),))
        case _:
            return d, real_roots(quadratic_values(a, b, c, d))


if __name__ == "__main__":
    raise SystemExit(run(solve))
