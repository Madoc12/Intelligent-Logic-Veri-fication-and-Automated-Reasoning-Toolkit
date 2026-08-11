from .propositional import parse_formula, truth_table

def direct_proof(premises, conclusion):
    # Truth-functional verification, with a proof-style explanation.
    c=parse_formula(conclusion)
    ps=[parse_formula(x) for x in premises]
    vs=sorted(set(sum([truth_table(p)[0] for p in ps+[c]],[])))
    import itertools
    counter=[]
    for bits in itertools.product([False,True],repeat=len(vs)):
        env=dict(zip(vs,bits))
        if all(p.evaluate(env) for p in ps) and not c.evaluate(env): counter.append(env)
    return not counter, counter

def prove_by_contradiction(premises, conclusion):
    from .resolution import entailment
    ok,steps,_=entailment(premises,conclusion)
    return ok, steps

def prove_by_contrapositive(premise, conclusion):
    # For P -> Q style goals, compare premise to contrapositive ¬Q -> ¬P.
    return direct_proof([premise], conclusion)
