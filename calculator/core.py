"""Safe expression evaluator for simple arithmetic.

Uses Python's AST to parse and evaluate only a small whitelist of nodes.
"""
import ast
import operator as op

# supported operators
_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
    # Power and modulo intentionally not supported
}


def _constant_value(node):
    """Return numeric value for AST numeric/constant nodes or raise ValueError.

    This unified implementation reads the numeric value from either `n` (old
    AST) or `value` (new AST) and validates it is an int/float.
    """
    # attempt to extract numeric value from known attributes
    if hasattr(node, 'n'):
        val = getattr(node, 'n')
    elif hasattr(node, 'value'):
        val = getattr(node, 'value')
    else:
        raise TypeError('not a constant node')

    if isinstance(val, (int, float)):
        return val
    raise ValueError('unsupported constant type')


def evaluate(expr: str):
    """Evaluate a mathematical expression safely and return the result.

    Raises ValueError for invalid expressions.
    """
    try:
        node = ast.parse(expr, mode="eval").body
    except SyntaxError as e:
        raise ValueError("invalid expression") from e

    def _eval(node):
        # Unwrap expression nodes produced by ast.parse(mode='eval')
        if isinstance(node, ast.Expr):
            node = node.value

        # numeric or constant literal
        if isinstance(node, (ast.Num, ast.Constant)):
            return _constant_value(node)
        if isinstance(node, ast.BinOp):
            left = _eval(node.left)
            right = _eval(node.right)
            op_type = type(node.op)
            if op_type in _OPERATORS:
                return _OPERATORS[op_type](left, right)
            raise ValueError("unsupported binary operator")
        if isinstance(node, ast.UnaryOp):
            operand = _eval(node.operand)
            op_type = type(node.op)
            if op_type in _OPERATORS:
                return _OPERATORS[op_type](operand)
            raise ValueError("unsupported unary operator")
        raise ValueError(f"unsupported expression: {type(node).__name__}")

    return _eval(node)
