"""
Library of classification/discrimination diagrams and spider-plot
normalisations, loaded from the bundled diagram_library.json and
spider_library.json files.

This module is Qt/QGIS-free: it holds the safe arithmetic-expression
compiler used by the diagram axes, the chemistry needed to read variables
in any unit (wt% oxide, ppm, ppb, mol/kg), and the JSON loaders. The diagram
classes themselves are built in geochem_dock.py, which owns the layer-field
helpers.
"""

import json
import math
import os
import re
from functools import lru_cache

_HERE = os.path.dirname(os.path.abspath(__file__))
DIAGRAM_LIBRARY_FILE = os.path.join(_HERE, 'diagram_library.json')
SPIDER_LIBRARY_FILE = os.path.join(_HERE, 'spider_library.json')


# =============================================================================
# Safe expression compiler
# =============================================================================
# Diagram axes are defined by small formulas over variable letters, e.g.
# "100*(m+k)/(m+n+c+k)", "LOG(A/B)", "IF(AE=1,O,Z)" or "[A+B]/{C}". They are
# compiled into nested Python closures (never eval'd): + - * / ^, unary -,
# parentheses (), [] and {}, comparisons < > = <= >= <>, and the functions
# IF(cond, a, b) (lazy), LOG (base 10), LN, EXP, SQRT, ABS, MIN, MAX.
# Variable letters are case-insensitive. Any invalid operation (division by
# zero, log of a non-positive number...) yields NaN, which propagates.

_NAN = float('nan')
_TOKEN_RE = re.compile(
    r'\s*(?:(?P<num>(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)'
    r'|(?P<name>[A-Za-z_][A-Za-z_0-9]*)'
    r'|(?P<op><=|>=|<>|!=|[-+*/^(),<>=\[\]{}]))')
_OPEN = {'(': ')', '[': ']', '{': '}'}


class ExpressionError(ValueError):
    pass


def _tokenize(text):
    tokens, pos, text = [], 0, text.strip()
    while pos < len(text):
        m = _TOKEN_RE.match(text, pos)
        if not m or m.end() == pos:
            raise ExpressionError(f"Unexpected character {text[pos]!r} in {text!r}")
        pos = m.end()
        kind = m.lastgroup
        tokens.append((kind, m.group(kind)))
    return tokens


def _safe(fn):
    def wrapped(*args):
        try:
            result = fn(*args)
        except (ZeroDivisionError, ValueError, OverflowError, TypeError):
            return _NAN
        return _NAN if isinstance(result, complex) else result
    return wrapped


_BINARY = {
    '+': lambda a, b: a + b,
    '-': lambda a, b: a - b,
    '*': lambda a, b: a * b,
    '/': _safe(lambda a, b: a / b),
    '^': _safe(lambda a, b: a ** b),
    '<': lambda a, b: 1.0 if a < b else 0.0,
    '>': lambda a, b: 1.0 if a > b else 0.0,
    '=': lambda a, b: 1.0 if a == b else 0.0,
    '<=': lambda a, b: 1.0 if a <= b else 0.0,
    '>=': lambda a, b: 1.0 if a >= b else 0.0,
    '<>': lambda a, b: 1.0 if a != b else 0.0,
    '!=': lambda a, b: 1.0 if a != b else 0.0,
}
_FUNCTIONS = {
    'LOG': (1, _safe(math.log10)), 'LN': (1, _safe(math.log)), 'EXP': (1, _safe(math.exp)),
    'SQRT': (1, _safe(math.sqrt)), 'ABS': (1, abs),
    'MIN': (None, min), 'MAX': (None, max),
}


class _Parser:
    def __init__(self, text):
        self.text = text
        self.tokens = _tokenize(text)
        self.i = 0
        self.names = set()

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)

    def take(self, value=None):
        tok = self.peek()
        if tok[0] is None or (value is not None and tok[1] != value):
            raise ExpressionError(f"Expected {value or 'a value'} in {self.text!r}")
        self.i += 1
        return tok

    def parse(self):
        node = self.comparison()
        if self.i != len(self.tokens):
            raise ExpressionError(f"Unexpected {self.peek()[1]!r} in {self.text!r}")
        return node

    def comparison(self):
        node = self.additive()
        while self.peek()[1] in ('<', '>', '=', '<=', '>=', '<>', '!='):
            node = self._binary(self.take()[1], node, self.additive())
        return node

    def additive(self):
        node = self.term()
        while self.peek()[1] in ('+', '-'):
            node = self._binary(self.take()[1], node, self.term())
        return node

    def term(self):
        node = self.unary()
        while self.peek()[1] in ('*', '/'):
            node = self._binary(self.take()[1], node, self.unary())
        return node

    def unary(self):
        if self.peek()[1] in ('-', '+'):
            sign = self.take()[1]
            operand = self.unary()
            return operand if sign == '+' else (lambda env, f=operand: -f(env))
        return self.power()

    def power(self):
        base = self.primary()
        if self.peek()[1] == '^':
            self.take()
            return self._binary('^', base, self.unary())
        return base

    def primary(self):
        kind, value = self.take()
        if kind == 'num':
            number = float(value)
            return lambda env: number
        if kind == 'op' and value in _OPEN:
            node = self.comparison()
            self.take(_OPEN[value])
            return node
        if kind == 'name':
            if self.peek()[1] == '(':
                return self.call(value.upper())
            key = value.upper()
            self.names.add(key)
            return lambda env: env[key]
        raise ExpressionError(f"Unexpected {value!r} in {self.text!r}")

    def call(self, name):
        self.take('(')
        args = [self.comparison()]
        while self.peek()[1] == ',':
            self.take()
            args.append(self.comparison())
        self.take(')')
        if name == 'IF':
            if len(args) != 3:
                raise ExpressionError(f"IF needs 3 arguments in {self.text!r}")
            cond, yes, no = args
            return lambda env: yes(env) if cond(env) else no(env)
        if name not in _FUNCTIONS:
            raise ExpressionError(f"Unknown function {name} in {self.text!r}")
        arity, fn = _FUNCTIONS[name]
        if arity is not None and len(args) != arity:
            raise ExpressionError(f"{name} needs {arity} argument(s) in {self.text!r}")
        return lambda env: fn(*(a(env) for a in args))

    @staticmethod
    def _binary(op, left, right):
        fn = _BINARY[op]
        return lambda env: fn(left(env), right(env))


@lru_cache(maxsize=None)
def compile_expression(text):
    """Compile `text` into (function(env) -> float, frozenset of the
    upper-cased variable names it reads). `env` maps upper-cased names to
    floats (NaN for missing values)."""
    parser = _Parser(text)
    fn = parser.parse()
    return fn, frozenset(parser.names)


# =============================================================================
# Chemistry: molar masses and oxide formulae
# =============================================================================

ATOMIC_MASS = {
    'H': 1.008, 'Li': 6.94, 'Be': 9.012, 'B': 10.81, 'C': 12.011, 'N': 14.007,
    'O': 15.999, 'F': 18.998, 'Na': 22.990, 'Mg': 24.305, 'Al': 26.982,
    'Si': 28.085, 'P': 30.974, 'S': 32.06, 'Cl': 35.45, 'K': 39.098,
    'Ca': 40.078, 'Sc': 44.956, 'Ti': 47.867, 'V': 50.942, 'Cr': 51.996,
    'Mn': 54.938, 'Fe': 55.845, 'Co': 58.933, 'Ni': 58.693, 'Cu': 63.546,
    'Zn': 65.38, 'Ga': 69.723, 'Ge': 72.630, 'As': 74.922, 'Se': 78.971,
    'Br': 79.904, 'Rb': 85.468, 'Sr': 87.62, 'Y': 88.906, 'Zr': 91.224,
    'Nb': 92.906, 'Mo': 95.95, 'Ru': 101.07, 'Rh': 102.906, 'Pd': 106.42,
    'Ag': 107.868, 'Cd': 112.414, 'In': 114.818, 'Sn': 118.710, 'Sb': 121.760,
    'Te': 127.60, 'I': 126.904, 'Cs': 132.905, 'Ba': 137.327, 'La': 138.905,
    'Ce': 140.116, 'Pr': 140.908, 'Nd': 144.242, 'Sm': 150.36, 'Eu': 151.964,
    'Gd': 157.25, 'Tb': 158.925, 'Dy': 162.500, 'Ho': 164.930, 'Er': 167.259,
    'Tm': 168.934, 'Yb': 173.045, 'Lu': 174.967, 'Hf': 178.49, 'Ta': 180.948,
    'W': 183.84, 'Re': 186.207, 'Os': 190.23, 'Ir': 192.217, 'Pt': 195.084,
    'Au': 196.967, 'Hg': 200.592, 'Tl': 204.38, 'Pb': 207.2, 'Bi': 208.980,
    'Th': 232.038, 'U': 238.029,
}

# Element -> the oxide it is most often reported as, for elements the main
# plugin tables don't already cover (used when only the oxide is measured).
EXTRA_ELEMENT_OXIDES = {
    'Ba': 'BaO', 'Sr': 'SrO', 'Zr': 'ZrO2', 'V': 'V2O5', 'Rb': 'Rb2O',
    'Cs': 'Cs2O', 'Li': 'Li2O', 'C': 'CO2', 'S': 'SO3', 'Zn': 'ZnO',
    'Cu': 'CuO', 'Co': 'CoO', 'Pb': 'PbO', 'Nb': 'Nb2O5', 'Hf': 'HfO2',
    'Ta': 'Ta2O5', 'Th': 'ThO2', 'U': 'U3O8', 'Y': 'Y2O3', 'W': 'WO3',
}

_OXIDE_RE = re.compile(r'^([A-Z][a-z]?)(\d*)O(\d*)$')


def parse_oxide(formula):
    """'Al2O3' -> ('Al', 2, 3); None if `formula` isn't a simple oxide of a
    known element."""
    m = _OXIDE_RE.match(formula)
    if not m or m.group(1) not in ATOMIC_MASS or m.group(1) == 'O':
        return None
    return m.group(1), int(m.group(2) or 1), int(m.group(3) or 1)


def oxide_element_fraction(formula):
    """Mass fraction of the element in an oxide (e.g. 0.5995 for TiO2)."""
    element, n_el, n_o = parse_oxide(formula)
    mass = n_el * ATOMIC_MASS[element]
    return mass / (mass + n_o * ATOMIC_MASS['O'])


# =============================================================================
# Library loaders
# =============================================================================

@lru_cache(maxsize=None)
def load_diagram_library():
    """List of diagram records (see the README's "Diagram library")."""
    try:
        with open(DIAGRAM_LIBRARY_FILE, encoding='utf-8') as f:
            return json.load(f)['diagrams']
    except (OSError, ValueError, KeyError):
        return []


@lru_cache(maxsize=None)
def load_spider_library():
    """List of spider normalisation records: {'group', 'name', 'reference',
    'comments', 'order': [element...], 'values': {element: ppm}}."""
    try:
        with open(SPIDER_LIBRARY_FILE, encoding='utf-8') as f:
            return json.load(f)['normalisations']
    except (OSError, ValueError, KeyError):
        return []
