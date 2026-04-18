import subprocess
import pytest

# Для Windows
INTERPRETER = 'python'
# Для MAC
# INTERPRETER = 'python3' 

def run_script(filename, input_data=None):
    proc = subprocess.run(
        [INTERPRETER, filename],
        input='\n'.join(input_data if input_data else []),
        capture_output=True,
        text=True,
        check=False
    )
    if proc.returncode != 0 or "Error" in proc.stderr:
        raise ValueError(proc.stderr.strip())
    return proc.stdout.strip()

test_data = {
    'python_if_else': [
        ('1', 'Weird'),
        ('4', 'Not Weird'),
        ('3', 'Weird'),
        ('6','Weird'),
        ('22', 'Not Weird')
    ],
    'arithmetic_operators': [
        (['1', '2'], ['3', '-1', '2']),
        (['10', '5'], ['15', '5', '50'])
    ],
'division': [
        (['100', '10'], '10\n10.0'),
        (['1', '10'], '0\n0.1'),
        (['-10', '2'], '-5\n-5.0'),
    ],
    'loops': [
        (['1'], '0'),
        (['0'], ''),
    ],
    'loops_invalid': [
        (),
    ],
    'print_function': [
        (['10'], '12345678910'),
    ],
    'second_score': [
        (['3', '1 1 0'], '0'),
        (['6', '-10 -10 -20 -5 -5 -7'], '-7'),
    ],
'nested_list': [
        (['5', 'Harry', '37.21', 'Berry', '37.21', 'Tina', '37.2', 'Akriti', '41', 'Harsh', '39'], "Berry\nHarry"),
        (['5', 'Harsh', '20', 'Beria', '20', 'Varun', '19', 'Kakunami', '19', 'Vikas', '21'], "Beria\nHarsh"),
        (['4', 'Rachel', '-50', 'Mawer', '-50', 'Sheen', '-50', 'Shaheen', '51'], "Shaheen"),
    ],
    'swap_case': [
        (['Www.MosPolytech.ru'], 'wWW.mOSpOLYTECH.RU'),
        (['Pythonist 2'], 'pYTHONIST 2'),
        (['123!@#'], '123!@#'),
        (['aB'], 'Ab'),
    ],
    'split_and_join': [
        (['this is a string'], 'this-is-a-string'),
        (['hello'], 'hello'),
        (['  leading trailing  '], '--leading-trailing--'),
    ],
    'anagram': [
        (['listen', 'silent'], 'YES'),
        (['hello', 'world'], 'NO'),
        (['aabb', 'abab'], 'YES'),
        (['abc', 'abcd'], 'NO'),
        (['a', 'a'], 'YES'),
    ],
    'is_leap': [
        (['2000'], 'True'), (['2400'], 'True'), (['1800'], 'False'),
        (['1900'], 'False'), (['2016'], 'True'), (['2100'], 'False'),
        (['2024'], 'True'), (['2025'], 'False'), (['2026'], 'False'),
    ],
    'happiness': [
        (['3 2', '1 5 3', '3 1', '5 7'], '1'),
        (['2 2', '1 2', '1 2', '3 4'], '2'),
        (['2 2', '1 2', '3 4', '1 2'], '-2'),
        (['5 1', '1 2 3 4 5', '1', '2'], '0'),
    ],
    'metro': [
        (['3', '10 20', '15 25', '20 30', '20'], '3'),
        (['3', '10 20', '15 25', '20 30', '9'], '0'),
        (['3', '10 20', '15 25', '20 30', '31'], '0'),
        (['2', '0 10', '15 30', '29'],'1'),
        (['1', '0 100', '50'], '1'),
    ],
    'minion_game': [
        (['BANANA'], 'Стюарт 12'),
        (['APPLE'], 'Стюарт 9'),
        (['AEIOU'], 'Кевин 15'),
        (['B'], 'Стюарт 1'),
    ],
    'matrix_mult': [
        (['2', '1 2', '3 4', '5 6', '7 8'], "19 22\n43 50"),
        (['1', '5', '10'], "50"),
        (['2', '0 0', '0 0', '1 2', '3 4'], "0 0\n0 0"),
    ],
    'pirate_ship': [
        (['10 2', 'Gold 5 100', 'Silver 10 50'], "Gold 5.00 100.00\nSilver 5.00 25.00"),
        (['5 1', 'Iron 10 100'], "Iron 5.00 50.00"),
        (['100 2', 'A 10 10', 'B 10 20'], "B 10.00 20.00\nA 10.00 10.00"),
    ]
}

def test_hello_world():
    assert run_script('hello_world.py') == 'Hello, World!'

@pytest.mark.parametrize("input_data, expected", test_data['python_if_else'])
def test_python_if_else(input_data, expected):
    assert run_script('python_if_else.py', [input_data]) == expected

@pytest.mark.parametrize("input_data, expected", test_data['arithmetic_operators'])
def test_arithmetic_operators(input_data, expected):
    assert run_script('arithmetic_operators.py', input_data).split('\n') == expected
@pytest.mark.parametrize("input_data, expected", test_data['division'])
def test_division_extra(input_data, expected):
    assert run_script('division.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['loops'])
def test_loops_extra(input_data, expected):
    assert run_script('loops.py', input_data) == expected
@pytest.mark.parametrize("input_data", test_data['loops_invalid'])
def test_loops_invalid(input_data):
    with pytest.raises(ValueError):
        run_script('loops.py', input_data)

@pytest.mark.parametrize("input_data, expected", test_data['print_function'])
def test_print_function_extra(input_data, expected):
    assert run_script('print_function.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['second_score'])
def test_second_score_extra(input_data, expected):
    assert run_script('second_score.py', input_data) == expected
@pytest.mark.parametrize("input_data, expected", test_data['nested_list'])
def test_nested_list(input_data, expected):
    assert run_script('nested_list.py', input_data) == expected

def test_lists():
    input_data = ['12', 'insert 0 5', 'insert 1 10', 'insert 0 6', 'print', 'remove 6', 'append 9', 'append 1', 'sort', 'print', 'pop', 'reverse', 'print']
    expected = "[6, 5, 10]\n[1, 5, 9, 10]\n[9, 5, 1]"
    assert run_script('lists.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['swap_case'])
def test_swap_case(input_data, expected):
    assert run_script('swap_case.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['split_and_join'])
def test_split_and_join(input_data, expected):
    assert run_script('split_and_join.py', input_data) == expected

def test_max_word():
    with open('example.txt', 'w', encoding='utf-8') as f:
        f.write("Python is great, programming is amazing!")
    res = run_script('max_word.py').split('\n')
    assert "programming" in res

def test_price_sum():
    with open('products.csv', 'w', encoding='utf-8') as f:
        f.write("категория,цена\nвзрослый,100.50\nпенсионер,50.25\nребёнок,20.10\nвзрослый,10.00")
    assert run_script('price_sum.py') == "110.50 50.25 20.10"

@pytest.mark.parametrize("input_data, expected", test_data['anagram'])
def test_anagram(input_data, expected):
    assert run_script('anagram.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['metro'])
def test_metro(input_data, expected):
    assert run_script('metro.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['minion_game'])
def test_minion_game(input_data, expected):
    assert run_script('minion_game.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['is_leap'])
def test_is_leap(input_data, expected):
    assert run_script('is_leap.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['happiness'])
def test_happiness(input_data, expected):
    assert run_script('happiness.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['pirate_ship'])
def test_pirate_ship(input_data, expected):
    assert run_script('pirate_ship.py', input_data) == expected

@pytest.mark.parametrize("input_data, expected", test_data['matrix_mult'])
def test_matrix_mult(input_data, expected):
    assert run_script('matrix_mult.py', input_data) == expected