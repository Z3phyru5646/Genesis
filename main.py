# main.py
import pygame
import pygame_gui
import random
from core.world import World
from visuals.renderer import Renderer
from agents.entity import Agent

def spawn_agents(world, count, cluster_count=5):
    """Spawns agents in concentrated tribal groups to simulate realistic settlement expansion."""
    agents = []
    agents_per_cluster = count // cluster_count
    
    for _ in range(cluster_count):
        valid_center = False
        while not valid_center:
            center_x = random.randint(10, world.width - 11)
            center_y = random.randint(10, world.height - 11)
            if world.grid[center_x][center_y].is_walkable():
                valid_center = True
        
        spawned_in_cluster = 0
        attempts = 0  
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
    pygame.init()
    
    # Grid dimensions mapped to tile size
    TILE_SIZE = 12
    SIM_WIDTH = 80 * TILE_SIZE
    SIM_HEIGHT = 60 * TILE_SIZE
    PANEL_WIDTH = 250
    
    # Set display mode to accommodate side control deck layout
    window_surface = pygame.display.set_mode((SIM_WIDTH + PANEL_WIDTH, SIM_HEIGHT))
    pygame.display.set_caption("Genesis Engine: Hyperparameter Control Room")
    
    world = World()
    population = spawn_agents(world, 200, cluster_count=5)
    renderer = Renderer(world)
    
    # Initialize the UI Manager on the extended viewport
    ui_manager = pygame_gui.UIManager((SIM_WIDTH + PANEL_WIDTH, SIM_HEIGHT))
    
    # ------------------ UI SLIDER CONFIGURATIONS ------------------
    # Slider A: Controls environmental resource generation speed
    regrowth_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect((SIM_WIDTH + 10, 20), (230, 20)),
        text="Resource Regrowth Rate", manager=ui_manager
    )
    regrowth_slider = pygame_gui.elements.UIHorizontalSlider(
        relative_rect=pygame.Rect((SIM_WIDTH + 10, 45), (230, 30)),
        start_value=1.0, value_range=(0.0, 2.0), manager=ui_manager
    )
    
    # Slider B: Controls survival pressure limits before combat acts activate
    desperation_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect((SIM_WIDTH + 10, 95), (230, 20)),
        text="Combat Desperation Threshold", manager=ui_manager
    )
    desperation_slider = pygame_gui.elements.UIHorizontalSlider(
        relative_rect=pygame.Rect((SIM_WIDTH + 10, 120), (230, 30)),
        start_value=75.0, value_range=(50.0, 100.0), manager=ui_manager
    )
    
    # Metric Display readout panel
    stats_label = pygame_gui.elements.UITextBox(
        html_text="<b>Civilization Telemetry</b><br>Population: 200",
        relative_rect=pygame.Rect((SIM_WIDTH + 10, 180), (230, 120)),
        manager=ui_manager
    )
    # -------------------------------------------------------------

    clock = pygame.time.Clock()
    running = True
    
    while running:
        time_delta = clock.tick(10) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
                
            # Direct UI interface inputs to manager processing
            ui_manager.process_events(event)
            
        # Extract live slider layout positions into core simulation memory
        world.regrowth_rate = regrowth_slider.get_current_value()
        world.desperation_threshold = desperation_slider.get_current_value()
        
        # Engine Logic Cycles
        world.step()
        for agent in population:
            agent.step(world, population)
        population = [a for a in population if a.alive]
        
        # Dynamically refresh telemetry status readouts inside display dock
        stats_label.set_text(
            f"<b>Civilization Telemetry</b><br>"
            f"Population: {len(population)}<br>"
            f"Regrowth Scale: {world.regrowth_rate:.1f}x<br>"
            f"Aggro Level: {world.desperation_threshold:.1f}"
        )
        
        # Render Sequence split across map grid and sidebar panel bounding frames
        window_surface.fill((0, 0, 0))
        renderer.draw(population) # Render map on left
        
        ui_manager.update(time_delta)
        ui_manager.draw_ui(window_surface) # Render control dashboard layer
        
        pygame.display.update()
        
    pygame.quit()

if __name__ == "__main__":
    main()