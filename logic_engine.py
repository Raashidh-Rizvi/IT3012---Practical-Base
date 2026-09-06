# logic_engine.py
"""
IT3012: Intelligent Agents - Practical 05
Knowledge Base (KB) and Forward Chaining Inference Engine Architecture.
"""

class KnowledgeBase:
    """
    A propositional logic Knowledge Base that stores facts and Horn clause rules,
    and applies a data-driven Forward Chaining algorithm with Modus Ponens inference.
    """

    def __init__(self):
        # Set to store unique string facts (e.g., "TargetVisible")
        self.facts = set()
        # List to store rules as tuples: ([list_of_premises], "conclusion_string")
        self.rules = []

    def tell_fact(self, fact_string: str) -> None:
        """Adds a fact string to the facts set."""
        self.facts.add(fact_string)

    def tell_rule(self, premise_list: list, conclusion_string: str) -> None:
        """Appends a rule tuple (premise_list, conclusion_string) to rules."""
        self.rules.append((list(premise_list), conclusion_string))

    def clear_facts(self) -> None:
        """Clears all facts from the facts set."""
        self.facts.clear()

    def forward_chain(self) -> None:
        """
        Data-driven Forward Chaining algorithm.
        Repeatedly applies Modus Ponens across Horn clauses until a full pass
        results in no new facts being deduced (fixed-point reached).
        """
        new_facts_added = True

        while new_facts_added:
            new_facts_added = False

            for premises, conclusion in self.rules:
                if conclusion not in self.facts:
                    # Modus Ponens Check: If all premises are satisfied in facts
                    if all(premise in self.facts for premise in premises):
                        self.facts.add(conclusion)
                        new_facts_added = True
