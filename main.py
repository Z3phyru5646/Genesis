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
        while True:
            rx = random.randint(0, world.width - 1)
            ry = random.randint(0, world.height - 1)
            # Make sure they spawn on dry, flat land
            if world.grid[rx][ry].is_walkable():
                # Let's bump this up to 20 tracked subjects!
                if i < 20:
                    agent_color = (255, 50, 200) # Neon Pink Tracker
                else:
                    agent_color = (255, 255, 255) # Standard White
                    
                agents.append(Agent(agent_id=i, x=rx, y=ry, color=agent_color))
                break
    return agents

def main():
    print("Initializing Genesis World Generation...")
    world = World()
    
    print("Spawning Generation Zero...")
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
        
        # 2. Update all agent brains and remove the dead ones
        for agent in population:
            agent.step(world)
        population = [a for a in population if a.alive]
        
        # 3. Paint the new state to the screen
        renderer.draw(population)
        
        # 4. Slow down time so we can observe the radar blips
        renderer.clock.tick(10) 
        
    pygame.quit()

if __name__ == "__main__":
    main()