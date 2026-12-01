# Harness-Agent

[![Tests](https://img.shields.io/badge/tests-102%20passed-brightgreen.svg)](https://github.com/pranavsinghpatil/Harness-Agent/actions)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%2016-black?logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![MCP](https://img.shields.io/badge/MCP-8%20tools-orange)](https://modelcontextprotocol.io/)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](./LICENSE)

A dual-system Software-in-the-Loop (SIL) reliability laboratory for autonomous agents. It bridges simulated intelligence and physical execution by pairing a **deterministic 100 Hz virtual hardware sandbox** with an **autonomous Bayesian reliability investigator** that discovers hidden failure modes, traces root causes, synthesizes patches, and enforces human-in-the-loop authorization before applying any fix.

The core problem: autonomous agents pass software simulations but fail in physical deployments because of hardware non-idealities — transport jitter, thermal throttling, actuator lag, and compound multi-fault interactions that only emerge when perturbations combine. This system makes those failure conditions reproducible, diagnosable, and patchable.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│                     SYSTEM 2: INVESTIGATION HARNESS                      │
│                                                                          │
│  [Goal / Budget] ──► 4-Phase Experiment Planner                          │
│                              │                                           │
│  [Causal DAG Analyzer] ◄─────┼──────► [Bayesian Hypothesis Engine]       │
│           │                  │                 │                         │
│           ▼                  ▼                 ▼                         │
│  [AST Auto-Patcher] ──► [3-Pillar Verification Gate]                     │
│                              │                                           │
│  [Session Store (LRU/TTL)] ◄─┴──► [WebSocket Stream / REST / MCP]        │
└──────────────────────────────────────────────────────────────────────────┘
                                │
                  Declarative perturbations / experiments
                                ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                     SYSTEM 1: VIRTUAL HARDWARE SANDBOX                   │
│                                                                          │
│  Scenario (50m arena, static walls, dynamic obstacles)                   │
│       │                                                                  │
│       ▼                                                                  │
│  2D Kinematics + SAT Collision ──► Async Sensors (LiDAR, Camera, IMU)    │
│       ▲                                     │                            │
│       │                                     ▼                            │
│  Actuator Pipeline ◄────────── Hardware Transport Bus (latency, jitter)  │
│  (lag, slew, brake fade)                    │                            │
│       ▲                                     ▼                            │
│  Command Queue ◄────────────── Virtual Edge Scheduler (deadlines, thermal)│
│       ▲                                     │                            │
│       └───────────────────────── Target AI Controller (perception → PID) │
│                                                                          │
│  Safety Oracle + SHA-256 bit-exact telemetry recorder                   │
└──────────────────────────────────────────────────────────────────────────┘
```

**System 1** is a discrete 100 Hz simulation with seed-isolated PRNGs providing SHA-256-verified bit-exact replay. It implements a kinematic bicycle model, Separating Axis Theorem collision geometry, thermal ODE simulation (throttles at 85°C), FIFO/priority CPU schedulers, and a full hardware transport bus with configurable latency, jitter, and packet loss.

**System 2** orchestrates a 4-phase experiment plan (Baseline → Screen → Boundary → Interaction), runs Bayesian hypothesis falsification across the results, builds a backward causal DAG to explain why the agent failed, and synthesizes an AST-rewritten patch. The patch is held at `AWAITING_APPROVAL` until a human reviews the diff and provides cryptographic authorization.

**3-Pillar Verification Gate** (required before certifying any repair):
1. Zero collisions and minimum clearance maintained under all hardware delay faults
2. Active mission traversal (Δdistance > 0.5m) — rejects trivial static stalls as false passes
3. Zero exceptions, deadline crashes, or memory queue overflows

---

## Setup

**Prerequisites:** Python 3.11+, Node.js 18+

```bash
git clone https://github.com/pranavsinghpatil/Harness-Agent.git
cd Harness-Agent

python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

pip install -e .
```

Configure environment:
```bash
cp .env.example .env
# Edit .env — set GROQ_API_KEY (or see .env.example for alternative providers)
```

---

## Running

**Terminal 1 — backend:**
```bash
uvicorn backend.server:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — frontend:**
```bash
cd client && npm install && npm run dev
```

**Terminal 3 — MCP server** (optional, for LLM tool use):
```bash
python -m mcp_server.server
```

Open `http://localhost:3000` for the investigation control panel.
Swagger: `http://localhost:8000/docs`

---

## Tests

```bash
pytest tests/ -v
```

102 tests covering unit (sandbox physics, sensor models, fault injection), integration (full investigation loop), determinism (SHA-256 replay verification), and MCP contract (JSON-RPC 2.0 schema compliance).

---

## Failure Scenarios

**Nominal baseline** (`showcase_normal_baseline`): unperturbed hardware, 50m arena with a crossing obstacle. Agent maintains >1.5m clearance throughout. Expected: SAFE.

**Compound perturbation failure** (`showcase_perturbed_failure`): +310ms camera transport delay, 0.7s LiDAR dropout, +250ms brake delay, 60% brake fade applied simultaneously. Stale observations cause late actuation; clearance breached. System 2 raises the "stale observation" hypothesis at 95% confidence, traces the causal DAG, synthesizes a speed-scaled lookahead brake patch, requests human authorization, and verifies the fix across all regression cases.

This demonstrates why compound faults matter: each individual perturbation alone stays within safe bounds. The failure only emerges from the interaction.

---

## MCP Tools (8 exposed)

The `mcp_server/server.py` implements a stdio JSON-RPC 2.0 MCP server. External LLMs and agent swarms can:
- Inspect hardware profiles and scenario configurations
- Run nominal and perturbed simulations
- Query investigation session state and telemetry
- Trigger closed-loop diagnosis and repair workflows
- Poll the authorization gate

---

## Directory Structure

```
sandbox/          System 1 — virtual hardware simulation
  core/           Discrete clock, priority event queue, PRNG domains
  world/          2D geometry (SAT polygons), maps, obstacles
  physics/        Kinematic bicycle model, Symplectic Euler integration
  sensors/        LiDAR, Camera, IMU, Encoder, GPS models
  transport/      Hardware bus: latency, jitter, FIFO queues, packet loss
  hardware/       Virtual edge scheduler, deadlines, thermal ODE
  actuators/      Mechanical lag, steering slew rate, brake fade
  faults/         Declarative fault injection engine
  safety/         Ground-truth safety oracle
  telemetry/      High-rate frame recorder, deterministic replayer

harness/          System 2 — autonomous investigation harness
  investigator.py     AutonomousInvestigator multi-experiment loop
  planning.py         4-Phase experiment planner
  hypotheses.py       Bayesian hypothesis engine
  diagnostics.py      Causal DAG analyzer
  patcher.py          AST-based controller patch synthesizer
  evaluator.py        ReliabilityEvaluationLoop

backend/          FastAPI backend + WebSocket streaming
mcp_server/       MCP server (8 tools, stdio JSON-RPC 2.0)
client/           Next.js 16 investigation control panel
target_agents/    Target autonomous controller implementations
scenarios/        Declarative YAML/JSON scenario templates
tests/            102 tests (unit, integration, determinism, MCP contract)
```

---

## Limitations

- The virtual sandbox is a 2D kinematic model — it approximates but does not replace 3D physics or hardware-in-the-loop testing.
- The AST patcher operates on specific controller patterns (speed scaling, lookahead adjustments). Novel failure modes requiring structural controller rewrites are outside its synthesis scope.
- Determinism guarantees apply within a single Python runtime version; cross-version replay is not guaranteed due to floating-point implementation differences.
- The MCP server uses stdio transport; network transport requires additional configuration.
