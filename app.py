"""Computer Fault Diagnosis Expert System - window interface.

Run with:  python app.py
"""
import tkinter as tk
from tkinter import ttk

from inference import Engine
from knowledge_base import DIAGNOSES, RULES, SYMPTOMS

EXAMPLE = {"powers_on": True, "hot": True, "fan_noisy": True, "shuts_down": True}
CHOICES = (("Yes", "yes"), ("No", "no"), ("Don't know", "?"))


class QuestionDialog(tk.Toplevel):
    """Modal Yes / No / Don't know question used by backward chaining."""

    def __init__(self, parent, question):
        super().__init__(parent)
        self.title("Question")
        self.resizable(False, False)
        self.answer = None
        ttk.Label(self, text=question, wraplength=360, padding=16).pack()
        row = ttk.Frame(self, padding=(16, 0, 16, 16))
        row.pack()
        for text, value in (("Yes", True), ("No", False), ("Don't know", None)):
            ttk.Button(row, text=text,
                       command=lambda v=value: self.finish(v)).pack(side="left", padx=4)
        self.transient(parent)
        self.wait_visibility()
        self.grab_set()
        self.wait_window()

    def finish(self, value):
        self.answer = value
        self.destroy()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Computer Fault Diagnosis Expert System")
        self.geometry("820x680")
        self.engine = Engine(RULES, SYMPTOMS)
        self.answers = {name: tk.StringVar(value="?") for name in SYMPTOMS}
        self._build()

    def _build(self):
        ttk.Label(self, text="Answer what you can, then press Diagnose.",
                  padding=8).pack(anchor="w")
        tabs = ttk.Notebook(self)
        tabs.pack(fill="x", padx=8)
        pages = {}
        for name, (category, question) in SYMPTOMS.items():
            if category not in pages:
                pages[category] = ttk.Frame(tabs, padding=10)
                tabs.add(pages[category], text=category)
            page = pages[category]
            row = page.grid_size()[1]
            ttk.Label(page, text=question).grid(row=row, column=0, sticky="w", pady=3)
            for col, (text, value) in enumerate(CHOICES, start=1):
                ttk.Radiobutton(page, text=text, value=value,
                                variable=self.answers[name]).grid(row=row, column=col, padx=6)
            page.columnconfigure(0, weight=1)

        bar = ttk.Frame(self, padding=8)
        bar.pack(fill="x")
        ttk.Button(bar, text="Diagnose (forward chaining)",
                   command=self.diagnose).pack(side="left")
        ttk.Button(bar, text="Load example", command=self.load_example).pack(side="left", padx=6)
        ttk.Button(bar, text="Reset", command=self.reset).pack(side="left")

        check = ttk.Frame(self, padding=(8, 0, 8, 8))
        check.pack(fill="x")
        ttk.Label(check, text="Or check one suspected fault:").pack(side="left")
        self.titles = {title: atom for atom, (title, _) in DIAGNOSES.items()}
        self.goal = tk.StringVar(value=next(iter(self.titles)))
        ttk.Combobox(check, textvariable=self.goal, values=list(self.titles),
                     state="readonly", width=38).pack(side="left", padx=6)
        ttk.Button(check, text="Check (backward chaining)",
                   command=self.check_goal).pack(side="left")

        frame = ttk.Frame(self, padding=8)
        frame.pack(fill="both", expand=True)
        self.output = tk.Text(frame, wrap="word", height=14, state="disabled")
        scroll = ttk.Scrollbar(frame, command=self.output.yview)
        self.output.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.output.pack(side="left", fill="both", expand=True)

    def observed(self):
        return {n: v.get() == "yes" for n, v in self.answers.items() if v.get() != "?"}

    def show(self, lines):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("end", "\n".join(lines))
        self.output.configure(state="disabled")

    def diagnose(self):
        facts, proofs = self.engine.forward_chain(self.observed())
        found = [a for a in proofs if a in DIAGNOSES]
        lines = []
        for atom in found:
            title, advice = DIAGNOSES[atom]
            lines += [f"DIAGNOSIS: {title}", f"Advice: {advice}", "Why:"]
            lines += ["    " + s for s in self.engine.explain(atom, proofs)]
            lines.append("")
        if not found:
            lines.append("No diagnosis can be proved from these answers yet.")
        questions = self.engine.useful_questions(facts)
        if questions:
            lines.append("Answering these may tell us more:")
            lines += [f"  - {SYMPTOMS[q][1]}" for q in questions]
        self.show(lines)

    def check_goal(self):
        atom = self.titles[self.goal.get()]
        observed = self.observed()

        def ask(symptom):
            return QuestionDialog(self, SYMPTOMS[symptom][1]).answer

        proved, proofs = self.engine.backward_chain(atom, observed, ask)
        for name, value in observed.items():
            self.answers[name].set("yes" if value else "no")
        title, advice = DIAGNOSES[atom]
        if proved:
            self.show([f"CONFIRMED: {title}", f"Advice: {advice}", "Why:"]
                      + ["    " + s for s in self.engine.explain(atom, proofs)])
        else:
            self.show([f"NOT PROVED: {title}",
                       "The answers given are not enough to conclude this fault.",
                       "This does not prove that the fault is absent."])

    def reset(self):
        for var in self.answers.values():
            var.set("?")
        self.show([])

    def load_example(self):
        self.reset()
        for name, value in EXAMPLE.items():
            self.answers[name].set("yes" if value else "no")
        self.diagnose()


if __name__ == "__main__":
    App().mainloop()
