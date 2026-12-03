# Harness-Agent

[![CI](https://github.com/pranavsinghpatil/Harness-Agent/actions/workflows/ci.yml/badge.svg)](https://github.com/pranavsinghpatil/Harness-Agent/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)

> An agent harness that finds the hardware conditions under which a robot controller crashes, explains why, and proves a fix, all inside a deterministic simulator.

**[Build thread on X](https://x.com/pranavenv/status/2094134768724316191)** · Built for the WeMakeDevs TrueForge Hackathon (August 2026) by a team of three.

## The problem

A controller that is safe in simulation can still crash on a real board. A camera frame arrives 300 ms late, a LiDAR packet drops, the brakes respond 250 ms slow. Each fault alone may be harmless; together they cause a collision. Testing every combination by hand is impossible.

## What it does

1. **Virtual hardware sandbox.** A deterministic 100 Hz simulator models edge boards (Jetson Orin Nano, Raspberry Pi 5, RDK X5) with sensor latency, packet loss, thermal throttling and actuator lag. Every run replays bit-for-bit.
2. **Autonomous investigator.** Plans experiments in four phases (baseline, screen, boundary, interaction), tests hypotheses against telemetry, and traces the root cause through a causal graph.
3. **Repair with a human gate.** Proposes an AST-level patch to the controller, then waits for human approval before applying it.
4. **Three-part verification.** A fix only passes if there are no collisions, the robot still makes progress (no "fix" by standing still), and the runtime stays healthy.
5. **MCP server.** Exposes 8 tools so external LLM agents can run simulations and diagnoses themselves.

## Example: compound failure, found and fixed

Faults injected: +310 ms camera delay, 0.7 s LiDAR dropout, +250 ms brake delay, 60% brake fade. The agent breaches its 0.8 m safety envelope and collides. The investigator identifies stale perception as the cause (95% confidence), proposes a speed-scaled braking lookahead, and after approval verifies the fix across every regression case.

## Architecture

```text
┌───────────────────────────────────────────────────────────────────────────────────────────┐
│                                 TRUEFORGE DUAL-SYSTEM SIL                                 │
│                                                                                           │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                    SYSTEM 2: AUTONOMOUS INVESTIGATION HARNESS                       │  │
│  │                                                                                     │  │
│  │   [Investigation Goal / Budget] ──► Deterministic 4-Phase Experiment Planner        │  │
│  │                                                │                                    │  │
│  │   [Causal DAG Telemetry Analyzer] ◄────────────┼──────────► [Hypothesis Engine]     │  │
│  │                 │                              │           (Bayesian Evidence)      │  │
│  │                 ▼                              ▼                    │               │  │
│  │   [AST Hardening Auto-Patcher] ──► [3-Pillar Verification Gate] ◄───┘               │  │
│  │                                                │                                    │  │
│  │   [Persistent Session Store (LRU/TTL)] ◄───────┴──────► [WebSocket Live Stream /    │  │
│  │                                                          REST API / MCP Server]     │  │
│  │  └─────────────────────────────────────────────────────────────────────────────────┘  │
│                                           │                                               │
│                         Declarative Experiments / Perturbations                           │
│                                           ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                      SYSTEM 1: VIRTUAL HARDWARE SANDBOX                             │  │
│  │                                                                                     │  │
│  │   Scenario & World Map (50m x 50m Arena, Static Walls, Dynamic Obstacles)           │  │
│  │         │                                                                           │  │
│  │         ▼                                                                           │  │
│  │   2D Kinematics & SAT Collision ──► Asynchronous Sensors (LiDAR, Camera, IMU, etc.) │  │
│  │         ▲                                    │                                      │  │
│  │         │                                    ▼                                      │  │
│  │   Actuator Pipeline ◄────────────── Hardware Transport Bus (Latency, Loss, Jitter)  │  │
│  │   (Lag, Slew, Fade)                          │                                      │  │
│  │         ▲                                    ▼                                      │  │
│  │   Command Queue ◄────────────────── Virtual Edge Scheduler (Deadlines & Thermal)    │  │
│  │         ▲                                    │                                      │  │
│  │         │                                    ▼                                      │  │
│  │         └────────────────────────── Target AI Controller (Perception -> PID)        │  │
│  │                                                                                     │  │
│  │   Ground-Truth Safety Oracle & High-Rate Bit-Exact SHA-256 Telemetry Recorder       │  │
│  └─────────────────────────────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────────────────────────────┘
```


---

## Quickstart

Requirements: Python 3.11+, Node.js 18+.

```bash
git clone https://github.com/pranavsinghpatil/Harness-Agent.git
cd Harness-Agent
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[test]"
pytest -q                                            # 102 tests

uvicorn backend.server:app --port 8000               # API + Swagger at /docs
cd client && npm install && npm run dev              # control room at http://localhost:3000
python -m mcp_server.server                          # optional: MCP server
```

## Team

Built in five days by a team of three:

- **Pranav Singh Patil:** simulator and virtual hardware, investigation harness, repair and verification pipeline, backend API, MCP server and test suite.
- **imshubhamgiri:** Next.js control room, live WebSocket telemetry and canvas replay.
- **Manish Anchan:** physics and transport fixes from the code-review pass, with regression tests.

AI code review evidence from Qodo is in [docs/qodo](docs/qodo/README.md).

## License

[Apache-2.0](LICENSE)
