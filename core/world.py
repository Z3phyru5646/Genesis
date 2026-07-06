# core/world.py
from perlin_noise import PerlinNoise
from core.config import Config

class Cell:
    """Represents a single 1x1 tile on our world map."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.elevation = 0.0  # Defines mountains vs valleys vs oceans
        self.food_level = 0.0
        
    @property
    def is_water(self):
        # Anything below a certain sea level is submerged
        return self.elevation < -0.2  

    @property
    def is_mountain(self):
        # High peaks turn into impassable mountains
        return self.elevation > 0.4   
        
    def is_walkable(self):
        # Agents can only walk on land that isn't too steep
        return not (self.is_water or self.is_mountain)

    def regrow_resources(self):
        # Slowly regenerate food over time, capping at the max limit
        if self.is_walkable() and self.food_level < Config.MAX_FOOD_PER_CELL:
            self.food_level += Config.FOOD_REGROWTH_RATE
            self.food_level = min(self.food_level, Config.MAX_FOOD_PER_CELL)

class World:
    """The master physics and terrain engine."""
    def __init__(self):
        self.width = Config.WORLD_WIDTH
        self.height = Config.WORLD_HEIGHT
        
        # Build the blank grid first
        self.grid = [[Cell(x, y) for y in range(self.height)] for x in range(self.width)]
        self._generate_terrain()

    def _generate_terrain(self):
        """Uses Perlin noise to carve out realistic continents and resource zones."""
        # Octaves control the "detail" of the noise. Higher = more jagged.
        noise_elevation = PerlinNoise(octaves=4, seed=42)
        noise_food = PerlinNoise(octaves=6, seed=100)

        for x in range(self.width):
            for y in range(self.height):
                cell = self.grid[x][y]
                
                # Sample the noise map to get a smooth elevation value
                cell.elevation = noise_elevation([x / self.width, y / self.height])
                
                # If it's fertile land, spawn some initial food
                if cell.is_walkable():
                    food_val = noise_food([x / self.width, y / self.height])
                    # Shift the math so we don't get negative food
                    normalized_food = max(0, (food_val + 0.5) * Config.MAX_FOOD_PER_CELL)
                    cell.food_level = normalized_food

    def step(self):
        """The heartbeat of the world. Called every single frame."""
        for x in range(self.width):
            for y in range(self.height):
                self.grid[x][y].regrow_resources()