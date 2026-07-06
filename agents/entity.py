# agents/entity.py
from agents.brain import UtilityBrain
from agents.memory import SpatialMemory

class Agent:
    """
    The physical embodiment of our digital lifeform.
    Tracks location, health, metabolism, and houses social/spatial memory.
    """
    def __init__(self, agent_id, x, y, color=(255, 255, 255)):
        self.id = agent_id
        self.x = x
        self.y = y
        self.color = color  
        
        # Biological vital signs
        self.hunger = 0.0      
        self.health = 100.0
        self.alive = True
        
        # Hippocampus: Tracks map data
        self.memory = SpatialMemory()
        
        # New: Social Memory Bank
        # Structure: { other_agent_id: {"trust": float, "fear": float} }
        self.social_ledger = {}
        
        self.brain = UtilityBrain(self)
        
    def step(self, world, population):
        """Called every single frame by the master simulation loop."""
        if not self.alive: 
            return
        
        # Burn calories over time
        self.hunger += 1.0 
        
        # Starvation mechanics
        if self.hunger >= 100:
            self.hunger = 100
            self.health -= 2.0
            
        if self.health <= 0:
            self.alive = False
            return
            
        # Run cognitive loops using environmental and social data
        self.brain.decide_and_act(world, population)