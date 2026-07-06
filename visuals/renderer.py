# visuals/renderer.py
import pygame
from core.config import Config

class Renderer:
    """
    Handles all the visual heavy lifting. 
    Renders the world state into a high-res, topological satellite map.
    """
    def __init__(self, world):
        self.world = world
        pygame.init()
        
        # Calculate raw canvas dimensions
        self.width = Config.WORLD_WIDTH * Config.CELL_SIZE
        self.height = Config.WORLD_HEIGHT * Config.CELL_SIZE
        
        # Initialize fullscreen borderless mode
        # SCALED ensures the 1600x900 grid stretches nicely to your exact screen size
        self.screen = pygame.display.set_mode(
            (self.width, self.height), 
            pygame.FULLSCREEN | pygame.SCALED
        )
        pygame.display.set_caption("Genesis - Topological HUD")
        
        # Lock the framerate so it doesn't run infinitely fast
        self.clock = pygame.time.Clock()
        
    def draw(self):
        """Wipes the screen and redraws the current world state."""
        self.screen.fill(Config.COLOR_BG)
        
        # Iterate over the entire grid
        for x in range(self.world.width):
            for y in range(self.world.height):
                cell = self.world.grid[x][y]
                
                # Calculate the pixel bounding box for this cell
                rect = (x * Config.CELL_SIZE, y * Config.CELL_SIZE, 
                        Config.CELL_SIZE, Config.CELL_SIZE)
                
                if cell.is_water:
                    # Dynamic Ocean Depth: deeper water gets a darker tint
                    depth_intensity = max(0, min(255, int((1.0 + cell.elevation) * 120)))
                    pygame.draw.rect(self.screen, (10, 20 + depth_intensity, 60 + depth_intensity), rect)
                    
                elif cell.is_mountain:
                    # Dynamic Snow Caps: higher peaks get whiter
                    snow = min(255, int(cell.elevation * 150) + 100)
                    pygame.draw.rect(self.screen, (snow, snow, snow), rect)
                    
                else:
                    # Walkable Terrain
                    if cell.food_level > 0:
                        # Dynamic Flora: areas with more food glow a brighter, neon green
                        intensity = min(255, int((cell.food_level / Config.MAX_FOOD_PER_CELL) * 180 + 40))
                        pygame.draw.rect(self.screen, (20, intensity, 40), rect)
                    else:
                        # Barren dirt
                        pygame.draw.rect(self.screen, (30, 30, 35), rect)
                        
        # Blast the updated frame to the monitor
        pygame.display.flip()