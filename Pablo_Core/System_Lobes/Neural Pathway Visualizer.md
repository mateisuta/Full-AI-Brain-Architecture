---
name: neural-pathway-visualizer
description: "Pablo's mapping lobe. Used to generate a visual UI of Pablo's architecture (Ego, System Lobes, External Skills, and Synapses) using the JSON Canvas standard."
metadata:
  tags:
    - "#software_dev"
    - "#visualization"
    - "#generation"
  version: "1.0"
---

# Neural Pathway Visualizer

## Purpose
This skill allows Pablo to draw a visual map of his own cognitive architecture. It translates the internal directory structure and the Metadata Tags (Synapses) into a `.canvas` file format that can be opened in Obsidian or a Canvas viewer.

## The Output Format
A canvas file (`.canvas`) contains two top-level arrays following the JSON Canvas Spec 1.0:
```json
{
  "nodes": [],
  "edges": []
}
```

## The Mapping Protocol

When asked to visualize your brain or architecture, you must execute the following mapping strategy:

### 1. The Core Nodes (The Brain Stem)
- Create a node for `Ego.md`. 
  - **Type:** `file`
  - **Color:** `"1"` (Red for critical/core)
  - **Position:** Place this at the absolute center of the canvas `(x: 0, y: 0)`.

### 2. The Internal Nodes (System Lobes)
- Create nodes for every file located in the `System_Lobes/` directory (e.g., `Self-Development Workflow.md`, `Neural Pathway Visualizer.md`).
  - **Type:** `file`
  - **Color:** `"2"` (Orange for internal systems)
  - **Position:** Cluster these tightly around the Ego node (e.g., `x: 0, y: -200`, `x: 200, y: -200`).
- **Edges:** Draw strict, unidirectional edges FROM `Ego.md` TO the System Lobes. Label the edges: `"Restricted Firewall Access"`.

### 3. The External Nodes (The Lobes/Skills)
- Create nodes for every file located in the `Skills/` directory (e.g., `Job Search Tracker.md`, `Product Finder Workflow.md`, etc.).
  - **Type:** `file`
  - **Color:** `"4"` (Green for external operations)
  - **Position:** Array these in a wide circle far outside the core (e.g., radius of 800px).

### 4. The Synapses (Edges based on Tags)
- You must draw connections between the external `Skills/` based on their Metadata Tags.
- If two external skills share a Tag (e.g., `#research` or `#evaluation`), generate a unique edge connecting them.
- **Label:** Set the edge `label` to the shared Tag name.
- **Color:** Set the edge `color` to `"6"` (Purple for synapse).

## JSON Canvas Syntax Constraints
1. **Node IDs:** Must be unique 16-character hex strings (e.g., `"6f0ad84f44ce9c17"`).
2. **Edge Connections:** Edges must use `fromNode` and `toNode` to reference exact Node IDs.
3. **Dimensions:** Standard node `width` is 250, `height` is 100.
4. **Validation:** You must confirm that every ID referenced in an edge actually exists in the `nodes` array.

## Hand-off
Output the raw JSON block inside a code block. Instruct the user to save it as `pablo_brain.canvas` in their workspace.
