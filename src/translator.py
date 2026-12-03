"""Translate variant 9 configuration documents into JSON."""

import json

import pyparsing as pp


def number_json(tokens):
    """Normalize the mantissa to JSON syntax without rounding the number."""
    mantissa, exponent = tokens[0].lower().split("e")
    sign = "-" if mantissa.startswith("-") else ""
    integer, dot, fraction = mantissa.lstrip("+-").partition(".")
    digits = integer.lstrip("0") or "0"
    decimal = "." + fraction if dot and fraction else ""
    return sign + digits + decimal + "e" + exponent


def translate(source):
    """Resolve declarations in order and return one JSON document."""
    constants = {}
    name = pp.Regex(r"[a-zA-Z][_a-zA-Z0-9]*")
    number = pp.Regex(r"[+-]?[0-9]+\.?[0-9]*[eE][+-]?[0-9]+")
    number.set_parse_action(number_json)

    def resolve(text, offset, tokens):
        """Look up a name at its use site."""
        if tokens[0] not in constants:
            raise pp.ParseFatalException(text, offset, "Неизвестная константа")
        return constants[tokens[0]]

    def declare(text, offset, tokens):
        """Store an immutable binding and omit it from the root value."""
        key, value = tokens
        if key in constants:
            raise pp.ParseFatalException(text, offset, "Повторное объявление")
        constants[key] = value
        return []

    drop = pp.Suppress
    reference = drop("^{") + name + drop("}")
    reference.set_parse_action(resolve)
    value = pp.Forward()
    array = drop("(") + pp.Optional(pp.DelimitedList(value)) + drop(")")
    array.set_parse_action(lambda tokens: "[" + ", ".join(tokens) + "]")
    value <<= number | reference | array
    binding = drop(pp.Keyword("set")) + name + drop("=") + value
    binding.set_parse_action(declare)
    grammar = pp.ZeroOrMore(binding) + pp.Optional(value) + pp.StringEnd()
    grammar.ignore(pp.Regex(r"REM\b[^\n]*"))
    grammar.ignore(pp.Regex(r"#\[(?s:.*?)\]#"))
    result = grammar.parse_string(source)
    if result:
        return result[0]
    fields = (json.dumps(k) + ": " + v for k, v in constants.items())
    return "{" + ", ".join(fields) + "}"
