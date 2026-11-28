"""Avaliador seguro de expressões aritméticas (sem usar eval direto)."""
import ast
import operator

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("expoente muito grande")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("expressão inválida")


def calcular(expr: str) -> str:
    """Retorna 'RESULT <valor>' ou 'ERRO <motivo>'."""
    try:
        valor = _eval(ast.parse(expr.strip(), mode="eval"))
        if isinstance(valor, float) and valor.is_integer():
            valor = int(valor)
        return f"RESULT {valor}"
    except ZeroDivisionError:
        return "ERRO divisao por zero"
    except (ValueError, SyntaxError, OverflowError, TypeError) as exc:
        return f"ERRO {exc}"


def processar(linha: str) -> str:
    """Interpreta uma requisição 'CALC <expr>' e devolve a resposta."""
    linha = linha.strip()
    if linha.upper().startswith("CALC "):
        return calcular(linha[5:])
    return "ERRO comando desconhecido (use: CALC <expressao>)"
