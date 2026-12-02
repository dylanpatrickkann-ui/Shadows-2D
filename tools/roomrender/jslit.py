"""Read small JavaScript object/array literals from the engine code (keys may be bare, strings single-quoted)."""
import json
import re


def balanced(src, start):
    """Return the literal that opens at src[start] ('{' or '['), honouring strings and comments."""
    pairs = {'{': '}', '[': ']', '(': ')'}
    stack, i, n = [], start, len(src)
    while i < n:
        ch = src[i]
        if ch in '\'"`':
            q = ch
            i += 1
            while i < n and src[i] != q:
                i += 2 if src[i] == '\\' else 1
        elif src.startswith('//', i):
            i = src.index('\n', i) - 1 if '\n' in src[i:] else n
        elif src.startswith('/*', i):
            i = src.index('*/', i) + 1
        elif ch in pairs:
            stack.append(pairs[ch])
        elif stack and ch == stack[-1]:
            stack.pop()
            if not stack:
                return src[start:i + 1]
        i += 1
    raise ValueError('unbalanced literal at %d' % start)


_TOKEN = re.compile(r"""\s+|//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[A-Za-z_$][\w$]*|-?\d+\.?\d*(?:e-?\d+)?|-?\.\d+|.""", re.S)


def parse(text):
    """Convert a JS literal to Python. Supports bare keys, single quotes, comments, trailing commas, true/false/null."""
    out = []
    for m in _TOKEN.finditer(text):
        tok = m.group(0)
        if tok.isspace() or tok.startswith('//') or tok.startswith('/*'):
            continue
        if tok.startswith("'"):
            body = tok[1:-1].replace('\\\'', "'").replace('"', '\\"')
            tok = '"' + body + '"'
        elif re.match(r'[A-Za-z_$]', tok) and tok not in ('true', 'false', 'null'):
            if tok == 'undefined':
                tok = 'null'
            else:
                tok = '"' + tok + '"'
        elif tok.startswith('.') or tok.startswith('-.'):
            tok = tok.replace('.', '0.', 1)
        out.append(tok)
    s = ''.join(out)
    s = re.sub(r',(\s*[}\]])', r'\1', s)
    return json.loads(s)


def const(src, name):
    """Value of `const NAME=<literal>` (first occurrence)."""
    m = re.search(r'\bconst ' + re.escape(name) + r'\s*=\s*', src)
    if not m:
        raise KeyError(name)
    return parse(balanced(src, m.end()))
