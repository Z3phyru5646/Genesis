# visuals/renderer.py
import pygame
from core.config import Config

class Renderer:
    """
    Handles all the visual heavy lifting. 
    Renders the world state into a high-res, topological satellite map,
    and now tracks our digital lifeforms.
    """
    def __init__(self, world):
        self.world = world
        pygame.init()
        
        # Calculate raw canvas dimensions
        self.width = Config.WORLD_WIDTH * Config.CELL_SIZE
        self.height = Config.WORLD_HEIGHT * Config.CELL_SIZE
        
        # Initialize fullscreen borderless mode
        # SCALED ensures the grid stretches nicely to your exact screen size
        self.screen = pygame.display.set_mode(
            (self.width, self.height), 
            pygame.FULLSCREEN | pygame.SCALED
        )
        pygame.display.set_caption("Genesis - Topological HUD")
        
        # Lock the framerate so it doesn't run infinitely fast
        self.clock = pygame.time.Clock()
        
    def draw(self, population):
        """Wipes the screen and redraws the current world state and agents."""
        self.screen.fill(Config.COLOR_BG)
        
        # 1. DRAW THE TERRAIN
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
                        
        # 2. DRAW THE AGENTS (Generation Zero)
        for agent in population:
            # We want the agent exactly in the center of the grid tile
            center_x = int(agent.x * Config.CELL_SIZE + (Config.CELL_SIZE / 2))
            center_y = int(agent.y * Config.CELL_SIZE + (Config.CELL_SIZE / 2))
            
            # Make the agent a bit smaller than the tile itself
            radius = int(Config.CELL_SIZE / 2.5)
            
            # Draw a crisp white circle representing autonomous life
            pygame.draw.circle(self.screen, (255, 255, 255), (center_x, center_y), radius)
                        
        # Blast the updated frame to the monitor
        pygame.display.flip()