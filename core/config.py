# core/config.py

class Config:
    """
    Master configuration for the Genesis Simulation.
    Tweak these dials to change the rules of the world.
    """
    
    # Cinematic 16:9 World Settings
    # Base resolution is 1600x900 (Pygame will auto-scale this to fit your monitor)
    WORLD_WIDTH = 160    
    WORLD_HEIGHT = 90   
    CELL_SIZE = 10       
    
    # Resource Physics
    # How much food a single tile can hold and how fast it regrows
    MAX_FOOD_PER_CELL = 10
    FOOD_REGROWTH_RATE = 0.05  
    
    # Visual HUD Settings
    # Base colors before dynamic elevation/food scaling is applied
    COLOR_BG = (15, 15, 20)       
    COLOR_WATER = (40, 100, 150)
    COLOR_MOUNTAIN = (60, 60, 60)
    COLOR_FOOD_BASE = (30, 120, 50)