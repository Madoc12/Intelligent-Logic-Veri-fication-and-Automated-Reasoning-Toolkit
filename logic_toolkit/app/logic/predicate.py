import re

PATTERNS=[
 (re.compile(r'^every (.+?) (?:passed|passes) (.+)$',re.I), lambda m: f'∀x ({pred(m.group(1))}(x) → Passed(x, {const(m.group(2))}))'),
 (re.compile(r'^all (.+?) are (.+)$',re.I), lambda m: f'∀x ({pred(m.group(1))}(x) → {pred(m.group(2))}(x))'),
 (re.compile(r'^some (.+?) are (.+)$',re.I), lambda m: f'∃x ({pred(m.group(1))}(x) ∧ {pred(m.group(2))}(x))'),
 (re.compile(r'^no (.+?) are (.+)$',re.I), lambda m: f'∀x ({pred(m.group(1))}(x) → ¬{pred(m.group(2))}(x))'),
 (re.compile(r'^every (.+?) (?:likes|liked) (.+)$',re.I), lambda m: f'∀x ({pred(m.group(1))}(x) → Likes(x, {const(m.group(2))}))'),
]

def pred(s): return re.sub(r'[^A-Za-z0-9]','',s.title().replace(' ','_'))
def const(s):
    s=s.strip().rstrip('.')
    return re.sub(r'[^A-Za-z0-9_]','',s.title().replace(' ', '_'))

def translate(text):
    clean=text.strip().rstrip('.')
    for rx,fn in PATTERNS:
        m=rx.match(clean)
        if m: return fn(m)
    # Common simple named-object relation: "John likes Mary"
    m=re.match(r'^([A-Za-z]+)\s+(likes|loves|knows|helps|sees)\s+([A-Za-z]+)$',clean,re.I)
    if m: return f'{m.group(2).title()}({m.group(1).title()}, {m.group(3).title()})'
    return 'Unable to translate automatically. Supported patterns include: Every X passed Y; All X are Y; Some X are Y; No X are Y; and simple binary relations such as John likes Mary.'
