"""Общие операции ввода, преобразования корней и вывода."""
import sys
from decimal import Decimal, InvalidOperation, getcontext

getcontext().prec = 50
ZERO = Decimal(0)


def read_coefficients(arguments):
    values = []
    for index, name in enumerate("ABC"):
        raw = arguments[index] if index < len(arguments) else None
        while True:
            if raw is None:
                raw = input(f"Введите {name}: ")
            try:
                value = Decimal(raw)
                if not value.is_finite():
                    raise ValueError
                values.append(value)
                break
            except (InvalidOperation, ValueError):
                print(f"Ошибка: {name} должно быть конечным числом.")
                raw = None
    return tuple(values)


def real_roots(values):
    roots = set()
    for value in values:
        if value >= 0:
            root = value.sqrt()
            roots.update((-root, root))
    return tuple(sorted(roots))


def quadratic_values(a, b, c, discriminant):
    # Устойчивая формула избегает вычитания близких чисел.
    square_root = discriminant.sqrt()
    q = -(b + (square_root if b >= 0 else -square_root)) / 2
    return q / a, c / q


def format_number(value):
    return "0" if value == 0 else format(value.normalize(), ".10g")


def show_result(a, b, c, result):
    discriminant, roots = result
    print(f"A = {a}; B = {b}; C = {c}")
    print("D =", format_number(discriminant))
    if a == 0:
        print("A = 0: решается вырожденное уравнение.")
    if roots is None:
        print("Любое действительное число является корнем.")
    elif not roots:
        print("Действительных корней нет.")
    else:
        print("Действительные корни:",
              "; ".join(map(format_number, roots)))


def run(solver):
    if len(sys.argv) > 4:
        print("Использование: python <файл.py> [A [B [C]]]")
        return 2
    try:
        a, b, c = read_coefficients(sys.argv[1:])
        show_result(a, b, c, solver(a, b, c))
        return 0
    except (EOFError, KeyboardInterrupt):
        print("\nВвод прерван.")
        return 1
