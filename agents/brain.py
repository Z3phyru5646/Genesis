# agents/brain.py
import random
import math

class UtilityBrain:
    """
    The System 1 subconscious brain. 
    Handles survival scoring, trust-driven flocking, and fear-driven flight responses.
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
            
        # 2. SOCIAL PERCEPTION & LEDGER UPDATES
        for other in population:
            if other.id != self.body.id and other.x == self.body.x and other.y == self.body.y:
                self._process_social_encounter(other, current_cell)
            
        # 3. UTILITY SCORING
        score_eat = 0
        score_seek = 0
        score_tribe = 0
        score_flee = 0
        score_wander = 0
        
        # Action A: Consume resources on current tile
        if current_cell.food_level > 1.0:
            score_eat = self.body.hunger * 2.0 
            
        if current_cell.food_level <= 1.0:
            # Action B: Base exploration drive
            score_wander = 30 + (self.body.hunger * 0.5)
            
            # Action C: Target known food from memory bank
            self.known_target = self.body.memory.recall_closest_food(self.body.x, self.body.y)
            if self.known_target:
                score_seek = 40 + (self.body.hunger * 1.5)
                
            # Action D: Form packs with trusted allies (The Tribe Mechanic)
            self.trusted_ally = self._find_nearby_trusted_ally(population, view_distance=15)
            if self.trusted_ally:
                score_tribe = 55 - (self.body.hunger * 0.4)
                score_tribe = max(0, score_tribe)

            # NEW Action E: Run from threats (The Flight Response)
            # Scan a tight panic radius of 8 tiles for known threats
            self.scary_threat = self._find_nearby_feared_threat(population, view_distance=8)
            if self.scary_threat:
                threat_relation = self.body.social_ledger[self.scary_threat.id]
                # High fear makes running away a massive priority, scaling with danger
                score_flee = 50 + (threat_relation["fear"] * 1.2)

        # 4. EXECUTION
        best_action = max(score_eat, score_seek, score_tribe, score_flee, score_wander)
        
        if best_action == score_eat:
            self._act_eat(current_cell)
        elif best_action == score_seek:
            target_x, target_y = self.known_target
            self._act_move_towards(world, target_x, target_y)
        elif best_action == score_tribe:
            self._act_move_towards(world, self.trusted_ally.x, self.trusted_ally.y)
        elif best_action == score_flee:
            # Step backward from the threat coordinate
            self._act_move_away_from(world, self.scary_threat.x, self.scary_threat.y)
        else:
            self._act_wander(world)
            
    def _process_social_encounter(self, other, cell):
        """Evaluates a face-to-face encounter and records it in the ledger."""
        if other.id not in self.body.social_ledger:
            self.body.social_ledger[other.id] = {"trust": 10.0, "fear": 0.0}
            
        relation = self.body.social_ledger[other.id]
        
        if cell.food_level < 2.0 and (self.body.hunger > 50 or other.hunger > 50):
            # Resource scarcity drops trust and spikes fear mechanics
            relation["trust"] = max(0.0, relation["trust"] - 5.0)
            relation["fear"] = min(100.0, relation["fear"] + 8.0)
        else:
            # Peaceful coexistence builds social familiarity
            relation["trust"] = min(100.0, relation["trust"] + 1.5)
            relation["fear"] = max(0.0, relation["fear"] - 0.5)

    def _find_nearby_trusted_ally(self, population, view_distance):
        """Scans the local environment for an active agent with established high trust status."""
        best_ally = None
        max_trust = 40.0
        
        for other in population:
            if other.id == self.body.id or not other.alive:
                continue
                
            dist = math.hypot(other.x - self.body.x, other.y - self.body.y)
            if dist <= view_distance:
                if other.id in self.body.social_ledger:
                    trust_level = self.body.social_ledger[other.id]["trust"]
                    if trust_level > max_trust:
                        max_trust = trust_level
                        best_ally = other
                        
        return best_ally

    def _find_nearby_feared_threat(self, population, view_distance):
        """Scans the local environment for an active agent with established high fear status."""
        worst_threat = None
        max_fear = 25.0  # Threshold required to consider an entity dangerous
        
        for other in population:
            if other.id == self.body.id or not other.alive:
                continue
                
            dist = math.hypot(other.x - self.body.x, other.y - self.body.y)
            if dist <= view_distance:
                if other.id in self.body.social_ledger:
                    fear_level = self.body.social_ledger[other.id]["fear"]
                    if fear_level > max_fear:
                        max_fear = fear_level
                        worst_threat = other
                        
        return worst_threat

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

    def _act_move_away_from(self, world, tx, ty):
        """Calculates the vector away from the target and steps backward."""
        dx, dy = 0, 0
        if self.body.x < tx: dx = -1
        elif self.body.x > tx: dx = 1
        
        if self.body.y < ty: dy = -1
        elif self.body.y > ty: dy = 1
        
        nx, ny = self.body.x + dx, self.body.y + dy
        
        # Verify step boundary and terrain validity
        if 0 <= nx < world.width and 0 <= ny < world.height:
            if world.grid[nx][ny].is_walkable():
                self.body.x = nx
                self.body.y = ny
                return
                
        # If backing up is physically blocked by terrain, scramble via wander to avoid locking up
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