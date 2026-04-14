# Sugarscape: Local vs Global Information

## Project Description

This project extends the classic Sugarscape agent-based model by introducing information asymmetry. In the original model, all agents make decisions based only on local information within their vision range. In this version, some agents have access to global information about where the highest sugar is located.

The goal of this project is to study how differences in information affect:
- Wealth accumulation (sugar)
- Survival of agents
- Inequality (Gini coefficient)

---

## Modification

The main modification is the introduction of two types of agents:

- **Local-information agents**  
  Follow the original Sugarscape rule and only use nearby information.

- **Global-information agents**  
  Have access to global information and can move toward the highest sugar on the map.

---

## Files

- `agents.py`  
  Defines agent behavior, including movement, sugar collection, and the modified global-information decision rule.

- `model.py`  
  Defines the Sugarscape model, initializes agents, and collects data such as Gini coefficient, population, and average sugar.

- `app.py`  
  Runs the simulation with a graphical interface using Mesa and Solara.

- `README.md`  
  Project description.