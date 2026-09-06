from collections import deque
import heapq
import math
from logic_engine import KnowledgeBase

class SimpleReflexAgent:
    """A simple reflex agent using purely condition-action rules."""

    def sense_and_act(self, percept: dict) -> str:
        # Example Logic: IF food_here THEN suck; IF wall_ahead THEN turn_left; ELSE move_forward
        if percept['food_here']:
            return 'suck'
        elif percept['wall_ahead']:
            return 'turn_left'
        else:
            return 'move_forward'


class ModelBasedAgent:
    """An agent that maintains an internal state to track history and avoid loops."""

    def __init__(self):
        self.visited_cells = set()
        # Internal relative tracking since the environment is partially observable
        self.rx, self.ry = 0, 0
        self.facing = 'Up'

    def sense_and_act(self, percept: dict) -> str:
        # 1. Update the state (Transition & Sensor Model)
        # Record the current relative position as visited
        self.visited_cells.add((self.rx, self.ry))

        # Calculate what the relative coordinate to our left would be
        left_dx, left_dy = 0, 0
        if self.facing == 'Up': left_dx, left_dy = -1, 0
        elif self.facing == 'Down': left_dx, left_dy = 1, 0
        elif self.facing == 'Left': left_dx, left_dy = 0, -1
        elif self.facing == 'Right': left_dx, left_dy = 0, 1
        
        left_cell = (self.rx + left_dx, self.ry + left_dy)
        left_is_visited = left_cell in self.visited_cells

        # 2. Query memory and execute Condition-Action Rules
        if percept['food_here']:
            action = 'suck'
        elif percept['wall_ahead']:
            if left_is_visited:
                action = 'turn_right'
            else:
                action = 'turn_left'
        else:
            action = 'move_forward'

        # 3. Predict the outcome of our action to update our relative tracker for the next step
        if action == 'move_forward':
            if self.facing == 'Up': self.ry += 1
            elif self.facing == 'Down': self.ry -= 1
            elif self.facing == 'Left': self.rx -= 1
            elif self.facing == 'Right': self.rx += 1
        elif action == 'turn_left':
            directions = ['Up', 'Left', 'Down', 'Right']
            self.facing = directions[(directions.index(self.facing) + 1) % 4]
        elif action == 'turn_right':
            directions = ['Up', 'Right', 'Down', 'Left']
            self.facing = directions[(directions.index(self.facing) + 1) % 4]

        return action

class SearchAgent:
    """An agent that plans its path using BFS, DFS, UCS, or A* before taking an action."""
    def __init__(self, algo='AStar', heuristic='manhattan'):
        self.plan = []
        self.active_algo = algo
        self.heuristic_type = heuristic
        self.current_pos = (0, 0)

        # Part 3: Knowledge Base instantiation and Domain Safety Rules
        self.kb = KnowledgeBase()
        # Rule 1: TargetVisible ∧ HasDust ⇒ SafeToEngage
        self.kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
        # Rule 2: SafeToEngage ∧ BloodseekerMissing ⇒ Retreat
        self.kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')

    def manhattan_distance(self, pos, goal):
        """Calculates distance using h(n) = |x_1 - x_2| + |y_1 - y_2| and returns an integer value."""
        return int(abs(pos[0] - goal[0]) + abs(pos[1] - goal[1]))

    def euclidean_distance(self, pos, goal):
        """Calculates straight-line distance using h(n) = sqrt((x_1 - x_2)^2 + (y_1 - y_2)^2)."""
        return float(math.sqrt((pos[0] - goal[0]) ** 2 + (pos[1] - goal[1]) ** 2))

    def _get_neighbors(self, pos, grid_size, walls):
        x, y = pos
        w, h = grid_size
        neighbors = []
        for action, (dx, dy) in [('Up', (0, 1)), ('Down', (0, -1)), ('Left', (-1, 0)), ('Right', (1, 0))]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in walls:
                neighbors.append((action, (nx, ny)))
        return neighbors

    def bfs_search(self, start, goal, grid_size, walls):
        if isinstance(grid_size, (list, set)) and isinstance(walls, tuple) and len(walls) == 2:
            walls, grid_size = grid_size, walls
        frontier = deque([(start, [])])
        reached = set([start])
        while frontier:
            node, path = frontier.popleft()
            if node == goal:
                return path + ['suck']
            for action, child in self._get_neighbors(node, grid_size, walls):
                if child not in reached:
                    reached.add(child)
                    frontier.append((child, path + [action]))
        return []

    def dfs_search(self, start, goal, grid_size, walls):
        if isinstance(grid_size, (list, set)) and isinstance(walls, tuple) and len(walls) == 2:
            walls, grid_size = grid_size, walls
        frontier = [(start, [])]
        reached = set([start])
        while frontier:
            node, path = frontier.pop()
            if node == goal:
                return path + ['suck']
            for action, child in self._get_neighbors(node, grid_size, walls):
                if child not in reached:
                    reached.add(child)
                    frontier.append((child, path + [action]))
        return []

    def ucs_search(self, start, goal, grid_size, walls):
        if isinstance(grid_size, (list, set)) and isinstance(walls, tuple) and len(walls) == 2:
            walls, grid_size = grid_size, walls
        frontier = []
        heapq.heappush(frontier, (0, start, []))
        reached = {start: 0}
        while frontier:
            cost, node, path = heapq.heappop(frontier)
            if node == goal:
                return path + ['suck']
            for action, child in self._get_neighbors(node, grid_size, walls):
                new_cost = cost + 1
                if child not in reached or new_cost < reached[child]:
                    reached[child] = new_cost
                    heapq.heappush(frontier, (new_cost, child, path + [action]))
        return []

    def astar_search(self, start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan', tile_percepts=None):
        """
        A* Search algorithm:
        f(n) = g(n) + h(n)
        Priority queue tuple format: (f_cost, g_cost, current_pos, path_taken)
        Integrates Knowledge Base to validate logical feasibility before expanding neighbors.
        """
        # Handle case where walls and grid_size might be inverted by caller
        if isinstance(walls, tuple) and len(walls) == 2 and isinstance(grid_size, (list, set)):
            grid_size, walls = walls, grid_size

        walls_set = set(walls)
        w, h = grid_size

        def get_h(pos):
            if heuristic_type == 'euclidean':
                return self.euclidean_distance(pos, goal_pos)
            return self.manhattan_distance(pos, goal_pos)

        # Initialize priority queue and reached states
        pq = []
        reached_states = set()

        # Push initial state: (f_cost, g_cost, current_pos, path_taken)
        start_g = 0
        start_h = get_h(start_pos)
        start_f = start_g + start_h
        heapq.heappush(pq, (start_f, start_g, start_pos, []))

        while pq:
            f_cost, g_cost, current_pos, path_taken = heapq.heappop(pq)

            if current_pos in reached_states:
                continue

            if current_pos == goal_pos:
                return path_taken

            reached_states.add(current_pos)

            x, y = current_pos
            for action, (dx, dy) in [('Up', (0, 1)), ('Down', (0, -1)), ('Left', (-1, 0)), ('Right', (1, 0))]:
                nx, ny = x + dx, y + dy
                neighbor = (nx, ny)
                if 0 <= nx < w and 0 <= ny < h and neighbor not in walls_set and neighbor not in reached_states:
                    # Step 3.2: Consult Knowledge Base before adding neighbor to open_list (pq)
                    self.kb.clear_facts()

                    # Feed current percepts for that specific tile into the KB
                    if tile_percepts:
                        percept_list = tile_percepts(neighbor) if callable(tile_percepts) else tile_percepts.get(neighbor, [])
                        for fact in percept_list:
                            self.kb.tell_fact(fact)

                    # Run forward chaining inference
                    self.kb.forward_chain()

                    # If 'Retreat' is deduced, mark tile as Infeasible and skip it
                    if 'Retreat' in self.kb.facts:
                        continue

                    g_new = g_cost + 1
                    h_new = get_h(neighbor)
                    f_new = g_new + h_new
                    heapq.heappush(pq, (f_new, g_new, neighbor, path_taken + [action]))

        return []

    def sense_and_act(self, percept: dict) -> str:
        if not self.plan:
            all_food = percept.get('all_food', [])
            remaining_food = percept.get('remaining_food', len(all_food))
            if not all_food:
                return 'Stay'
            
            start_pos = percept.get('agent_pos', self.current_pos)
            
            # Find closest food using Manhattan distance
            closest_food = min(all_food, key=lambda f: self.manhattan_distance(start_pos, f))
            
            grid_size = percept['grid_size']
            walls = set(percept['walls'])
            
            if self.active_algo == 'BFS':
                self.plan = self.bfs_search(start_pos, closest_food, grid_size, walls)
            elif self.active_algo == 'DFS':
                self.plan = self.dfs_search(start_pos, closest_food, grid_size, walls)
            elif self.active_algo == 'UCS':
                self.plan = self.ucs_search(start_pos, closest_food, grid_size, walls)
            elif self.active_algo == 'AStar':
                heuristic_type = getattr(self, 'heuristic_type', 'manhattan')
                tile_percepts = percept.get('tile_percepts', None)
                path = self.astar_search(start_pos, closest_food, walls, grid_size, heuristic_type=heuristic_type, tile_percepts=tile_percepts)
                if path:
                    self.plan = path + ['suck']
                elif start_pos == closest_food:
                    self.plan = ['suck']
                else:
                    self.plan = []
                
        if self.plan:
            action = self.plan.pop(0)
            if action == 'Up': self.current_pos = (self.current_pos[0], self.current_pos[1] + 1)
            elif action == 'Down': self.current_pos = (self.current_pos[0], self.current_pos[1] - 1)
            elif action == 'Left': self.current_pos = (self.current_pos[0] - 1, self.current_pos[1])
            elif action == 'Right': self.current_pos = (self.current_pos[0] + 1, self.current_pos[1])
            return action
        return 'Stay'


if __name__ == '__main__':
    agent = SearchAgent()
    mock_start = (0, 0)
    mock_goal = (3, 4)
    m_dist = agent.manhattan_distance(mock_start, mock_goal)
    e_dist = agent.euclidean_distance(mock_start, mock_goal)
    print("=== Testing Checkpoint (Step 1.1) ===")
    print(f"Mock Start: {mock_start}, Mock Goal: {mock_goal}")
    print(f"Manhattan Distance: {m_dist} (type: {type(m_dist).__name__})")
    print(f"Euclidean Distance: {e_dist} (type: {type(e_dist).__name__})")