# agents/brain.py
import random

class UtilityBrain:
    """
    The System 1 subconscious brain. 
    Handles basic survival and processes social metrics during encounters.
    """
    def __init__(self, body):
        self.body = body 
        
    def decide_and_act(self, world, population):
        current_cell = world.grid[self.body.x][self.body.y]
        
        # 1. ENVIRONMENTAL PERCEPTION
        if current_cell.food_level > 1.0:
            self.body.memory.remember_food(self.body.x, self.body.y)
        else:
            self.body.memory.forget_food(self.body.x, self.body.y)
            
        # 2. SOCIAL PERCEPTION (New)
        # Scan the current tile for any other living agents
        for other in population:
            if other.id != self.body.id and other.x == self.body.x and other.y == self.body.y:
                self._process_social_encounter(other, current_cell)
            
        # 3. UTILITY SCORING
        score_eat = 0
        score_seek = 0
        score_wander = 0
        
        if current_cell.food_level > 1.0:
            score_eat = self.body.hunger * 2.0 
            
        if current_cell.food_level <= 1.0:
            score_wander = 30 + (self.body.hunger * 0.5)
            
            self.known_target = self.body.memory.recall_closest_food(self.body.x, self.body.y)
            if self.known_target:
                score_seek = 40 + (self.body.hunger * 1.5)

        # 4. EXECUTION
        best_action = max(score_eat, score_seek, score_wander)
        
        if best_action == score_eat:
            self._act_eat(current_cell)
        elif best_action == score_seek:
            target_x, target_y = self.known_target
            self._act_move_towards(world, target_x, target_y)
        else:
            self._act_wander(world)
            
    def _process_social_encounter(self, other, cell):
        """Evaluates a face-to-face encounter and records it in the ledger."""
        # Initialize the relationship data profile if this is a first meeting
        if other.id not in self.body.social_ledger:
            self.body.social_ledger[other.id] = {"trust": 10.0, "fear": 0.0}
            
        relation = self.body.social_ledger[other.id]
        
        # Resource Scarcity check: are we competing for survival?
        if cell.food_level < 2.0 and (self.body.hunger > 50 or other.hunger > 50):
            # Aggressive friction drops trust and raises panic/fear
            relation["trust"] = max(0.0, relation["trust"] - 5.0)
            relation["fear"] = min(100.0, relation["fear"] + 4.0)
        else:
            # Peaceful coexistence increases familiarity and trust
            relation["trust"] = min(100.0, relation["trust"] + 1.0)
            # Fear naturally decays slightly when things are stable
            relation["fear"] = max(0.0, relation["fear"] - 0.5)

    def _act_eat(self, cell):
        bite_size = min(cell.food_level, 5.0)
        cell.food_level -= bite_size
        self.body.hunger = max(0, self.body.hunger - (bite_size * 5))
        
    def _act_move_towards(self, world, tx, ty):
        dx, dy = 0, 0
        if self.body.x < tx: dx = 1
        elif self.body.x > tx: dx = -1
        if self.body.y < ty: dy = 1
        elif self.body.y > ty: dy = -1
        
        nx, ny = self.body.x + dx, self.body.y + dy
        if 0 <= nx < world.width and 0 <= ny < world.height:
            if world.grid[nx][ny].is_walkable():
                self.body.x = nx
                self.body.y = ny
                return
        self._act_wander(world)

    def _act_wander(self, world):
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions) 
        for dx, dy in directions:
            nx, ny = self.body.x + dx, self.body.y + dy
            if 0 <= nx < world.width and 0 <= ny < world.height:
                if world.grid[nx][ny].is_walkable():
                    self.body.x = nx
                    self.body.y = ny
                    break