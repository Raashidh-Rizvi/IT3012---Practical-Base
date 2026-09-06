# IT3012: Intelligent Agents — Practical 05 Report
## Knowledge Base (KB) & Forward Chaining Inference Engine Architecture

**Module:** IT3012 - Intelligent Agents  
**Academic Period:** Year 3 · Semester 1 · 2026 Semester 2  
**Faculty:** Faculty of Computing  
**Student/Author:** Raashidh Rizvi  
**Date:** September 2026  
**Status:** Completed & Locked  

---

## Executive Summary
In previous practicals, our search agent (*Drow Ranger*) utilized Breadth-First Search (BFS), Uniform-Cost Search (UCS), and heuristic A* Search to discover shortest physical paths to goals in a grid world. However, those pathfinding algorithms operated under a naive, purely geometric assumption: every non-wall tile was deemed unconditionally safe. 

In **Practical 05**, we bridge the gap between classical heuristic pathfinding and formal epistemic reasoning by designing and deploying:
1. A declarative **Knowledge Base (KB)** storing unique facts (atomic propositions) and Horn clause rules.
2. A data-driven **Forward Chaining Inference Engine** implementing the Generalized Modus Ponens rule.
3. An integrated **A* Pathfinding Search** algorithm that validates both **Reachability** (physical geometry) and **Logical Feasibility** (hazard proof via deduction) before expanding candidate nodes.
4. Comprehensive automated verification test suites guaranteeing mathematical correctness, constraint satisfaction, and multi-hop inference.

---

## 1. System Architecture and Implementation

### 1.1 Knowledge Base (`logic_engine.py`)
The Knowledge Base is implemented as a declarative storage structure that decouples domain knowledge from operational procedures.

```python
class KnowledgeBase:
    def __init__(self):
        self.facts = set()
        self.rules = []

    def tell_fact(self, fact_string: str) -> None:
        self.facts.add(fact_string)

    def tell_rule(self, premise_list: list, conclusion_string: str) -> None:
        self.rules.append((list(premise_list), conclusion_string))

    def clear_facts(self) -> None:
        self.facts.clear()
```

- **`facts` (Set):** Maintains active atomic propositions as unique strings. Set semantics ensure $O(1)$ fact lookup and prevent duplicate assertions.
- **`rules` (List of Tuples):** Stores definite Horn clauses in the canonical form:
  $$\bigwedge_{i=1}^k p_i \implies q$$
  represented in Python as `([premise_1, premise_2, ...], "conclusion")`.
- **`tell_fact` / `tell_rule`:** Declarative API allowing agents or game environments to register knowledge dynamically.
- **`clear_facts`:** Resets current tile percepts before each candidate evaluation cycle while preserving persistent domain rules.

### 1.2 Forward Chaining Engine (`forward_chain`)
The forward chaining engine operates iteratively until reaching a deductive fixpoint:

```python
def forward_chain(self) -> None:
    new_facts_added = True
    while new_facts_added:
        new_facts_added = False
        for premises, conclusion in self.rules:
            if conclusion not in self.facts:
                if all(premise in self.facts for premise in premises):
                    self.facts.add(conclusion)
                    new_facts_added = True
```

- In each pass, the algorithm iterates over all Horn clauses.
- For each rule whose conclusion is not yet known, it verifies whether all premises are subsets of the known fact set (`all(premise in self.facts for premise in premises)`).
- If the premise condition holds, Generalized Modus Ponens applies: the conclusion is added to `facts`, and `new_facts_added` is flagged to trigger another iteration.
- Termination is guaranteed because the universe of propositions is finite and monotonic (facts are only added, never retracted during a chaining cycle).

---

## 2. Integration into the Grid Game and A* Search (`agent.py`)

### 2.1 Domain Safety Rules (Step 3.1)
The domain constraints model tactical decision-making for the Drow Ranger agent:

$$\text{Rule 1: } \text{TargetVisible} \land \text{HasDust} \implies \text{SafeToEngage}$$
$$\text{Rule 2: } \text{SafeToEngage} \land \text{BloodseekerMissing} \implies \text{Retreat}$$

In `SearchAgent.__init__`, these rules are defined declaratively:
```python
self.kb = KnowledgeBase()
self.kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
self.kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')
```

### 2.2 Feasibility Validation in Neighbor Generation (Step 3.2)
In classical A*, node expansion evaluates spatial bounds and physical obstacles:
$$\text{Reachable}(n') \iff 0 \le x' < W \land 0 \le y' < H \land n' \notin \text{Walls}$$

In Practical 05, we introduce the epistemic feasibility criterion:
$$\text{Admissible}(n') \iff \text{Reachable}(n') \land \neg (\text{KB} \cup \text{Percepts}(n') \models \text{Retreat})$$

```python
for action, (dx, dy) in [('Up', (0, 1)), ('Down', (0, -1)), ('Left', (-1, 0)), ('Right', (1, 0))]:
    nx, ny = x + dx, y + dy
    neighbor = (nx, ny)
    if 0 <= nx < w and 0 <= ny < h and neighbor not in walls_set and neighbor not in reached_states:
        # Step 3.2: Consult Knowledge Base before adding neighbor to open list
        self.kb.clear_facts()

        if tile_percepts:
            percept_list = tile_percepts(neighbor) if callable(tile_percepts) else tile_percepts.get(neighbor, [])
            for fact in percept_list:
                self.kb.tell_fact(fact)

        self.kb.forward_chain()

        # If 'Retreat' is deduced, mark tile as Infeasible and skip expansion
        if 'Retreat' in self.kb.facts:
            continue

        g_new = g_cost + 1
        h_new = get_h(neighbor)
        f_new = g_new + h_new
        heapq.heappush(pq, (f_new, g_new, neighbor, path_taken + [action]))
```

When candidate tile $n'$ triggers the derivation of `'Retreat'`, the tile is pruned immediately. Even if $n'$ is completely clear of physical walls, the agent recognizes the fatal tactical threat and searches for an alternate detour or halts if all paths are compromised.

---

## 3. Automated Validation and Test Suite (`test_logic.py`)

All automated test suites were implemented and executed without errors:

| Test Case | Description | Verification Criterion | Result |
| :--- | :--- | :--- | :---: |
| **Test Case 1** | Safe Engagement | Facts: `TargetVisible`, `HasDust`<br>Deduction: `SafeToEngage` $\in$ KB, `Retreat` $\notin$ KB | **PASS** ✅ |
| **Test Case 2** | Unsafe Engagement | Facts: `TargetVisible`, `HasDust`, `BloodseekerMissing`<br>Deduction: Multi-step inference concludes `Retreat` $\in$ KB | **PASS** ✅ |
| **KB API Integrity** | Set uniqueness & clearing | Set deduplication, rule preservation during `clear_facts()` | **PASS** ✅ |
| **Multi-Step Inference** | 4-hop Horn clause chain | $A \implies B, (B \land C) \implies D, D \implies E$; deduce $\{A, B, C, D, E\}$ | **PASS** ✅ |
| **A* Detour Pruning** | Infeasible tile detour | Agent detours around physically open tile (1, 0) when `Retreat` is inferred | **PASS** ✅ |
| **A* Blocked Goal** | Complete hazard encirclement | Returns empty path `[]` when all routes are blocked by logical infeasibility | **PASS** ✅ |
| **A* Regression Suite** | Baseline A* Manhattan/Euclidean | All 6 unit tests in `test_astar.py` continue to pass with 0 regressions | **PASS** ✅ |

---

## 4. Part 5: Theory-to-Implementation Mapping

### Question 1: Reachability vs. Feasibility (Apply)
> **Prompt:** *In Step 3.2, you modified the A\* algorithm's neighbor-generation loop. How does your new code differentiate between checking if a node is "Reachable" (like a wall collision) versus checking if it is "Feasible"? Explain how the Knowledge Base enforces feasibility.*

#### Theoretical Distinction
- **Reachability (Ontological / Spatial State):**  
  A node $s'$ is reachable from state $s$ if there exists a valid physical transition in the environment's kinematic model:
  $$s' \in \text{Transitions}(s, a) \quad \text{such that} \quad s' \in \text{Grid} \land s' \notin \text{Walls}$$
  Reachability answers the question: *"Can the agent's physical body occupy these grid coordinates without violating spatial boundaries or colliding with solid matter?"*

- **Feasibility (Epistemic / Normative State):**  
  A node $s'$ is feasible if occupying that reachable cell complies with the agent's rational goal constraints, safety policies, and threat assessments:
  $$\text{Feasible}(s') \iff \text{Reachable}(s') \land (\text{KB} \cup \text{Percepts}(s') \not\models \text{Hazard})$$
  Feasibility answers the question: *"Is it rational and safe for the agent to move into this cell given its current sensory percepts and operational knowledge?"*

#### Enforcement Mechanism
In our implementation of `astar_search`, the neighbor generation process enforces this separation through a two-stage filter:
1. **Spatial Filter (Lines 187-190):** The agent verifies bounds (`0 <= nx < w and 0 <= ny < h`), obstacle avoidance (`neighbor not in walls_set`), and cycle avoidance (`neighbor not in reached_states`).
2. **Epistemic Filter (Lines 191-206):** For any cell that passes the spatial filter, the agent temporarily injects the cell's perceptual signatures (`tile_percepts`) into `self.kb` via `tell_fact()`, runs `forward_chain()`, and queries whether `Retreat` has been entailed:
   ```python
   if 'Retreat' in self.kb.facts:
       continue
   ```
If `'Retreat'` is entailed, the node is discarded from expansion. Thus, physical reachability is established as a necessary prerequisite, while logical feasibility is the sufficient condition for frontier insertion.

---

### Question 2: Declarative vs. Procedural Paradigms (Analyze)
> **Prompt:** *Why did we build a KnowledgeBase class with a forward_chain() loop instead of simply writing `if 'TargetVisible' in percepts and 'HasDust' in percepts:` directly inside the agent's movement code? What happens to the agent's code complexity if we add 50 new game rules?*

#### Architectural Advantages of the Declarative Paradigm
1. **Separation of Knowledge from Control (The Kowalski Principle):**
   $$\text{Algorithm} = \text{Logic} + \text{Control}$$
   By isolating domain rules into declarative data structures (`self.rules`) and execution logic into an independent inference engine (`forward_chain()`), the agent's pathfinding mechanism remains completely invariant to changes in domain rules.
2. **Order Independence:**
   In procedural programming, the sequence of `if-elif-else` checks matters critically. If a condition depends on an intermediate conclusion, the programmer must manually sort and nest statements in topological order. In our declarative KB, rules can be registered in arbitrary order; forward chaining automatically computes the transitive closure across multiple passes.
3. **Dynamic Reconfigurability:**
   Rules and facts can be added, updated, or communicated by other agents at runtime without compiling or editing the underlying movement algorithms.

#### Scalability Analysis Under 50+ Rules
| Metric | Procedural Paradigm (`if/else` checks) | Declarative Paradigm (`KnowledgeBase`) |
| :--- | :--- | :--- |
| **Code Structure** | Deeply nested, cascading conditional branches | Declarative rule table + invariant $O(1)$ loop |
| **Cyclomatic Complexity $M$** | Explodes exponentially ($M = E - V + 2P \gg 50$) | Constant for search code ($M = O(1)$); search code never changes |
| **Multi-Hop Dependencies** | Requires manual ordering; changes in intermediate rules require rewriting the entire decision tree | Automatic derivation of transitive conclusions across multiple inference sweeps |
| **Maintenance Cost** | $O(N^2)$ to $O(2^N)$ mental overhead due to unexpected state couplings | $O(1)$ per new rule: simply invoke `tell_rule(premises, conclusion)` |
| **Testability** | High coupling; requires testing combinatorial permutations of code branches | Rules and inference engine can be tested independently of the grid engine |

With 50 new rules, procedural code becomes unmaintainable "spaghetti logic" prone to deadlocks and race conditions. In contrast, the declarative KB scales cleanly, maintaining constant algorithmic structure while the inference engine handles arbitrary deductive depth.

---

### Question 3: Modus Ponens & Horn Clauses (Understand)
> **Prompt:** *The rule `['TargetVisible', 'HasDust'] ⇒ 'SafeToEngage'` is formally known as a Horn Clause. Briefly explain how your Python implementation of the forward_chain() while loop acts as a mathematical execution of the Modus Ponens inference rule.*

#### Mathematical Formulation
A **Horn Clause** is a clause (disjunction of literals) with at most one positive literal. A definite Horn clause has exactly one positive literal:
$$\neg p_1 \lor \neg p_2 \lor \dots \lor \neg p_k \lor q \equiv (p_1 \land p_2 \land \dots \land p_k) \implies q$$
where $p_1, \dots, p_k$ are the premises (antecedents) and $q$ is the conclusion (consequent).

The classical inference rule **Modus Ponens** states:
$$\frac{\alpha \implies \beta, \quad \alpha}{\beta}$$

For definite Horn clauses with multiple conjuncts, **Generalized Modus Ponens** states:
$$\frac{p_1, \quad p_2, \quad \dots, \quad p_k, \quad (p_1 \land p_2 \land \dots \land p_k) \implies q}{q}$$

#### Mathematical Execution in Python
Our `forward_chain()` method directly implements the deductive step of Generalized Modus Ponens through the following construct:

```python
for premises, conclusion in self.rules:
    if conclusion not in self.facts:
        if all(premise in self.facts for premise in premises):
            self.facts.add(conclusion)
            new_facts_added = True
```

1. **Premise Conjunction Evaluation ($\bigwedge p_i$):**  
   The expression `all(premise in self.facts for premise in premises)` checks whether the interpretation of the antecedent conjunction evaluates to True in the currently known fact base.
2. **Entailment and Modus Ponens Trigger:**  
   When all premises are satisfied and the consequent is not yet known (`conclusion not in self.facts`), the rule fires:
   $$\text{KB} \models \bigwedge_{i=1}^k p_i \quad \text{and} \quad \left(\bigwedge_{i=1}^k p_i \implies q\right) \in \text{KB} \implies \text{KB} \models q$$
   Executing `self.facts.add(conclusion)` formally augments the model with the entailed truth $q$.
3. **Fixed-Point Iteration (Transitive Closure):**  
   The outer `while new_facts_added:` loop represents fixed-point iteration over the operator $T_{\text{KB}}(S) = S \cup \{ q \mid (P \implies q) \in \text{Rules} \land P \subseteq S \}$.  
   When Rule 1 deduces `SafeToEngage`, that proposition immediately becomes available to satisfy the antecedent of Rule 2 (`SafeToEngage ∧ BloodseekerMissing ⇒ Retreat`) on the subsequent pass. Chaining terminates once no new propositions can be deduced, proving that the resulting fact set is the **least Herbrand model** entailed by the Knowledge Base.

---

## 5. Conclusion and Lab Sign-off
Practical 05 successfully demonstrates the power of integrating logical reasoning with heuristic graph search:
- The Drow Ranger agent does not simply run towards food pellets blindly; it actively proves the safety of every prospective step using its internal Knowledge Base.
- Forward Chaining provides robust, polynomial-time inference that scales cleanly with domain complexity.
- All code modules (`logic_engine.py`, `agent.py`, `test_logic.py`, and `test_astar.py`) pass 100% of automated tests and adhere strictly to specifications.
