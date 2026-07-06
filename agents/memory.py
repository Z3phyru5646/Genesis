# agents/memory.py
import math

class SpatialMemory:
    """
    The agent's internal map of the world.
    Stores coordinates of important resources to guide future decisions.
    """
    def __init__(self):
        # We use a set to store unique (x, y) coordinate pairs of food
        self.known_food_sources = set()

    def remember_food(self, x, y):
        """Log a location where food was successfully found."""
        self.known_food_sources.add((x, y))

    def recall_closest_food(self, current_x, current_y):
        """Scan memory and find the closest known food source."""
        if not self.known_food_sources:
            return None # No memories yet
        
        closest_loc = None
        min_dist = float('inf')
        
        for fx, fy in self.known_food_sources:
            # Simple Euclidean distance calculation
            dist = math.hypot(fx - current_x, fy - current_y)
            if dist < min_dist:
                min_dist = dist
                closest_loc = (fx, fy)
                
        return closest_loc

    def forget_food(self, x, y):
        """Remove a location from memory if we go back and it's barren."""
        if (x, y) in self.known_food_sources:
            self.known_food_sources.remove((x, y))