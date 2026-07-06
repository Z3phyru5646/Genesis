# agents/brain.py
import random

class UtilityBrain:
    """
    The System 1 subconscious brain. 
    Now upgraded to utilize Spatial Memory for navigation.
    """
    def __init__(self, body):
        self.body = body 
        
    def decide_and_act(self, world):
        current_cell = world.grid[self.body.x][self.body.y]
        
        # 1. PERCEPTION & MEMORY UPDATE
        if current_cell.food_level > 1.0:
            self.body.memory.remember_food(self.body.x, self.body.y)
        else:
            # If we expected food here but there is none, forget it
            self.body.memory.forget_food(self.body.x, self.body.y)
            
        # 2. UTILITY SCORING
        score_eat = 0
        score_seek = 0
        score_wander = 0
        
        if current_cell.food_level > 1.0:
            score_eat = self.body.hunger * 2.0 
            
        if current_cell.food_level <= 1.0:
            # Base urge to explore
            score_wander = 30 + (self.body.hunger * 0.5)
            
            # Check memory: Do we know where food is?
            self.known_target = self.body.memory.recall_closest_food(self.body.x, self.body.y)
            if self.known_target:
                # High hunger + knowing where food is = massive priority to go there
                score_seek = 40 + (self.body.hunger * 1.5)

        # 3. EXECUTION
        best_action = max(score_eat, score_seek, score_wander)
        
        if best_action == score_eat:
            self._act_eat(current_cell)
        elif best_action == score_seek:
            target_x, target_y = self.known_target
            self._act_move_towards(world, target_x, target_y)
        else:
            self._act_wander(world)
            
    def _act_eat(self, cell):
        bite_size = min(cell.food_level, 5.0)
        cell.food_level -= bite_size
        self.body.hunger = max(0, self.body.hunger - (bite_size * 5))
        
    def _act_move_towards(self, world, tx, ty):
        """Primitive pathfinding: Step one tile closer to the target."""
        dx = 0
        dy = 0
        
        if self.body.x < tx: dx = 1
        elif self.body.x > tx: dx = -1
        
        if self.body.y < ty: dy = 1
        elif self.body.y > ty: dy = -1
        
        nx = self.body.x + dx
        ny = self.body.y + dy
        
        # Check collision
        if 0 <= nx < world.width and 0 <= ny < world.height:
            if world.grid[nx][ny].is_walkable():
                self.body.x = nx
                self.body.y = ny
                return
                
        # Fallback: If path is blocked by a mountain, just wander to get unstuck
        self._act_wander(world)

    def _act_wander(self, world):
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions) 
        
        for dx, dy in directions:
            nx = self.body.x + dx
            ny = self.body.y + dy
            if 0 <= nx < world.width and 0 <= ny < world.height:
                if world.grid[nx][ny].is_walkable():
                    self.body.x = nx
                    self.body.y = ny
                    break