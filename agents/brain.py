# agents/brain.py
import random

class UtilityBrain:
    """
    The System 1 subconscious brain. 
    Scores available actions and executes the most optimal one based on survival needs.
    """
    def __init__(self, body):
        self.body = body # Reference back to the physical agent
        
    def decide_and_act(self, world):
        # 1. Perception: Observe the exact cell the agent is standing on
        current_cell = world.grid[self.body.x][self.body.y]
        
        # 2. Utility Scoring: Evaluate possible actions
        score_eat = 0
        score_wander = 0
        
        # Evaluate EATING
        if current_cell.food_level > 1.0:
            # The hungrier we are, the more we value this food
            score_eat = self.body.hunger * 2.0 
            
        # Evaluate WANDERING (Searching)
        # Base curiosity/restlessness to keep moving, heavily boosted if starving and no food is here
        score_wander = 30 
        if current_cell.food_level < 1.0:
            score_wander += self.body.hunger
            
        # 3. Execution: Take the action with the highest utility score
        if score_eat > score_wander:
            self._act_eat(current_cell)
        else:
            self._act_wander(world)
            
    def _act_eat(self, cell):
        """Consume food from the environment and lower hunger."""
        # Agents can only take a specific bite size per tick
        bite_size = min(cell.food_level, 5.0)
        cell.food_level -= bite_size
        
        # Reduce hunger (cannot drop below 0)
        self.body.hunger = max(0, self.body.hunger - (bite_size * 5))
        
    def _act_wander(self, world):
        """Move one step in a random valid direction."""
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions) # Randomize to prevent bias
        
        for dx, dy in directions:
            nx = self.body.x + dx
            ny = self.body.y + dy
            
            # Bound check and terrain collision check
            if 0 <= nx < world.width and 0 <= ny < world.height:
                target_cell = world.grid[nx][ny]
                if target_cell.is_walkable():
                    self.body.x = nx
                    self.body.y = ny
                    break # Successful move, end action