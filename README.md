
# HF-CORTEX Python SDK

> LEGACY ROZATTI PLATFORM NOTICE - 2026-05-09
>
> This repository is not the source of truth for Rozatti platform runtime,
> deployments, Bitrix Core automation, Reserve Hub transport, or Select/OEM
> integration work. Rozatti platform development now lives in
> `nemezida1337/rozatti-platform`.
>
> Keep package-level SDK work separate from platform runtime changes. Any
> Rozatti production change must be made through `rozatti-platform`.

**HF-CORTEX** — HyperFractal protocol and orchestration core for agents and LLM-driven business flows.

This repository contains the **Python implementation** of the HF-CORTEX core, fully compatible with the Node.js version (npm package `hf-cortex`).  
The SDK provides a unified, predictable protocol to describe and execute complex LLM/business pipelines in the format:

> **Application → Flow → Stages → Context → Result**

---

# English Version

## Key Concepts

### ✔ Unified Protocol
`CortexRequest` / `CortexResponse` use a strict, language‑independent structure:

- `app`
- `flow`
- `stage`
- `context`
- `payload`
- `result`
- `error`

This allows Python and Node.js HF-CORTEX nodes to communicate seamlessly.

### ✔ CortexApp
The main application container.  
Registers flows and their stages.

### ✔ Flow
An ordered chain of stages.  
Each stage is a simple Python function:

```python
@app.flow("lead_sales")
def detect_intent(ctx, payload):
    ...
```

### ✔ Context
A mutable context shared between stages — behaves like a dictionary with `.get()` and `.set()`.

### ✔ Unified result format  
Even when running a single stage, `result` is always:

```python
{"stage_name": {...}}
```

This makes logging, debugging, distributed execution and cross-language compatibility simpler.

---

## Installation (from source)

```bash
git clone https://github.com/nemezida1337/hf-cortex-python.git
cd hf-cortex-python

python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# Linux / macOS:
# source .venv/bin/activate

pip install -e .
```

Then you can import it:

```python
from hf_cortex import CortexApp, Context
```

---

## Quick Start (English)

```python
from hf_cortex import CortexApp, Context, CortexRequest

app = CortexApp(name="hf-rozatti-py")

@app.flow("lead_sales")
def normalize_query(ctx: Context, payload: dict) -> dict:
    text = str(payload.get("text", "")).strip().lower()
    ctx.set("normalized_text", text)
    return {"normalized_text": text}

@app.flow("lead_sales")
def detect_intent(ctx: Context, payload: dict) -> dict:
    text = ctx.get("normalized_text", "")
    intent = "parts_request" if "vin" in text else "smalltalk"
    ctx.set("intent", intent)
    return {"intent": intent}

req: CortexRequest = {
    "app": "hf-rozatti-py",
    "flow": "lead_sales",
    "context": {},
    "payload": {"text": "Need original filter for VIN WDD123..."},
}

resp = app.run(req)
print(resp)
```

---

## Example Response

```python
{
  "ok": True,
  "app": "hf-rozatti-py",
  "flow": "lead_sales",
  "context": {
    "normalized_text": "...",
    "intent": "parts_request"
  },
  "result": {
    "normalize_query": {"normalized_text": "..."},
    "detect_intent": {"intent": "parts_request"},
  },
  "error": None
}
```

---

# API Overview

## CortexApp
Main entry point for registering flows and executing requests.

```python
app = CortexApp(name="hf-demo")
```

## Flow Registration

```python
@app.flow("my_flow")
def step1(ctx, payload):
    return {}
```

## Running a Flow

```python
resp = app.run({
    "app": "hf-demo",
    "flow": "my_flow",
    "context": {},
    "payload": {...},
})
```

---

# Tests

The repository includes a smoke test:

```bash
pytest tests/
```

---

# Roadmap

- Pydantic v2 models for strict request/response validation  
- Async flows (`async def` stages)  
- FastAPI-based HTTP runtime  
- Worker‑node mode for HF‑OS / HF‑IS  
- Advanced logging + traces  

---

# License

MIT License. See `LICENSE` for details.

---

# Author

This project is created and maintained by:

**Alexander Mozhanov (nemezida1337)**  
Founder of **HF-Technologies**, creator of:  
HF-CORTEX / HF-IS / HF-OS / HF-Math / HF-Solar / HF-CE  

