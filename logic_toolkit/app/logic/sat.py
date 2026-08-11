from .propositional import parse_formula, Var, Not, Binary

def collect(node):
    if isinstance(node,Var): return {node.name}
    if isinstance(node,Not): return collect(node.child)
    return collect(node.left)|collect(node.right)

def simplify(node, env):
    if isinstance(node,Var): return env.get(node.name, node)
    if isinstance(node,Not):
        c=simplify(node.child,env)
        if isinstance(c,bool): return not c
        return Not(c)
    a=simplify(node.left,env); b=simplify(node.right,env)
    if node.op=='∧':
        if a is False or b is False: return False
        if a is True: return b
        if b is True: return a
    if node.op=='∨':
        if a is True or b is True: return True
        if a is False: return b
        if b is False: return a
    if node.op=='→':
        if a is False or b is True: return True
        if a is True: return b
        if b is False: return Not(a)
    if node.op=='↔':
        if isinstance(a,bool): return b if a else Not(b)
        if isinstance(b,bool): return a if b else Not(a)
    return Binary(node.op,a,b)

def dpll(node, env):
    s=simplify(node,env)
    if isinstance(s,bool): return env if s else None
    vars_=sorted(collect(s)-set(env))
    if not vars_: return env if s.evaluate(env) else None
    v=vars_[0]
    for val in (True,False):
        e=dict(env); e[v]=val
        r=dpll(node,e)
        if r is not None: return r
    return None

def solve(text):
    n=parse_formula(text)
    model=dpll(n,{})
    return model is not None, model
