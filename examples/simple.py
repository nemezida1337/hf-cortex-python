from hf_cortex import CortexApp, Context, CortexRequest

app = CortexApp(name="hf-rozatti-py")


@app.flow("lead_sales")
def normalize_query(ctx: Context, payload: dict) -> dict:
    """Нормализуем текст от клиента."""
    text = str(payload.get("text", "")).strip()
    normalized = text.lower()

    ctx.set("raw_text", text)
    ctx.set("normalized_text", normalized)

    return {"normalized_text": normalized}


@app.flow("lead_sales")
def detect_intent(ctx: Context, payload: dict) -> dict:
    """Очень простой детект намерения (заглушка)."""
    norm = ctx.get("normalized_text", "")
    if "vin" in norm or "вин" in norm or "запчаст" in norm:
        intent = "parts_request"
    else:
        intent = "smalltalk"

    ctx.set("intent", intent)
    return {"intent": intent}


if __name__ == "__main__":
    req: CortexRequest = {
        "app": "hf-rozatti-py",
        "flow": "lead_sales",
        "context": {},
        "payload": {
            "text": "Привет, нужен оригинальный фильтр по VIN WDD123..."
        },
    }

    resp = app.run(req)
    print(resp)
