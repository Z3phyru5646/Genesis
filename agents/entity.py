# agents/entity.py
from agents.brain import UtilityBrain
from agents.memory import SpatialMemory

class Agent:
    """
    The physical embodiment of our digital lifeform.
    Tracks location, health, metabolism, and houses the brain.
    """
    def __init__(self, agent_id, x, y, color=(255, 255, 255)):
        self.id = agent_id
        self.x = x
        self.y = y
        self.color = color  # Save the color to the body
        
        # Biological state
        self.hunger = 0.0      
        self.health = 100.0
        self.alive = True
        
        # The cognitive engine
        self.brain = UtilityBrain(self)
        self.memory = SpatialMemory()
        
    def step(self, world):
        """Called every single frame by the master loop."""
        if not self.alive: return
        
        # Metabolism: Agents naturally get hungry over time
        self.hunger += 1.0 
        
        # Starvation penalty: Take damage if hunger maxes out
        if self.hunger >= 100:
            self.hunger = 100
            self.health -= 2.0
            
        if self.health <= 0:
            self.alive = False
            return
            
        # If alive, let the brain observe the world and make a decision
        self.brain.decide_and_act(world)