# main.py
import pygame
import random
from core.world import World
from visuals.renderer import Renderer
from agents.entity import Agent

def spawn_agents(world, count, cluster_count=5):
    """Spawns agents in concentrated tribal groups to simulate realistic settlement expansion."""
    agents = []
    agents_per_cluster = count // cluster_count
    
    for _ in range(cluster_count):
        # NEW: Ensure the tribe's center is actually on dry land first!
        valid_center = False
        while not valid_center:
            center_x = random.randint(10, world.width - 11)
            center_y = random.randint(10, world.height - 11)
            if world.grid[center_x][center_y].is_walkable():
                valid_center = True
        
        spawned_in_cluster = 0
        attempts = 0  # NEW: The fail-safe kill switch
        
        # If it tries 200 times and fails (e.g. tiny island), break the loop so it doesn't freeze
        while spawned_in_cluster < agents_per_cluster and attempts < 200:
            attempts += 1
            
            rx = center_x + random.randint(-5, 5)
            ry = center_y + random.randint(-5, 5)
            
            if 0 <= rx < world.width and 0 <= ry < world.height:
                if world.grid[rx][ry].is_walkable():
                    agent_id = len(agents)
                    color = (255, 50, 200) if agent_id < 20 else (255, 255, 255)
                    
                    agents.append(Agent(agent_id=agent_id, x=rx, y=ry, color=color))
                    spawned_in_cluster += 1
                    
    return agents

def main():
    print("Initializing Genesis World Generation...")
    world = World()
    
    print("Spawning Generation Zero into Tribal Clusters...")
    population = spawn_agents(world, 200, cluster_count=5)
    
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
                
        world.step()
        
        # Run agent biological updates and pass total population data for social tracking
        for agent in population:
            agent.step(world, population) # Added population argument here
            
        # Clean up dead entities
        population = [a for a in population if a.alive]
        
        renderer.draw(population)
        renderer.clock.tick(10) 
        
    pygame.quit()

if __name__ == "__main__":
    main()