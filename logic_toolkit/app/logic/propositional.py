import itertools
import re
from dataclasses import dataclass

TOKEN_RE = re.compile(r'\s*(<->|->|[()!~¬^&|∨∧→↔]|[A-Za-z][A-Za-z0-9_]*)')

@dataclass(frozen=True)
class Token:
    kind: str
    value: str

class ParseError(ValueError):
    pass

class Node:
    def evaluate(self, env):
        raise NotImplementedError
    def precedence(self):
        return 0
    def pretty(self, parent=0):
        raise NotImplementedError

@dataclass(frozen=True)
class Var(Node):
    name: str
    def evaluate(self, env): return bool(env[self.name])
    def precedence(self): return 6
    def pretty(self, parent=0): return self.name

@dataclass(frozen=True)
class Not(Node):
    child: Node
    def evaluate(self, env): return not self.child.evaluate(env)
    def precedence(self): return 5
    def pretty(self, parent=0):
        s = '¬' + self.child.pretty(self.precedence())
        return f'({s})' if self.precedence() < parent else s

@dataclass(frozen=True)
class Binary(Node):
    op: str
    left: Node
    right: Node
    PRECS = {'∧': 4, '∨': 3, '→': 2, '↔': 1}
    def evaluate(self, env):
        a, b = self.left.evaluate(env), self.right.evaluate(env)
        if self.op == '∧': return a and b
        if self.op == '∨': return a or b
        if self.op == '→': return (not a) or b
        if self.op == '↔': return a == b
        raise ValueError(self.op)
    def precedence(self): return self.PRECS[self.op]
    def pretty(self, parent=0):
        p = self.precedence()
        s = f'{self.left.pretty(p)} {self.op} {self.right.pretty(p + (1 if self.op in ("→", "↔") else 0))}'
        return f'({s})' if p < parent else s

def normalize_operator(s):
    replacements = {
        '¬':'!', '~':'!', '^':'&', '∧':'&', '∨':'|', '→':'->', '↔':'<->',
        '=>':'->', '==>':'->', '<=>':'<->'
    }
    for a,b in replacements.items(): s=s.replace(a,b)
    return s

def tokenize(text):
    text = normalize_operator(text)
    pos=0; tokens=[]
    while pos < len(text):
        m=TOKEN_RE.match(text,pos)
        if not m:
            if text[pos:].strip() == '': break
            raise ParseError(f'Unexpected character near: {text[pos:pos+15]}')
        v=m.group(1); pos=m.end()
        if v in ('!','~','¬'): k='NOT'
        elif v=='(': k='LPAREN'
        elif v==')': k='RPAREN'
        elif v=='&': k='AND'
        elif v=='|': k='OR'
        elif v=='->': k='IMPLIES'
        elif v=='<->': k='IFF'
        else: k='VAR'
        tokens.append(Token(k,v))
    tokens.append(Token('EOF',''))
    return tokens

class Parser:
    def __init__(self,text): self.tokens=tokenize(text); self.i=0
    def cur(self): return self.tokens[self.i]
    def eat(self,k):
        if self.cur().kind != k: raise ParseError(f'Expected {k}, found {self.cur().value or self.cur().kind}')
        t=self.cur(); self.i+=1; return t
    def parse(self):
        if self.cur().kind=='EOF': raise ParseError('Formula cannot be empty.')
        n=self.iff()
        if self.cur().kind!='EOF': raise ParseError(f'Unexpected token: {self.cur().value}')
        return n
    def iff(self):
        n=self.implies()
        while self.cur().kind=='IFF': self.eat('IFF'); n=Binary('↔',n,self.implies())
        return n
    def implies(self):
        n=self.or_()
        if self.cur().kind=='IMPLIES': self.eat('IMPLIES'); n=Binary('→',n,self.implies())
        return n
    def or_(self):
        n=self.and_()
        while self.cur().kind=='OR': self.eat('OR'); n=Binary('∨',n,self.and_())
        return n
    def and_(self):
        n=self.unary()
        while self.cur().kind=='AND': self.eat('AND'); n=Binary('∧',n,self.unary())
        return n
    def unary(self):
        if self.cur().kind=='NOT': self.eat('NOT'); return Not(self.unary())
        if self.cur().kind=='LPAREN': self.eat('LPAREN'); n=self.iff(); self.eat('RPAREN'); return n
        return Var(self.eat('VAR').value)

def parse_formula(text): return Parser(text).parse()

def variables(node):
    out=set()
    def walk(n):
        if isinstance(n,Var): out.add(n.name)
        elif isinstance(n,Not): walk(n.child)
        else: walk(n.left); walk(n.right)
    walk(node); return sorted(out)

def truth_table(node):
    vs=variables(node); rows=[]
    for bits in itertools.product([False,True], repeat=len(vs)):
        env=dict(zip(vs,bits)); rows.append((env,node.evaluate(env)))
    return vs, rows

def equivalent(a,b):
    vs=sorted(set(variables(a)+variables(b)))
    for bits in itertools.product([False,True], repeat=len(vs)):
        env=dict(zip(vs,bits))
        if a.evaluate(env)!=b.evaluate(env): return False, env
    return True, None

def to_cnf(node):
    # Canonical CNF from the false rows; this is always equivalent.
    vs, rows=truth_table(node)
    false_rows=[env for env,val in rows if not val]
    if not false_rows: return '⊤'
    clauses=[]
    for env in false_rows:
        lits=[]
        for v in vs:
            lits.append(v if not env[v] else f'¬{v}')
        clauses.append('(' + ' ∨ '.join(lits) + ')')
    return ' ∧ '.join(clauses)

def to_nnf(node, neg=False):
    if isinstance(node,Var): return Not(node) if neg else node
    if isinstance(node,Not): return to_nnf(node.child, not neg)
    if node.op=='→':
        return to_nnf(Binary('∨', Not(node.left), node.right), neg)
    if node.op=='↔':
        expanded=Binary('∧', Binary('∨',Not(node.left),node.right), Binary('∨',Not(node.right),node.left))
        return to_nnf(expanded, neg)
    if neg:
        op='∨' if node.op=='∧' else '∧'
    else: op=node.op
    return Binary(op,to_nnf(node.left,neg),to_nnf(node.right,neg))
