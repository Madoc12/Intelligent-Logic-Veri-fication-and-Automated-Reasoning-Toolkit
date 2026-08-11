from flask import Blueprint, render_template, request, jsonify
from . import db
from .models import History
from .logic.propositional import parse_formula, truth_table, equivalent, to_cnf
from .logic.resolution import entailment, fmt_clause
from .logic.sat import solve as sat_solve
from .logic.predicate import translate
from .logic.proofs import direct_proof, prove_by_contradiction, prove_by_contrapositive

main=Blueprint('main',__name__)

def save(module,input_text,result):
    db.session.add(History(module=module,input_text=input_text,result_text=result))
    db.session.commit()

@main.get('/')
def index(): return render_template('index.html')

@main.post('/api/truth-table')
def api_truth():
    try:
        text=request.json.get('formula','')
        n=parse_formula(text); vs,rows=truth_table(n)
        data=[{**{v:env[v] for v in vs},'result':value} for env,value in rows]
        save('Truth Table',text,f'{len(rows)} rows generated.')
        return jsonify(ok=True,variables=vs,rows=data,pretty=n.pretty())
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.post('/api/equivalence')
def api_equiv():
    try:
        a=request.json.get('formula1',''); b=request.json.get('formula2','')
        na,nb=parse_formula(a),parse_formula(b); eq,w=equivalent(na,nb)
        result='Equivalent' if eq else 'Not equivalent'
        save('Equivalence',a+'\n'+b,result)
        return jsonify(ok=True,equivalent=eq,witness=w,pretty1=na.pretty(),pretty2=nb.pretty())
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.post('/api/cnf')
def api_cnf():
    try:
        text=request.json.get('formula',''); n=parse_formula(text); cnf=to_cnf(n)
        save('CNF Converter',text,cnf)
        return jsonify(ok=True,original=n.pretty(),cnf=cnf)
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.post('/api/resolution')
def api_resolution():
    try:
        premises=request.json.get('premises',[]); conclusion=request.json.get('conclusion','')
        if isinstance(premises,str): premises=[x.strip() for x in premises.splitlines() if x.strip()]
        valid,steps,clauses=entailment(premises,conclusion)
        formatted=[{'parent1':fmt_clause(a),'parent2':fmt_clause(b),'resolvent':fmt_clause(r)} for a,b,r in steps[:100]]
        result='VALID' if valid else 'INVALID (no contradiction derived)'
        save('Resolution', '\n'.join(premises)+'\n⊢ '+conclusion, result)
        return jsonify(ok=True,valid=valid,status=result,steps=formatted,initial=[fmt_clause(c) for c in clauses])
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.post('/api/sat')
def api_sat():
    try:
        text=request.json.get('formula',''); sat,model=sat_solve(text)
        save('SAT Solver',text,'SAT' if sat else 'UNSAT')
        return jsonify(ok=True,satisfiable=sat,model=model)
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.post('/api/predicate')
def api_pred():
    try:
        text=request.json.get('text',''); result=translate(text)
        save('Predicate Translator',text,result)
        return jsonify(ok=True,result=result)
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.post('/api/proof')
def api_proof():
    try:
        premises=request.json.get('premises',[]); conclusion=request.json.get('conclusion',''); strategy=request.json.get('strategy','direct')
        if isinstance(premises,str): premises=[x.strip() for x in premises.splitlines() if x.strip()]
        if strategy=='contradiction': ok,steps=prove_by_contradiction(premises,conclusion); explanation='Assume the negation of the conclusion; resolution derives the empty clause.'
        elif strategy=='contrapositive' and len(premises)==1: ok,_=prove_by_contrapositive(premises[0],conclusion); steps=[]; explanation='Verify the implication through truth-functional reasoning.'
        else: ok,counter=direct_proof(premises,conclusion); steps=[]; explanation='Check every interpretation in which all premises are true. The conclusion must also be true.'
        save('Proof Assistant','\n'.join(premises)+'\n⊢ '+conclusion, 'PROVED' if ok else 'NOT PROVED')
        return jsonify(ok=True,proved=ok,strategy=strategy,explanation=explanation,steps=[{'parent1':fmt_clause(a),'parent2':fmt_clause(b),'resolvent':fmt_clause(r)} for a,b,r in steps[:100]])
    except Exception as e: return jsonify(ok=False,error=str(e)),400

@main.get('/history')
def history(): return render_template('history.html', items=History.query.order_by(History.created_at.desc()).limit(100).all())
