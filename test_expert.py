"""Tests. Run with:  python -m unittest -v"""
import unittest

from inference import Engine
from knowledge_base import DIAGNOSES, RULES, SYMPTOMS

engine = Engine(RULES, SYMPTOMS)


def diagnoses(observed):
    _, proofs = engine.forward_chain(observed)
    return {a for a in proofs if a in DIAGNOSES}


class KnowledgeBaseTests(unittest.TestCase):
    def test_every_condition_is_known(self):
        known = set(SYMPTOMS) | {r["then"] for r in RULES}
        for r in RULES:
            for atom, _ in r["if"]:
                self.assertIn(atom, known, r["name"])

    def test_every_diagnosis_is_reachable(self):
        for atom in DIAGNOSES:
            needed = {}

            def collect(goal):
                r = next(r for r in RULES if r["then"] == goal)
                for a, v in r["if"]:
                    if a in SYMPTOMS:
                        needed[a] = v
                    else:
                        collect(a)

            collect(atom)
            self.assertIn(atom, diagnoses(needed), atom)

    def test_rule_names_are_unique(self):
        self.assertEqual(len({r["name"] for r in RULES}), len(RULES))


class InferenceTests(unittest.TestCase):
    def test_nothing_known_means_no_diagnosis(self):
        self.assertEqual(diagnoses({}), set())

    def test_chained_rules(self):
        self.assertEqual(diagnoses({"hot": True, "fan_noisy": True, "shuts_down": True}),
                         {"cooling_fault", "overheating"})

    def test_desktop_power_supply(self):
        self.assertEqual(diagnoses({"powers_on": False, "outlet_works": True,
                                    "is_laptop": False}), {"psu_fault"})

    def test_backward_asks_only_relevant_questions(self):
        answers = {"no_internet": True, "others_online": True, "ip_self_assigned": True}
        asked = []

        def ask(symptom):
            asked.append(symptom)
            return answers[symptom]

        proved, _ = engine.backward_chain("dhcp_fault", {}, ask)
        self.assertTrue(proved)
        self.assertEqual(asked, list(answers))

    def test_dont_know_is_not_no(self):
        proved, _ = engine.backward_chain("psu_fault", {}, lambda s: None)
        self.assertFalse(proved)

    def test_forward_and_backward_agree(self):
        observed = {s: True for s in SYMPTOMS}
        proved_forward = diagnoses(observed)
        for atom in DIAGNOSES:
            proved, _ = engine.backward_chain(atom, dict(observed), lambda s: None)
            self.assertEqual(proved, atom in proved_forward, atom)


if __name__ == "__main__":
    unittest.main()
