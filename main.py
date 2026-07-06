# main.py
import pygame
import random
from core.world import World
from visuals.renderer import Renderer
from agents.entity import Agent

def spawn_agents(world, count):
    """Drops the initial population onto walkable tiles."""
    agents = []
    for i in range(count):
        # Keep picking random spots until we find dry land
        while True:
            rx = random.randint(0, world.width - 1)
            ry = random.randint(0, world.height - 1)
            if world.grid[rx][ry].is_walkable():
                agents.append(Agent(agent_id=i, x=rx, y=ry))
                break
    return agents

def main():
    print("Initializing Genesis World Generation...")
    world = World()
    
    print("Spawning Generation Zero...")
    # Spawn 200 autonomous agents
    population = spawn_agents(world, 200)
    
    renderer = Renderer(world)
    running = True
    print("Simulation started. Press 'ESC' to exit.")
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                
        # 1. Update the world physics (food growth)
        world.step()
        
        # 2. Update all agent brains and remove the dead ones (Natural Selection)
        for agent in population:
            agent.step(world)
        population = [a for a in population if a.alive]
        
        # 3. Paint the new state to the screen
        renderer.draw(population) # We now pass the population to the renderer
        
        # Cap the framerate
        renderer.clock.tick(8)
        
    pygame.quit()

if __name__ == "__main__":
    main()