# Computer Fault Diagnosis Expert System

A logical agent that diagnoses common computer faults and explains why.

## Run it
1. Install Python 3.8 or newer from python.org (no extra packages needed).
2. In this folder run:  `python app.py`
   (on Linux you may need:  `sudo apt install python3-tk`)
3. Test it:  `python -m unittest -v`

## Files
| File | Role |
|---|---|
| `knowledge_base.py` | Symptoms, 23 IF-THEN rules, 17 diagnoses |
| `inference.py` | Forward chaining, backward chaining, explanations |
| `app.py` | Window interface |
| `test_expert.py` | 9 automated tests |

## Demo for the presentation
1. Press **Load example**: two diagnoses appear, one built on the other.
2. Press **Reset**, choose "No IP address from the router (DHCP)" and press
   **Check (backward chaining)**. Answer Yes, Yes, Yes. Only three questions
   are asked, because only those are relevant to the goal.
3. Add a new rule in `knowledge_base.py` and restart, to show that knowledge
   is separate from reasoning.

This is a teaching project. Its rules are simplified and are not a substitute
for a qualified technician.
