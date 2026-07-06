# main.py
import pygame
from core.world import World
from visuals.renderer import Renderer

def main():
    """
    The main heartbeat of the simulation.
    Initializes the engine, runs the continuous update loop, and handles user inputs.
    """
    print("Initializing Genesis World Generation...")
    world = World()
    renderer = Renderer(world)
    
    running = True
    print("Simulation started. Press 'ESC' to exit.")
    
    while running:
        # Event listener loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            # Our kill-switch so we don't get trapped in fullscreen mode
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                
        # 1. Update the world physics (food growth, weather, etc.)
        world.step()
        
        # 2. Paint the new state to the screen
        renderer.draw()
        
        # 3. Cap the framerate at 30 FPS to save CPU overhead for the AI agents later
        renderer.clock.tick(30)
        
    # Clean up and close the window safely when the loop breaks
    pygame.quit()

if __name__ == "__main__":
    main()