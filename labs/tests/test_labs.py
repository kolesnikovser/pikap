"""Проверки требований и граничных случаев. Запуск из папки labs."""
import contextlib
import io
import json
import random
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from lab_python_intro import procedural, functional
from lab_python_intro.common import read_coefficients
from lab_python_intro.object_oriented import BiquadraticEquation
from lab_python_fp.field import field
from lab_python_fp.gen_random import gen_random
from lab_python_fp.unique import Unique
from lab_python_fp.print_result import print_result
from lab_python_fp.cm_timer import cm_timer_1, cm_timer_2
from lab_python_fp.process_data import f1, f2, f3, f4

ROOT = Path(__file__).resolve().parents[1]


class EquationTests(unittest.TestCase):
    def test_branches_for_all_paradigms(self):
        cases = [
            ((1, -5, 4), (-2, -1, 1, 2)),
            ((1, 0, 1), ()),
            ((1, -2, 1), (-1, 1)),
            ((1, 2, 1), ()),
            ((1, 3, 2), ()),
            ((1, 0, -16), (-2, 2)),
            ((1, 0, 0), (0,)),
            ((1, -4, 0), (-2, 0, 2)),
            ((0, 2, -8), (-2, 2)),
            ((0, 2, 8), ()),
            ((0, 2, 0), (0,)),
            ((0, 0, 1), ()),
            ((0, 0, 0), None),
        ]
        solvers = [procedural.solve, functional.solve,
                   lambda a, b, c: BiquadraticEquation(a, b, c).solve()]
        for coefficients, expected in cases:
            a, b, c = map(Decimal, coefficients)
            for solver in solvers:
                with self.subTest(coefficients=coefficients, solver=solver):
                    discriminant, roots = solver(a, b, c)
                    self.assertEqual(discriminant, b * b - 4 * a * c)
                    self.assertEqual(roots, expected)

    def test_generated_equations_and_small_root(self):
        for first in range(7):
            for second in range(7):
                a, b, c = map(Decimal, (1, -first-second, first*second))
                expected = {sign * Decimal(y).sqrt()
                            for y in (first, second) for sign in (-1, 1)}
                self.assertEqual(set(procedural.solve(a, b, c)[1]), expected)
        roots = procedural.solve(Decimal(1), Decimal('-1e40'), Decimal(1))[1]
        self.assertEqual(roots, tuple(map(Decimal,
                         ['-1e20', '-1e-20', '1e-20', '1e20'])))

    def test_bad_coefficients_are_reentered(self):
        with patch('builtins.input', side_effect=['bad', '1.5', 'NaN', '2']), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(read_coefficients(['oops', '3']),
                             (Decimal('1.5'), Decimal(3), Decimal(2)))

    def test_partial_arguments(self):
        with patch('builtins.input', side_effect=['-5', '4']):
            self.assertEqual(read_coefficients(['1']),
                             (Decimal(1), Decimal(-5), Decimal(4)))

    def test_direct_console_launches(self):
        for name in ['procedural', 'object_oriented', 'functional']:
            result = subprocess.run(
                [sys.executable, '-X', 'utf8',
                 str(ROOT / 'lab_python_intro' / f'{name}.py'),
                 'wrong', '-5', '4'], input='1\n', text=True,
                encoding='utf-8', capture_output=True, check=True)
            self.assertIn('-2; -1; 1; 2', result.stdout)
            self.assertIn('Ошибка', result.stdout)


class FunctionalTests(unittest.TestCase):
    def test_field_single_multiple_and_false_values(self):
        data = [{'a': 0, 'b': None}, {}, {'a': None},
                {'a': False, 'b': ''}, {'b': 2}]
        self.assertEqual(list(field(data, 'a')), [0, False])
        self.assertEqual(list(field(data, 'a', 'b')),
                         [{'a': 0}, {'a': False, 'b': ''}, {'b': 2}])
        self.assertEqual(list(field([], 'a')), [])
        with self.assertRaises(AssertionError):
            list(field(data))

    def test_random_count_and_inclusive_bounds(self):
        random.seed(42)
        values = list(gen_random(1000, -2, 3))
        self.assertEqual(len(values), 1000)
        self.assertEqual(set(values), set(range(-2, 4)))
        self.assertEqual(list(gen_random(3, 7, 7)), [7, 7, 7])
        self.assertEqual(list(gen_random(0, 0, 1)), [])
        for arguments in [(-1, 0, 1), (1, 3, 2)]:
            with self.assertRaises(ValueError):
                list(gen_random(*arguments))

    def test_unique_preserves_first_and_accepts_generator(self):
        values = ['A', 'a', 'Б', 'б', 'A']
        self.assertEqual(list(Unique(values)), ['A', 'a', 'Б', 'б'])
        self.assertEqual(list(Unique(iter(values), ignore_case=True)), ['A', 'Б'])
        self.assertEqual(list(Unique([[1], [1], [2]])), [[1], [2]])
        iterator = Unique(iter([1, 1, 2]))
        self.assertIs(iter(iterator), iterator)
        self.assertEqual(next(iterator), 1)
        self.assertEqual(next(iterator), 2)
        with self.assertRaises(StopIteration):
            next(iterator)
        self.assertEqual(values, ['A', 'a', 'Б', 'б', 'A'])

    def test_unique_options(self):
        with self.assertRaises(TypeError):
            Unique([], ignore_case='yes')
        with self.assertRaises(TypeError):
            Unique([], wrong=True)

    def test_sort_both_variants(self):
        from lab_python_fp.sort import data
        expected = [123, 100, -100, -30, 30, 4, -4, 1, -1, 0]
        self.assertEqual(sorted(data, key=abs, reverse=True), expected)
        self.assertEqual(sorted(data, key=lambda x: abs(x), reverse=True), expected)

    def test_decorator_output_arguments_and_return_identity(self):
        for value, expected in [(1, '1\n'), ('iu5', 'iu5\n'),
                                ([1, 2], '1\n2\n'),
                                ({'a': 1}, 'a = 1\n')]:
            @print_result
            def sample(item, *, extra=0):
                return item
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertIs(sample(value, extra=1), value)
            self.assertEqual(output.getvalue(), 'sample\n' + expected)
            self.assertEqual(sample.__name__, 'sample')

    def test_timers_on_success_and_exception(self):
        for timer in (cm_timer_1, cm_timer_2):
            for fail in (False, True):
                output = io.StringIO()
                with patch('lab_python_fp.cm_timer.perf_counter',
                           side_effect=[10.0, 15.5]), \
                     contextlib.redirect_stdout(output):
                    try:
                        with timer():
                            if fail:
                                raise ValueError('expected')
                    except ValueError:
                        self.assertTrue(fail)
                    else:
                        self.assertFalse(fail)
                self.assertEqual(output.getvalue(), 'time: 5.500000\n')

    def test_processing_pipeline(self):
        data = [{'job-name': name} for name in
                ['Программист C#', 'программист c#',
                 'Аналитик', 'программист Java', None]]
        with contextlib.redirect_stdout(io.StringIO()):
            first = f1(data)
            self.assertEqual(first,
                             ['Аналитик', 'Программист C#', 'программист Java'])
            second = f2(first)
            self.assertEqual(len(second), 2)
            third = f3(second)
            self.assertTrue(all(x.endswith(' с опытом Python') for x in third))
            random.seed(42)
            fourth = f4(third)
            for title, line in zip(third, fourth):
                self.assertTrue(line.startswith(title + ', зарплата '))
                self.assertTrue(100000 <= int(line.split()[-2]) <= 200000)
            self.assertEqual(f4(f3(f2(f1([])))), [])

    def test_original_dataset(self):
        data = json.loads((ROOT / 'lab_python_fp/data_light.json')
                          .read_text(encoding='utf-8'))
        self.assertEqual(len(data), 4635)
        with contextlib.redirect_stdout(io.StringIO()):
            jobs = f1(data)
            self.assertEqual(len(jobs), len({x.casefold() for x in jobs}))
            self.assertEqual(jobs, sorted(jobs, key=str.casefold))
            selected = f2(jobs)
            self.assertTrue(selected)
            self.assertTrue(all(x.casefold().startswith('программист')
                                for x in selected))


if __name__ == '__main__':
    unittest.main(verbosity=2)
