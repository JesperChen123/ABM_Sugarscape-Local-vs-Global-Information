from pathlib import Path
import numpy as np
import mesa
from agents import SugarAgent
from mesa.discrete_space import OrthogonalVonNeumannGrid
from mesa.discrete_space.property_layer import PropertyLayer

class SugarScapeModel(mesa.Model):
    # calculate Gini coefficient, used in plot
    def calc_gini(self):
        agent_sugars = [a.sugar for a in self.agents]
        if len(agent_sugars) == 0 or sum(agent_sugars) == 0:
            return 0
        sorted_sugars = sorted(agent_sugars)
        n = len(sorted_sugars)
        x = sum(el * (n - ind) for ind, el in enumerate(sorted_sugars)) / (n * sum(sorted_sugars))
        return 1 + (1 / n) - 2 * x
    
    # Information Metrics
    def count_global_agents(self):
        """Count agents with global information."""
        return sum(1 for a in self.agents if a.has_global_info)
    
    def count_local_agents(self):
        """Count agents with only local information."""
        return sum(1 for a in self.agents if not a.has_global_info)
    
    def avg_sugar_global(self):
        """Calculate average sugar of global-info agents."""
        global_agents = [a for a in self.agents if a.has_global_info]
        if len(global_agents) == 0:
            return 0
        return sum(a.sugar for a in global_agents) / len(global_agents)
    
    def avg_sugar_local(self):
        """Calculate average sugar of local-info agents."""
        local_agents = [a for a in self.agents if not a.has_global_info]
        if len(local_agents) == 0:
            return 0
        return sum(a.sugar for a in local_agents) / len(local_agents)
    
    def survival_rate_global(self):
        """Calculate survival rate of global-info agents."""
        if self.initial_global_count == 0:
            return 0
        return self.count_global_agents() / self.initial_global_count
    
    def survival_rate_local(self):
        """Calculate survival rate of local-info agents."""
        if self.initial_local_count == 0:
            return 0
        return self.count_local_agents() / self.initial_local_count
    
    def count_population(self):
        """Track total population over time."""
        return len(self.agents)
    
    # Define initiation, inherit seed property from parent class
    def __init__(
        self,
        width=50,
        height=50,
        initial_population=200,
        endowment_min=25,
        endowment_max=50,
        metabolism_min=1,
        metabolism_max=5,
        vision_min=1,
        vision_max=5,
        # New Parameters for Global Information
        enable_global_info=True,
        pct_global_info=30,           # Percentage of agents with global info (0-100)
        global_bias=0.8,              # How strongly global agents prefer global max (0-1)
        seed=None
    ):
        super().__init__(rng=seed)
        # Instantiate model parameters
        self.width = width
        self.height = height
        # Store Global Information Settings
        self.enable_global_info = enable_global_info
        self.pct_global_info = pct_global_info / 100.0  # Convert to decimal
        self.global_bias = global_bias
        
        # Set model to run continuously
        self.running = True
        # Create grid
        self.grid = OrthogonalVonNeumannGrid(
            (self.width, self.height), torus=False, random=self.random
        )
        
        # Import sugar distribution from raster, define grid property
        self.sugar_distribution = np.genfromtxt(Path(__file__).parent / "sugar-map.txt")
        self.grid.add_property_layer(
            PropertyLayer.from_data("sugar", self.sugar_distribution)
        )

        # Create agents, give them random properties, and place them randomly on the map
        SugarAgent.create_agents(
            self,
            initial_population,
            self.random.choices(self.grid.all_cells.cells, k=initial_population),
            sugar=self.rng.integers(
                endowment_min, endowment_max, (initial_population,), endpoint=True
            ),
            metabolism=self.rng.integers(
                metabolism_min, metabolism_max, (initial_population,), endpoint=True
            ),
            vision=self.rng.integers(
                vision_min, vision_max, (initial_population,), endpoint=True
            ),
        )
        
        # Assign Global Information to Subset of Agents and randomly select agents to have global information
        all_agents = list(self.agents)
        num_global = int(len(all_agents) * self.pct_global_info)
        global_agents = self.random.sample(all_agents, num_global)
        
        for agent in global_agents:
            agent.has_global_info = True
        
        # Track initial counts for survival rate calculation
        self.initial_global_count = num_global
        self.initial_local_count = initial_population - num_global
        # Enhanced Data Collector with Information Metrics
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "Gini": self.calc_gini,
                "Population": self.count_population,
                # New metrics for information comparison
                "Global_Info_Count": self.count_global_agents,
                "Local_Info_Count": self.count_local_agents,
                "Avg_Sugar_Global": self.avg_sugar_global,
                "Avg_Sugar_Local": self.avg_sugar_local,
                "Survival_Rate_Global": self.survival_rate_global,
                "Survival_Rate_Local": self.survival_rate_local,
            },
        )
        self.datacollector.collect(self)
    
    # Sugar grows back at constant rate of 1, all agents move, 
    def step(self):
        self.grid.sugar.data = np.minimum(
            self.grid.sugar.data + 1, self.sugar_distribution
        )
        self.agents.shuffle_do("move")
        self.agents.shuffle_do("gather_and_eat")
        self.agents.shuffle_do("see_if_die")
        self.datacollector.collect(self)
