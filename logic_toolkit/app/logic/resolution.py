from .propositional import Var, Not, Binary, parse_formula, to_nnf

def literal_from(node):
    if isinstance(node,Var): return (node.name, True)
    if isinstance(node,Not) and isinstance(node.child,Var): return (node.child.name, False)
    raise ValueError('Clause contains a non-literal.')

def clauses_from_nnf(node):
    if isinstance(node, Binary) and node.op=='∧':
        return clauses_from_nnf(node.left) + clauses_from_nnf(node.right)
    def disj(n):
        if isinstance(n,Binary) and n.op=='∨': return disj(n.left)|disj(n.right)
        return {literal_from(n)}
    return [disj(node)]

def formula_to_clauses(text):
    n=to_nnf(parse_formula(text))
    return [frozenset(c) for c in clauses_from_nnf(n)]

def resolve(c1,c2):
    out=set()
    for lit in c1:
        comp=(lit[0],not lit[1])
        if comp in c2:
            r=(c1-{lit}) | (c2-{comp})
            if not any((x[0],not x[1]) in r for x in r): out.add(frozenset(r))
    return out

def resolution_unsat(clauses, max_steps=10000):
    clauses=set(clauses); steps=[]
    if frozenset() in clauses: return True, steps
    while True:
        new=set()
        cs=list(clauses)
        for i in range(len(cs)):
            for j in range(i+1,len(cs)):
                for r in resolve(cs[i],cs[j]):
                    steps.append((cs[i],cs[j],r))
                    if not r: return True, steps
                    new.add(r)
                    if len(steps)>=max_steps: return False, steps
        if new.issubset(clauses): return False, steps
        clauses |= new

def entailment(premises, conclusion):
    # Premises entail conclusion iff premises AND ¬conclusion is unsatisfiable.
    neg='¬(' + conclusion + ')'
    all_clauses=[]
    for p in premises: all_clauses.extend(formula_to_clauses(p))
    all_clauses.extend(formula_to_clauses(neg))
    unsat, steps=resolution_unsat(all_clauses)
    return unsat, steps, all_clauses

def fmt_clause(c):
    if not c: return '□'
    vals=[]
    for name,pos in sorted(c): vals.append(name if pos else '¬'+name)
    return ' ∨ '.join(vals)
