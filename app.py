from model import SugarScapeModel
from mesa.visualization import Slider, SolaraViz, make_plot_component
from mesa.visualization.components.matplotlib_components import make_mpl_space_component
from mesa.visualization.components import AgentPortrayalStyle, PropertyLayerStyle

# Agent Portrayal Based on Information Type
def agent_portrayal(agent):
    """
    - GREEN: Global information agents (know where best sugar is)
    - PURPLE: Local information agents (only see within vision)
    """
    if hasattr(agent, 'has_global_info') and agent.has_global_info:
        color = "green"
    else:
        color = "purple"
    
    return AgentPortrayalStyle(
        color=color,
        marker="o",
        size=10,
    )

# Define map portrayal, with yellower squares having more sugar than white squares
def propertylayer_portrayal(layer):
    return PropertyLayerStyle(
        color="yellow", alpha=0.8, colorbar=True, vmin=0, vmax=10
    )
sugarscape_space = make_mpl_space_component(
    agent_portrayal=agent_portrayal,
    propertylayer_portrayal=propertylayer_portrayal,
    post_process=None,
    draw_grid=False,
)

# Gini plot
GiniPlot = make_plot_component("Gini")

# New Plots for Information Comparison
# Plot showing count of global vs local agents over time
AgentCountPlot = make_plot_component(
    {"Global_Info_Count": "green", "Local_Info_Count": "purple"}
)

# Plot comparing average sugar by information type
AvgSugarPlot = make_plot_component(
    {"Avg_Sugar_Global": "green", "Avg_Sugar_Local": "purple"}
)

# Plot showing survival rates by type
SurvivalPlot = make_plot_component(
    {"Survival_Rate_Global": "green", "Survival_Rate_Local": "purple"}
)

# Plot showing population over time
PopulationPlot = make_plot_component("Population")

# Define variable model parameters
model_params = {
    "seed": {
        "type": "InputText",
        "value": 42,
        "label": "Random Seed",
    },
    "width": 50,
    "height": 50,
    "initial_population": Slider(
        "Initial Population", value=200, min=50, max=500, step=10
    ),
    # Agent endowment parameters
    "endowment_min": Slider("Min Initial Endowment", value=25, min=5, max=30, step=1),
    "endowment_max": Slider("Max Initial Endowment", value=50, min=30, max=100, step=1),
    # Metabolism parameters
    "metabolism_min": Slider("Min Metabolism", value=1, min=1, max=3, step=1),
    "metabolism_max": Slider("Max Metabolism", value=5, min=3, max=8, step=1),
    # Vision parameters
    "vision_min": Slider("Min Vision", value=1, min=1, max=3, step=1),
    "vision_max": Slider("Max Vision", value=5, min=3, max=8, step=1),

    # Global Information Parameters
    "enable_global_info": {
        "type": "Checkbox",
        "value": True,
        "label": "Enable Global Information (Green=Global, Purple=Local)",
    },
    "pct_global_info": Slider(
        "% Agents with Global Info", value=30, min=0, max=100, step=10
    ),
    "global_bias": Slider(
        "Global Info Bias Strength", value=0.8, min=0.0, max=1.0, step=0.1
    ),
}

# Instantiate model
model = SugarScapeModel()

# Define all aspects of page
page = SolaraViz(
    model,
    components=[
        sugarscape_space,
        GiniPlot,
        AgentCountPlot,    # Shows global vs local counts
        AvgSugarPlot,      # Shows average sugar by type
    ],
    model_params=model_params,
    name="Sugarscape: Local vs Global Information",  # Updated title
    play_interval=150,
)

page
