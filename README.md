# Generative Agent Simulation: A Dual-System Cognitive Architecture

## Abstract
This project implements a multi-agent simulation bridging traditional game engine mechanics with real-time Large Language Model (LLM) inference. The architecture models autonomous entities using a dual-system cognitive framework inspired by human psychology: a fast, heuristic-based "System 1" for standard spatial and biological operations, and a slow, deliberative "System 2" powered by cloud-based LLMs for complex social negotiations and conflict resolution.

## Core Architecture

### 1. System 1: The Heuristic Engine
The baseline simulation runs at 60 frames per second using Pygame. It dictates the agents' continuous operations without requiring external API calls.
* **Spatial Navigation:** Agents employ stochastic movement algorithms with boundary wrap-around and collision physics.
* **Biological Decay:** Entities possess a deterministic hunger metric that linearly increases over time, triggering state changes.
* **Autonomous Foraging:** An environmental loop regenerates resources (grass) dynamically. Agents utilize Euclidean distance calculations to detect and consume these resources, resetting their biological decay metrics via local computation.

### 2. System 2: The Cognitive Override (LLM Bridge)
When two highly motivated agents (defined by crossing a specific hunger threshold) intersect spatially, the localized physics engine pauses to invoke the cognitive override.
* **State Extraction:** The engine compiles a snapshot of both agents, extracting current health, hunger, and directed relationship metrics.
* **Cloud Inference:** This structured data is injected into a prompt and transmitted to a cloud-based LLM via the Groq LPU API.
* **Deterministic Parsing:** The LLM's natural language output is parsed for definitive behavioral commands (`SHARE`, `ATTACK`, or `IGNORE`). These commands directly mutate the local engine variables, deducting health for combat or transferring resources for alliances.

### 3. Directed Social Memory (The Ledger)
Agents do not exist in a stateless environment. Each entity maintains an internal directed graph representing its social ledger:
* `trust_matrix`: A dynamic metric dictating the likelihood of resource sharing.
* `fear_matrix`: A localized variable updated strictly through combat interactions, serving as a deterrent in future spatial overlaps.

### 4. Concurrency and Rate-Limit Mitigation
To prevent API exhaustion and simulation blocking during agent clustering, a **Social Refractory Period** (Cooldown) is implemented. Following an LLM query, involved entities are subjected to a frame-locked cooldown (e.g., 180 frames / 3 seconds), temporarily disabling their System 2 triggers while permitting standard System 1 foraging.

## Technical Specifications
* **Language:** Python 3.10+
* **Rendering Environment:** Pygame 2.6+
* **Inference Engine:** Groq API (Configured for ultra-low latency LPU execution)
* **Tested Models:** `openai/gpt-oss-20b`, `llama3-8b`

## Installation and Execution

### Prerequisites
Ensure Python 3.10 or higher is installed on your local machine.

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR-USERNAME/genesis.git](https://github.com/YOUR-USERNAME/genesis.git)
   cd genesis
