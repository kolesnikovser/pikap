"""Процедурное решение: последовательность вызовов функций."""
if __package__:
    from .common import real_roots, quadratic_values, run
else:
    from common import real_roots, quadratic_values, run


def solve(a, b, c):
    discriminant = b * b - 4 * a * c
    if a == 0:
        if b == 0:
            return discriminant, None if c == 0 else ()
        return discriminant, real_roots((-c / b,))
    if discriminant < 0:
        return discriminant, ()
    if discriminant == 0:
        values = (-b / (2 * a),)
    else:
        values = quadratic_values(a, b, c, discriminant)
    return discriminant, real_roots(values)


if __name__ == "__main__":
    raise SystemExit(run(solve))
