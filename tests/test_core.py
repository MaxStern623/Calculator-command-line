import pytest
import ast

from calculator.core import evaluate


@pytest.mark.parametrize(
    "expr,expected",
    [
        ("1 + 2", 3),
        ("2 * (3 + 4)", 14),
        ("10 / 4", 10 / 4),
        ("0", 0),
        ("3.5 + 2.5", 6.0),
    ],
)
def test_supported_expressions(expr, expected):
    assert evaluate(expr) == expected


def test_unary_and_invalid_power():
    assert evaluate("-3") == -3
    with pytest.raises(ValueError):
        evaluate("2 ** 3")


def test_invalid_syntax_and_unsupported_nodes():
    with pytest.raises(ValueError):
        evaluate("import os")
    with pytest.raises(ValueError):
        evaluate("__import__('os')")


def test_division_by_zero_raises_zero_division():
    # division by zero during evaluation raises ZeroDivisionError
    with pytest.raises(ZeroDivisionError):
        evaluate("1/0")


def test_constant_and_num_nodes():
    # plain numeric constant
    assert evaluate('42') == 42


def test_unsupported_node_types():
    # list literal is not supported
    with pytest.raises(ValueError):
        evaluate('[1,2,3]')


def test_unsupported_constant_type():
    # strings are not supported constants
    with pytest.raises(ValueError):
        evaluate("'hello'")


def test_ast_num_branch(monkeypatch):
    # force ast.parse to return an ast.Num node to hit legacy branch
    import types
    import calculator.core as coremod

    fake = types.SimpleNamespace()
    fake.body = ast.Num(n=7)

    # replace the ast object on the core module temporarily
    # patch the parse function on the ast module used by core so ast.Num still exists
    monkeypatch.setattr(coremod.ast, 'parse', lambda expr, mode: fake)
    assert evaluate('ignored') == 7


def test_unsupported_unary_operator():
    # bitwise invert is not supported as unary operator
    with pytest.raises(ValueError):
        evaluate('~3')


def test_expr_wrapper_constant_branch(monkeypatch):
    # make ast.parse return an ast.Expr whose .value is an ast.Constant
    import types
    import calculator.core as coremod

    fake = types.SimpleNamespace()
    fake.body = ast.Expr(value=ast.Constant(value=9))

    monkeypatch.setattr(coremod.ast, 'parse', lambda expr, mode: fake)
    assert evaluate('ignored') == 9


def test_constant_direct_branch(monkeypatch):
    # ensure the ast.Constant direct branch returns value
    import types
    import calculator.core as coremod

    fake = types.SimpleNamespace()
    fake.body = ast.Constant(value=123)
    monkeypatch.setattr(coremod.ast, 'parse', lambda expr, mode: fake)
    assert evaluate('ignored') == 123


def test_constant_branch_via_parse(monkeypatch):
    # Another explicit test to call the constant branch by replacing parse
    import types
    import calculator.core as coremod

    fake = types.SimpleNamespace()
    fake.body = ast.Constant(value=999)
    monkeypatch.setattr(coremod.ast, 'parse', lambda expr, mode: fake)
    assert evaluate('anything') == 999


def test_constant_value_helper():
    import calculator.core as coremod
    assert coremod._constant_value(ast.Constant(value=7)) == 7
    assert coremod._constant_value(ast.Num(n=8)) == 8
    with pytest.raises(ValueError):
        coremod._constant_value(ast.Constant(value='x'))
    with pytest.raises(TypeError):
        coremod._constant_value(ast.BinOp())


def test_constant_value_helper_reload():
    import importlib
    import calculator.core as coremod
    importlib.reload(coremod)
    assert coremod._constant_value(ast.Constant(value=555)) == 555


def test_constant_value_from_real_ast():
    import calculator.core as coremod
    node = ast.parse('123', mode='eval').body
    assert isinstance(node, ast.Constant)
    assert coremod._constant_value(node) == 123


def test_constant_value_with_n_attribute():
    import calculator.core as coremod
    import types
    obj = types.SimpleNamespace(n=77)
    assert coremod._constant_value(obj) == 77


def test_constant_value_with_value_attribute_only():
    import calculator.core as coremod
    import types
    # object with only 'value' attribute and no 'n' attribute
    class OnlyValue:
        def __init__(self, v):
            self.value = v

    obj = OnlyValue(88)
    assert coremod._constant_value(obj) == 88
