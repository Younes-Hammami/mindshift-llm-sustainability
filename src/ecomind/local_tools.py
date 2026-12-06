"""LOCAL route: deterministic answers computed without any model.
Their energy is NOT measured by the dataset (small, but not zero)."""

from __future__ import annotations

import ast
import operator as op

from .classifier import CONVERT, _strip

_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        if isinstance(node.op, ast.Pow) and abs(_eval(node.right)) > 100:
            raise ValueError("exponent too large")
        value = _OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(value, int) and value.bit_length() > 4096:
            raise ValueError("result too large")
        return value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


def arithmetic(text: str) -> str:
    if len(text) > 500:
        raise ValueError("expression too long")
    expr = _strip(text).replace("×", "*").replace("x", "*").replace("÷", "/").replace("^", "**")
    expr = expr.replace(",", "")
    val = _eval(ast.parse(expr, mode="eval").body)
    return f"{val:g}" if isinstance(val, float) else str(val)


_UNIT = {
    "km": "km",
    "mile": "mi",
    "miles": "mi",
    "kg": "kg",
    "lb": "lb",
    "lbs": "lb",
    "pound": "lb",
    "pounds": "lb",
    "c": "C",
    "°c": "C",
    "celsius": "C",
    "f": "F",
    "°f": "F",
    "fahrenheit": "F",
}
_CONV = {
    ("km", "mi"): lambda v: v / 1.609344,
    ("mi", "km"): lambda v: v * 1.609344,
    ("kg", "lb"): lambda v: v / 0.45359237,
    ("lb", "kg"): lambda v: v * 0.45359237,
    ("C", "F"): lambda v: v * 9 / 5 + 32,
    ("F", "C"): lambda v: (v - 32) * 5 / 9,
}


def convert(text: str) -> str:
    m = CONVERT.fullmatch(text.strip().lower().rstrip(" ?.！!"))
    v, a, b = float(m.group(1)), _UNIT[m.group(2)], _UNIT[m.group(3)]
    if a == b:
        return f"{v:g} {b}"
    return f"{_CONV[(a, b)](v):.4g} {b}"


def solve(task: str, text: str) -> str | None:
    try:
        return (
            arithmetic(text) if task == "arithmetic" else convert(text) if task == "unit_conversion" else None
        )
    except Exception:
        return None  # router falls back to the LLM route
