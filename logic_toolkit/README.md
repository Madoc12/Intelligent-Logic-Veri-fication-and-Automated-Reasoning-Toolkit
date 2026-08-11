# LogicLab — Intelligent Logic Verification and Automated Reasoning Toolkit

A Flask web implementation of the CE 474 Group Project 2 requirements.

## Implemented modules
1. Truth Table Generator — custom tokenizer/parser and exhaustive valuation.
2. Logical Equivalence Checker — evaluates both formulas over all interpretations.
3. CNF Converter — canonical CNF generated from false truth-table rows.
4. Resolution Theorem Prover — converts formulas to clauses and performs resolution to test entailment.
5. SAT Solver — custom DPLL-style backtracking solver with formula simplification.
6. Predicate Logic Translator — rule-based translator for the simple English patterns specified in the brief.
7. Proof Assistant — direct truth-functional proof, contradiction via resolution, and contrapositive verification.
8. Visual Interface — responsive Flask/Jinja interface with syntax guidance, validation/error display, explanations and persistent history.

## Run

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000

## Supported propositional syntax
- NOT: `!P`, `~P`, `¬P`
- AND: `P & Q`, `P ∧ Q`
- OR: `P | Q`, `P ∨ Q`
- Implication: `P -> Q`, `P → Q`
- Equivalence: `P <-> Q`, `P ↔ Q`
- Parentheses: `(P -> Q) & R`

## Project architecture
Browser → Flask routes → parser → internal AST → reasoning engine → JSON result → UI.

The SQLite database stores recent module executions in `logic_toolkit.db`.

## Notes for demonstration
The brief asks the live demonstration to show at least three modules, including a propositional task, an automated reasoning task, and an interface interaction. A strong demo sequence is:
1. Generate a truth table for `(P -> Q) & (Q -> R)`.
2. Use Resolution with premises `P -> Q`, `Q -> R`, `P` and conclusion `R`.
3. Run the SAT solver on `(P | Q) & (!P | R)`.
4. Show the Predicate Translator and the saved History page.
