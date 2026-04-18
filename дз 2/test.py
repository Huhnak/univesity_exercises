import pytest
import math
from fact import fact_it, fact_rec
from show_employee import show_employee
from sum_and_sub import sum_and_sub
from process_list import process_list, process_list_gen
from my_sum import my_sum
from email_validation import fun as validate_email
from fibonacci import fibonacci, cube
from average_scores import compute_average_scores
from plane_angle import Point, plane_angle
from complex_numbers import Complex
from phone_number import wrapper
from log_decorator import function_logger

test_data = {
    'fact': [
        (0, 1), (1, 1), (2, 2), (3, 6), (4, 24), (5, 120), (6, 720), (7, 5040), (8, 40320), (10, 3628800)
    ],
    'employee': [
        ("Иван", 30000, "Иван: 30000 Р"),
        ("Анна", 50000, "Анна: 50000 Р"),
        ("Сергей", None, "Сергей: 100000 Р"),
        ("", 0, ": 0 Р"),
        ("Test", 1, "Test: 1 Р"),
        ("Stephen", 100, "Stephen: 100 Р"),
        ("", 1, ": 1 Р"),
        ("LongName" * 10, 1000000, f"{'LongName' * 10}: 1000000 Р"),
    ],
    'sum_sub': [
        (10, 5, (15, 5)), (0, 0, (0, 0)), (-1, 1, (0, -2)), (5.5, 2.5, (8.0, 3.0)), (100, 200, (300, -100)), (1e6, 1e6, (2e6, 0))
    ],
    'process': [
        ([], []),
        ([2, 4], [4, 16]),
        ([1, 3], [1, 27]),
        ([0], [0])
    ],
    'process_invalid':[
        (),
    ],
    'my_sum': [
        ((1, 2, 3), 6), ((), 0), ((10.5, 0.5), 11.0), ((-1, -2, 3), 0), ((100,), 100)
    ],
    'emails': [
        ("lara@mospolytech.ru", True),
        ("brian-23@mospolytech.ru", True),
        ("britts_54@mospolytech.ru", True),
        ("wrong@domain.extension", False),
        ("user@web.c", True),
        ("u_s-er@web.com", True),
        ("user@web.123", False),
        ("@website.com", False),
        ("user@.com", False),
        ("user@web.toolong", False),
        ("123.123@test.ru", False),
        ("valid.email@test.co", False),
        ("a@b.cd", True),
    ],
    'fib': [
        (1, [0], [0]),
        (5, [0, 1, 1, 2, 3], [0, 1, 1, 8, 27]),
        (0, [], []),
        (2, [0, 1], [0, 1]),
        (3, [0, 1, 1], [0, 1, 1])
    ],
    'avg_scores': [
        ([(89, 90, 78, 93, 80), (90, 91, 85, 88, 86), (91, 92, 83, 89, 90.5)], (90.0, 91.0, 82.0, 90.0, 85.5)),
        ([(10, 20), (30, 40)], (20.0, 30.0))
    ],
    'avg_scores_invalid': [
        ([(89, 90, 78, 93, 80), (90, 91, 85, 88, 86), (91, 92, 83, 89, 90.5)], (90.0, 91.0, 82.0, 90.0, 85.5)),
        ([(10, 20), (30, 40)], (20.0, 30.0))
    ],
    'angles': [
        (Point(0, 4, 1), Point(0, 1, 1), Point(4, 0, 1), Point(6, 0, 1)),
        (Point(1, 1, 1), Point(1, 2, 1), Point(2, 2, 1), Point(2, 1, 1)),
        (Point(0, 0, 0), Point(1, 0, 0), Point(1, 1, 0), Point(1, 1, 1))
    ],
    'complex': [
        (Complex(2, 1), Complex(5, 6), 7.0, 7.0, -3.0, -5.0, 4.0, 17.0),
        (Complex(10, 5), Complex(5, 0), 15.0, 5.0, 5.0, 5.0, 50.0, 25.0),
        (Complex(4, -3), Complex(3, 4), 7.0, 1.0, 1.0, -7.0, 24.0, 7.0)
    ],
    'complex_mod': [
        (Complex(3, 4), 5.0),
        (Complex(0, 0), 0.0),
        (Complex(-5, -12), 13.0),
    ],
    'phones': [
        (["9195969878"], ["+7 (919) 596-98-78"]),
        (["89875641230"], ["+7 (987) 564-12-30"]),
        (["+79001112233"], ["+7 (900) 111-22-33"]),
    ]
}

@pytest.mark.parametrize("n, expected", test_data['fact'])
def test_fact_functions(n, expected):
    assert fact_it(n) == expected
    assert fact_rec(n) == expected

@pytest.mark.parametrize("name, salary, expected", test_data['employee'])
def test_show_employee(name, salary, expected):
    if salary is None:
        assert show_employee(name) == expected
    else:
        assert show_employee(name, salary) == expected

@pytest.mark.parametrize("a, b, expected", test_data['sum_sub'])
def test_sum_and_sub(a, b, expected):
    assert sum_and_sub(a, b) == expected

@pytest.mark.parametrize("arr, expected", test_data['process'])
def test_process_list(arr, expected):
    assert process_list(arr) == expected
    assert list(process_list_gen(arr)) == expected
@pytest.mark.parametrize("arr", test_data['process_invalid'])
def test_process_list(arr):
    with pytest.raises(ValueError):
        process_list(arr)
@function_logger("log.txt")
@pytest.mark.parametrize("args, expected", test_data['my_sum'])
def test_my_sum(args, expected):
    assert my_sum(*args) == expected

@pytest.mark.parametrize("email, expected", test_data['emails'])
def test_email_validation(email, expected):
    assert validate_email(email) == expected

@pytest.mark.parametrize("n, expected_fib, expected_cubes", test_data['fib'])
@function_logger("test_fibonacci.txt")
def test_fibonacci(n, expected_fib, expected_cubes):
    fibs = fibonacci(n)
    assert fibs == expected_fib
    assert list(map(cube, fibs)) == expected_cubes

def test_average_scores():
    scores = [(89, 90, 78, 93, 80), (90, 91, 85, 88, 86), (91, 92, 83, 89, 90.5)]
    expected = (90.0, 91.0, 82.0, 90.0, 85.5)
    result = compute_average_scores(scores)
    for r, e in zip(result, expected):
        assert pytest.approx(r, 0.1) == e

def test_plane_angle():
    a, b, c, d = Point(0, 4, 1), Point(0, 1, 1), Point(4, 0, 1), Point(6, 0, 1)
    assert (b - a).x == 0
    assert (b - a).y == -3
    assert isinstance(plane_angle(a, b, c, d), float)

@pytest.mark.parametrize("c1, c2, r_add, i_add, r_sub, i_sub, r_mul, i_mul", test_data['complex'])
def test_complex_operations(c1, c2, r_add, i_add, r_sub, i_sub, r_mul, i_mul):
    add_res = c1 + c2
    assert add_res.real == r_add and add_res.imaginary == i_add
    sub_res = c1 - c2
    assert sub_res.real == r_sub and sub_res.imaginary == i_sub
    mul_res = c1 * c2
    assert mul_res.real == r_mul and mul_res.imaginary == i_mul

@pytest.mark.parametrize("input_nums, expected_nums", test_data['phones'])
def test_phone_wrapper(input_nums, expected_nums):
    @wrapper
    def mock_sort(l): return l
    assert mock_sort(input_nums) == expected_nums