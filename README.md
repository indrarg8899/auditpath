# AuditPath

Multi-agent Solidity smart-contract auditor, powered by Xiaomi MiMo V2.5 Pro.

## What It Solves

Smart contract exploits cost the industry $2B+ in 2026 and most started as findings that static analyzers (Slither, Mythril) flagged but a human auditor either missed or mis-classified. Manual audits cost $50k+ and take weeks. AuditPath replaces the first audit pass with 5 cooperating agents — static analysis, simulation, MiMo reasoning, severity scoring, report drafting — that produce a complete audit report in minutes with explicit reasoning for every finding.

## Architecture

```
┌──────────┐  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌──────────┐
│  Slicer  │→ │  Simulato│→ │ MiMo Reasoner│→ │  Triage  │→ │  Reporter│
│          │  │          │  │ (long-chain) │  │          │  │          │
└──────────┘  └──────────┘  └──────────────┘  └──────────┘  └──────────┘
     │             │                │               │             │
     └─────────────┴────────────────┴───────────────┴─────────────┘
                        shared event bus
```

### Agent Roles

| Agent | Job | Model |
|-------|-----|-------|
| Slicer | Parse Solidity source, build AST + call graph, segment by contract/function | rule-based |
| Simulator | Run forking testnet (Anvil) with known exploit primitives (re-entrancy harness, oracle flash, allowance abuse) | deterministic |
| MiMo Reasoner | Long-chain reasoning over slice + simulator output, classify finding (true positive vs false positive) with explicit chain of evidence | **MiMo V2.5 Pro** |
| Triage | Apply severity matrix (impact × likelihood × asset-at-risk), assign critical/high/med/low/info | deterministic |
| Reporter | Draft markdown audit report with title, description, PoC, recommended fix per finding | small LLM |

## Why MiMo

The Reasoner agent runs **long-chain CoT** for every event. Concretely:

1. **Reachability check** — reason about whether the flagged path is actually reachable from a public entry point given access controls
2. **Economic feasibility** — estimate the attacker's capital requirement and gas cost, drop findings where attack > reward
3. **False-positive search** — explicitly search for compensating controls (reentrancy guard, pausable, timelock) before promoting a finding
4. **Fix synthesis** — produce a concrete code-level fix tied to the vulnerability class

MiMo handles the reasoning chain end-to-end in a single inference pass.

## Stack

- Python 3.12, asyncio
- py-solc-x + slither-analyzer for static analysis
- Anvil (Foundry) for simulation forks
- Xiaomi MiMo V2.5 Pro via OpenAI-compatible endpoint
- Markdown + Jinja2 for report templating

## Status

- ✅ Core pipeline: production
- 🟡 MiMo Reasoner: integrated, A/B testing against rule-based baseline
- 🔜 Public dashboard: pending validation suite

## Quick Start

```bash
git clone https://github.com/indrarg8899/auditpath
cd auditpath
pip install -r requirements.txt
cp .env.example .env  # add MIMO_API_KEY and provider keys
python -m auditpath.run --mode audit
```

## License

MIT
