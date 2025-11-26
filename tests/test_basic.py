from hf_cortex import CortexApp, Context


def build_app() -> CortexApp:
    app = CortexApp(name="hf-test")

    @app.flow("demo")
    def first(ctx: Context, payload: dict) -> dict:
        ctx.set("x", payload.get("x", 0) + 1)
        return {"x": ctx.get("x")}

    @app.flow("demo")
    def second(ctx: Context, payload: dict) -> dict:
        x = ctx.get("x", 0)
        ctx.set("y", x * 2)
        return {"y": ctx.get("y")}

    return app


def test_full_flow():
    app = build_app()
    resp = app.run({
        "app": "hf-test",
        "flow": "demo",
        "context": {},
        "payload": {"x": 10},
    })

    assert resp["ok"] is True
    assert resp["result"]["first"]["x"] == 11
    assert resp["result"]["second"]["y"] == 22


def test_single_stage():
    app = build_app()
    resp = app.run({
        "app": "hf-test",
        "flow": "demo",
        "stage": "first",
        "context": {},
        "payload": {"x": 5},
    })

    assert resp["ok"] is True
    # важно: всегда {stage_name: {...}}
    assert "first" in resp["result"]
    assert resp["result"]["first"]["x"] == 6
