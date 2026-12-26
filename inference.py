"""Inference engine for Horn-style rules: forward and backward chaining."""


class Engine:
    def __init__(self, rules, symptoms):
        self.rules = rules
        self.symptoms = set(symptoms)

    def forward_chain(self, observed):
        """Derive everything that follows from the observed facts.

        observed: {symptom: True/False}. Unanswered symptoms are left out.
        Returns (facts, proofs), where proofs maps each derived atom to the
        first rule that proved it.
        """
        facts = dict(observed)
        proofs = {}
        changed = True
        while changed:                       # repeat until nothing new appears
            changed = False
            for r in self.rules:
                head = r["then"]
                if head not in facts and all(facts.get(a) == v for a, v in r["if"]):
                    facts[head] = True       # TELL the knowledge base
                    proofs[head] = r
                    changed = True
        return facts, proofs

    def backward_chain(self, goal, observed, ask):
        """Try to prove `goal`, asking questions only when they are needed.

        ask(symptom) returns True, False or None (don't know). Answers are
        stored in `observed`. Returns (proved, proofs).
        """
        proofs, asked = {}, set()

        def prove(atom, value, path):
            if atom in self.symptoms:
                if atom not in observed and atom not in asked:
                    asked.add(atom)
                    answer = ask(atom)
                    if answer is not None:
                        observed[atom] = answer
                return observed.get(atom) == value
            if atom in path:                 # guard against circular rules
                return False
            for r in self.rules:
                if r["then"] == atom and all(
                        prove(a, v, path | {atom}) for a, v in r["if"]):
                    proofs[atom] = r
                    return True
            return False

        return prove(goal, True, frozenset()), proofs

    def explain(self, atom, proofs, depth=0):
        """Return the chain of rules and answers that proved `atom`."""
        r = proofs[atom]
        pad = "    " * depth
        lines = [f"{pad}{atom}  (by rule {r['name']})"]
        for a, v in r["if"]:
            if a in proofs:
                lines += self.explain(a, proofs, depth + 1)
            else:
                lines.append(f"{pad}    {a} = {'yes' if v else 'no'}  (your answer)")
        return lines

    def useful_questions(self, facts):
        """Unanswered symptoms of rules that are already partly satisfied."""
        wanted = []
        for r in self.rules:
            if r["then"] in facts:
                continue
            matched = any(facts.get(a) == v for a, v in r["if"])
            blocked = any(a in facts and facts[a] != v for a, v in r["if"])
            if matched and not blocked:
                wanted += [a for a, _ in r["if"]
                           if a in self.symptoms and a not in facts and a not in wanted]
        return wanted
