# visuals/renderer.py
import pygame
import math  # NEW: We need this for the pulsing radar math
from core.config import Config

class Renderer:
    """
    Handles all the visual heavy lifting. 
    Renders the world state into a high-res, topological satellite map,
    and now tracks our digital lifeforms with a radar pulse.
    """
    def __init__(self, world):
        self.world = world
        pygame.init()
        
        # Calculate raw canvas dimensions
        self.width = Config.WORLD_WIDTH * Config.CELL_SIZE
        self.height = Config.WORLD_HEIGHT * Config.CELL_SIZE
        
        # Initialize fullscreen borderless mode
        self.screen = pygame.display.set_mode(
            (self.width, self.height), 
            pygame.FULLSCREEN | pygame.SCALED
        )
        pygame.display.set_caption("Genesis - Topological HUD")
        
        self.clock = pygame.time.Clock()
        
    def draw(self, population):
        """Wipes the screen and redraws the current world state and agents."""
        self.screen.fill(Config.COLOR_BG)
        
        # 1. DRAW THE TERRAIN
        for x in range(self.world.width):
            for y in range(self.world.height):
                cell = self.world.grid[x][y]
                
                rect = (x * Config.CELL_SIZE, y * Config.CELL_SIZE, 
                        Config.CELL_SIZE, Config.CELL_SIZE)
                
                if cell.is_water:
                    depth_intensity = max(0, min(255, int((1.0 + cell.elevation) * 120)))
                    pygame.draw.rect(self.screen, (10, 20 + depth_intensity, 60 + depth_intensity), rect)
                elif cell.is_mountain:
                    snow = min(255, int(cell.elevation * 150) + 100)
                    pygame.draw.rect(self.screen, (snow, snow, snow), rect)
                else:
                    if cell.food_level > 0:
                        intensity = min(255, int((cell.food_level / Config.MAX_FOOD_PER_CELL) * 180 + 40))
                        pygame.draw.rect(self.screen, (20, intensity, 40), rect)
                    else:
                        pygame.draw.rect(self.screen, (30, 30, 35), rect)
                        
        # 2. DRAW THE AGENTS (With Radar Blip)
        # Grab the current time in milliseconds to drive our animation
        current_time = pygame.time.get_ticks() 

        for agent in population:
            center_x = int(agent.x * Config.CELL_SIZE + (Config.CELL_SIZE / 2))
            center_y = int(agent.y * Config.CELL_SIZE + (Config.CELL_SIZE / 2))
            radius = int(Config.CELL_SIZE / 2.5)
            
            # Draw the solid center of the agent
            pygame.draw.circle(self.screen, agent.color, (center_x, center_y), radius)
            
            # THE RADAR BLIP
            if agent.color != (255, 255, 255):
                # Sine wave goes from -1 to 1. We multiply by 4 so the pulse grows and shrinks by 4 pixels.
                # Dividing the time by 150 controls the speed of the pulse.
                pulse_amount = math.sin(current_time / 150.0) * 4
                
                # Base radius + gap + pulse animation
                blip_radius = int(radius + 8 + pulse_amount)
                
                # Draw the pulsing ring with a thickness of 2 so it stands out
                pygame.draw.circle(self.screen, agent.color, (center_x, center_y), blip_radius, width=2)
                        
        # Blast the updated frame to the monitor
        pygame.display.flip()