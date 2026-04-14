import math
from mesa.discrete_space import CellAgent

# Get distance between two cells
def get_distance(cell_1, cell_2):
    x1, y1 = cell_1.coordinate
    x2, y2 = cell_2.coordinate
    dx = x1 - x2
    dy = y1 - y2
    return math.sqrt(dx**2 + dy**2)

class SugarAgent(CellAgent):
    # Initiate agent, inherit model property from parent class
    def __init__(self, model, cell, sugar=0, metabolism=0, vision=0):
        super().__init__(model)
        # Set variable traits based on model parameters
        self.cell = cell
        self.sugar = sugar
        self.metabolism = metabolism
        self.vision = vision
        self.has_global_info = False
    # Find Global Sugar Maximum
    def get_global_max_cell(self):
        """
        Find the cell with the highest sugar on the entire map.
        
        Returns the cell with maximum sugar that is currently empty.
        """
        all_cells = self.model.grid.all_cells.cells
        
        # Find empty cells with their sugar values
        empty_cells_sugar = [
            (cell, cell.sugar)
            for cell in all_cells
            if cell.is_empty
        ]
        
        if not empty_cells_sugar:
            return None
        
        # Find maximum sugar value
        max_sugar = max(s for _, s in empty_cells_sugar)
        
        # Get all cells with maximum sugar
        max_cells = [cell for cell, s in empty_cells_sugar if math.isclose(s, max_sugar)]
        
        # Return the closest one
        if max_cells:
            min_dist = min(get_distance(self.cell, c) for c in max_cells)
            closest = [c for c in max_cells if math.isclose(get_distance(self.cell, c), min_dist, rel_tol=1e-02)]
            return self.random.choice(closest)
        
        return None

    def move_toward_global_max(self):
        """
        Move toward the global sugar maximum.
        
        Since agents can only move within their vision range per step,
        this method finds the best cell within vision that gets the agent
        closer to the global maximum.
        
        Returns True if successfully moved toward global max, False otherwise.
        """
        global_max_cell = self.get_global_max_cell()
        
        if global_max_cell is None:
            return False
        
        # Get cells within vision range
        possibles = [
            cell
            for cell in self.cell.get_neighborhood(self.vision, include_center=True)
            if cell.is_empty
        ]
        
        if not possibles:
            return False
        
        # Find the cell that minimizes distance to global maximum, but also consider sugar value
        best_cell = None
        best_score = float('-inf')
        
        for cell in possibles:
            dist_to_global = get_distance(cell, global_max_cell)
            sugar_at_cell = cell.sugar
            
            max_possible_dist = math.sqrt(self.model.width**2 + self.model.height**2)
            dist_score = (max_possible_dist - dist_to_global) / max_possible_dist
            
            # Combined score: sugar value + distance bonus
            score = sugar_at_cell + (dist_score * 2)  # Weight distance toward global max
            
            if score > best_score:
                best_score = score
                best_cell = cell
        
        if best_cell:
            self.cell = best_cell
            return True
        
        return False

    # Define movement action
    def move(self):
        # Check if agent has global information and should use it
        if self.has_global_info and self.model.enable_global_info:
            # With probability global_bias, use global information
            if self.random.random() < self.model.global_bias:
                if self.move_toward_global_max():
                    return
        
        # Determine currently empty cells within line of sight
        possibles = [
            cell
            for cell in self.cell.get_neighborhood(self.vision, include_center=True)
            if cell.is_empty 
        ]
        # Determine how much sugar is in each possible movement target
        sugar_values = [
            cell.sugar
            for cell in possibles
        ]
        # Calculate the maximum possible sugar value in possible targets
        max_sugar = max(sugar_values)
        candidates_index = [
            i for i in range(len(sugar_values)) if math.isclose(sugar_values[i], max_sugar)
        ]
        # Indentify cell with maximum possible sugar
        candidates = [
            possibles[i]
            for i in candidates_index
        ]
        # Find the closest cells with maximum possible sugar
        min_dist = min(get_distance(self.cell, cell) for cell in candidates)
        final_candidates = [
            cell
            for cell in candidates
            if math.isclose(get_distance(self.cell, cell), min_dist, rel_tol=1e-02)
        ]
        self.cell = self.random.choice(final_candidates)
    
    # consume sugar in current cell, depleting it, then consume metabolism
    def gather_and_eat(self):
        self.sugar += self.cell.sugar
        self.cell.sugar = 0
        self.sugar -= self.metabolism
    
    # If an agent has zero or negative sugar, it dies and is removed from the model
    def see_if_die(self):
        if self.sugar <= 0:
            self.remove()
