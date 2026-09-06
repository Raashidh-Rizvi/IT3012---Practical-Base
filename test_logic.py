# test_logic.py
"""
IT3012: Intelligent Agents - Practical 05
Automated validation test cases for KnowledgeBase and Forward Chaining engine.
"""

import sys
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

from logic_engine import KnowledgeBase

def test_forward_chaining():
    kb = KnowledgeBase()
    
    # Add Domain Rules
    kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
    kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')
    
    # Test Case 1: Safe Engagement
    kb.clear_facts()
    kb.tell_fact('TargetVisible')
    kb.tell_fact('HasDust')
    kb.forward_chain()
    assert 'SafeToEngage' in kb.facts, "Test 1 Failed: Should deduce SafeToEngage"
    assert 'Retreat' not in kb.facts, "Test 1 Failed: Should NOT deduce Retreat"
    
    # Test Case 2: Unsafe Engagement (Bloodseeker Missing)
    kb.clear_facts()
    kb.tell_fact('TargetVisible')
    kb.tell_fact('HasDust')
    kb.tell_fact('BloodseekerMissing')
    kb.forward_chain()
    assert 'Retreat' in kb.facts, "Test 2 Failed: Should deduce Retreat to override search"
    
    print("✅ All Logic Engine Test Cases Passed!")


def test_kb_api_integrity():
    """Additional validation: verifies API contract of KnowledgeBase."""
    kb = KnowledgeBase()
    assert isinstance(kb.facts, set), "facts should be a set"
    assert isinstance(kb.rules, list), "rules should be a list"

    kb.tell_fact('FactA')
    assert 'FactA' in kb.facts
    kb.tell_fact('FactA')
    assert len(kb.facts) == 1, "Duplicate facts must not duplicate in set"

    kb.tell_rule(['FactA', 'FactB'], 'FactC')
    assert len(kb.rules) == 1
    assert kb.rules[0] == (['FactA', 'FactB'], 'FactC')

    kb.clear_facts()
    assert len(kb.facts) == 0, "clear_facts should empty facts set"
    assert len(kb.rules) == 1, "clear_facts should not clear rules"
    print("✅ KnowledgeBase API integrity tests passed!")


def test_multi_step_inference():
    """Validates multi-hop chaining (A -> B -> C -> D)."""
    kb = KnowledgeBase()
    kb.tell_rule(['A'], 'B')
    kb.tell_rule(['B', 'C'], 'D')
    kb.tell_rule(['D'], 'E')

    kb.tell_fact('A')
    kb.tell_fact('C')
    kb.forward_chain()

    assert {'A', 'B', 'C', 'D', 'E'}.issubset(kb.facts), "Multi-hop chaining failed"
    print("✅ Multi-step inference tests passed!")


def test_astar_feasibility_pruning():
    """Validates Step 3.2: A* pruning infeasible tiles where Retreat is deduced."""
    from agent import SearchAgent
    agent = SearchAgent(algo='AStar')

    start = (0, 0)
    goal = (2, 0)
    grid_size = (3, 3)
    walls = []

    # Scenario 1: Tile (1, 0) has TargetVisible + HasDust (SafeToEngage, NOT Retreat)
    # The direct path (0,0) -> (1,0) -> (2,0) is feasible (2 steps)
    safe_tile_percepts = {
        (1, 0): ['TargetVisible', 'HasDust']
    }
    path_safe = agent.astar_search(start, goal, walls, grid_size, tile_percepts=safe_tile_percepts)
    assert len(path_safe) == 2, f"Expected 2 steps for safe path, got {len(path_safe)}"
    assert path_safe == ['Right', 'Right'], f"Expected ['Right', 'Right'], got {path_safe}"

    # Scenario 2: Tile (1, 0) has TargetVisible + HasDust + BloodseekerMissing (Retreat deduced!)
    # Tile (1, 0) is physically reachable (no wall), but logically INFEASIBLE.
    # A* must detour around (1, 0): (0,0) -> (0,1) -> (1,1) -> (2,1) -> (2,0) (4 steps)
    threat_tile_percepts = {
        (1, 0): ['TargetVisible', 'HasDust', 'BloodseekerMissing']
    }
    path_threat = agent.astar_search(start, goal, walls, grid_size, tile_percepts=threat_tile_percepts)
    assert len(path_threat) == 4, f"Expected 4-step detour avoiding infeasible tile, got {len(path_threat)}"
    assert (1, 0) not in [(0, 1), (1, 1), (2, 1), (2, 0)], "Detour must not step on (1, 0)"

    # Scenario 3: All paths blocked by logical infeasibility
    # Surround start with infeasible tiles
    blocked_percepts = {
        (1, 0): ['TargetVisible', 'HasDust', 'BloodseekerMissing'],
        (0, 1): ['TargetVisible', 'HasDust', 'BloodseekerMissing']
    }
    path_blocked = agent.astar_search(start, goal, walls, grid_size, tile_percepts=blocked_percepts)
    assert path_blocked == [], "A* must return [] when all candidate paths are logically infeasible"

    print("✅ A* Logical Feasibility Pruning Integration Tests Passed!")


if __name__ == "__main__":
    test_forward_chaining()
    test_kb_api_integrity()
    test_multi_step_inference()
    test_astar_feasibility_pruning()
