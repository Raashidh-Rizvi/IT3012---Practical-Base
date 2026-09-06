# test_astar.py
import unittest
from agent import SearchAgent
from visual_grid_game import VisualGridHuntGame

class TestWeek04_AStarAgent(unittest.TestCase):
    """
    Test suite for Practical Week 04: Building the A* Agent.
    Validates heuristic functions, A* algorithm correctness, and decision cycle integration.
    """

    def setUp(self):
        self.agent = SearchAgent(algo='AStar')

    def test_step1_1_heuristics_checkpoint(self):
        """Testing Checkpoint (Step 1.1): mock start (0, 0) and goal (3, 4)"""
        start_pos = (0, 0)
        goal_pos = (3, 4)

        m_dist = self.agent.manhattan_distance(start_pos, goal_pos)
        e_dist = self.agent.euclidean_distance(start_pos, goal_pos)

        # Manhattan distance must return integer 7
        self.assertIsInstance(m_dist, int, "Manhattan distance must return an integer value.")
        self.assertEqual(m_dist, 7, f"Expected Manhattan distance 7, got {m_dist}")

        # Euclidean distance must return float 5.0
        self.assertIsInstance(e_dist, float, "Euclidean distance must return a float value.")
        self.assertAlmostEqual(e_dist, 5.0, places=5, msg=f"Expected Euclidean distance 5.0, got {e_dist}")

    def test_step1_2_astar_shortest_path_open_grid(self):
        """Step 1.2: A* must find the optimal 4-step path on an open 3x3 grid."""
        start_pos = (0, 0)
        goal_pos = (2, 2)
        grid_size = (3, 3)
        walls = []

        path = self.agent.astar_search(start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan')
        self.assertIsNotNone(path, "A* search returned None.")
        self.assertIsInstance(path, list, "A* search should return a list of actions.")
        self.assertEqual(len(path), 4, f"A* path length should be 4, got {len(path)}")

    def test_step1_2_astar_shortest_path_maze(self):
        """Step 1.2: A* must find the optimal 6-step path navigating around walls."""
        start_pos = (0, 0)
        goal_pos = (3, 3)
        grid_size = (4, 4)
        walls = [(1, 0), (2, 0), (0, 2), (1, 2), (2, 2)]

        # Test with Manhattan distance heuristic
        path_m = self.agent.astar_search(start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan')
        self.assertEqual(len(path_m), 6, f"A* (Manhattan) expected 6 steps, got {len(path_m)}")

        # Test with Euclidean distance heuristic
        path_e = self.agent.astar_search(start_pos, goal_pos, walls, grid_size, heuristic_type='euclidean')
        self.assertEqual(len(path_e), 6, f"A* (Euclidean) expected 6 steps, got {len(path_e)}")

    def test_step1_2_astar_unreachable_goal(self):
        """Step 1.2: A* must return an empty list when goal is boxed in."""
        start_pos = (0, 0)
        goal_pos = (2, 2)
        grid_size = (3, 3)
        walls = [(1, 2), (2, 1), (1, 1)]

        path = self.agent.astar_search(start_pos, goal_pos, walls, grid_size)
        self.assertEqual(path, [], "A* should return [] when goal is unreachable.")

    def test_step1_3_sense_and_act_integration(self):
        """Step 1.3: Sense and act loop using A* to navigate and collect food."""
        agent = SearchAgent(algo='AStar')
        percept = {
            'wall_ahead': False,
            'food_here': False,
            'grid_size': (5, 5),
            'walls': [],
            'all_food': [(0, 1)],
            'remaining_food': 1,
            'agent_pos': (0, 0)
        }

        # Step 1: Agent plans path to (0, 1) -> action is 'Up'
        action1 = agent.sense_and_act(percept)
        self.assertEqual(action1, 'Up')

        # Step 2: Agent reached food -> action is 'suck'
        percept['agent_pos'] = (0, 1)
        percept['food_here'] = True
        action2 = agent.sense_and_act(percept)
        self.assertEqual(action2, 'suck')

    def test_visual_grid_hunt_simulation_headless(self):
        """Integration test: Run simulation headless for several steps with A* agent."""
        env = VisualGridHuntGame(width=6, height=6, num_food=3, num_opponents=0)
        agent = SearchAgent(algo='AStar')
        
        initial_food = len(env.food_positions)
        steps = 0
        while not env.is_done() and steps < 30:
            percept = env.get_percept()
            action = agent.sense_and_act(percept)
            env.execute_action(action)
            steps += 1

        self.assertTrue(env.score > 0 or len(env.food_positions) < initial_food, 
                        "Agent should successfully collect food using A* pathfinding.")

if __name__ == '__main__':
    print("=== IT3012: Intelligent Agents - Week 04 A* Test Suite ===\n")
    unittest.main(verbosity=2)
