from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional, List, TypedDict


class CortexError(Exception):
    """Базовая ошибка HF-CORTEX для Python."""


class StageError(CortexError):
    """Ошибка при выполнении конкретного stage."""


# ==== Протокольные типы (совместимы с JS-ядром HF-CORTEX) ====


class CortexRequest(TypedDict, total=False):
    app: str               # имя приложения
    flow: str              # имя флоу
    stage: Optional[str]   # конкретный этап (если нужно)
    context: Dict[str, Any]
    payload: Dict[str, Any]


class CortexResponse(TypedDict, total=False):
    ok: bool
    app: str
    flow: str
    stage: Optional[str]
    context: Dict[str, Any]
    result: Dict[str, Any]
    error: Optional[str]


@dataclass
class Context:
    """Контекст, который гуляет по стадиям флоу."""
    data: Dict[str, Any] = field(default_factory=dict)

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.data[key] = value


# handler: (context, payload) -> dict(result)
StageHandler = Callable[[Context, Dict[str, Any]], Dict[str, Any]]


@dataclass
class Flow:
    name: str
    stages: Dict[str, StageHandler] = field(default_factory=dict)
    order: List[str] = field(default_factory=list)

    def add_stage(self, name: str, handler: StageHandler) -> None:
        if name in self.stages:
            raise CortexError(f"Stage '{name}' already exists in flow '{self.name}'")
        self.stages[name] = handler
        self.order.append(name)

    def run(
        self,
        ctx: Context,
        payload: Dict[str, Any],
        stage: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Если указан конкретный stage — запускаем только его.
        Если нет — прогоняем все по порядку, собирая результаты.

        Возвращаемый формат ВСЕГДА: {stage_name: {...}}.
        """
        # Один конкретный stage
        if stage:
            if stage not in self.stages:
                raise StageError(f"Unknown stage '{stage}' in flow '{self.name}'")
            handler = self.stages[stage]
            stage_result = handler(ctx, payload)
            return {stage: stage_result}

        # Полный прогон флоу
        result: Dict[str, Any] = {}
        for st in self.order:
            handler = self.stages[st]
            stage_result = handler(ctx, payload)
            result[st] = stage_result
        return result


class CortexApp:
    """
    Ядро HF-CORTEX для Python:

    - регистрирует флоу и стадии;
    - принимает протокольный запрос и возвращает протокольный ответ;
    - по структуре JSON совместим с Node-версией HF-CORTEX.
    """

    def __init__(self, name: str):
        self.name = name
        self._flows: Dict[str, Flow] = {}

    # -------- API регистрации --------

    def register_flow(self, name: str) -> Flow:
        if name in self._flows:
            raise CortexError(f"Flow '{name}' already exists in app '{self.name}'")
        flow = Flow(name=name)
        self._flows[name] = flow
        return flow

    def get_flow(self, name: str) -> Flow:
        try:
            return self._flows[name]
        except KeyError:
            raise CortexError(f"Unknown flow '{name}' in app '{self.name}'")

    # Декоратор:
    # @app.flow("lead_sales")
    # @app.flow("lead_sales", stage="normalize")
    def flow(self, name: str, *, stage: Optional[str] = None):
        flow = self._flows.get(name)
        if flow is None:
            flow = self.register_flow(name)

        def decorator(handler: StageHandler) -> StageHandler:
            stage_name = stage or handler.__name__
            flow.add_stage(stage_name, handler)
            return handler

        return decorator

    # -------- Выполнение --------

    def run(self, request: CortexRequest) -> CortexResponse:
        app_name = request.get("app") or self.name
        if app_name != self.name:
            raise CortexError(f"App mismatch: got '{app_name}', expected '{self.name}'")

        flow_name = request.get("flow")
        if not flow_name:
            raise CortexError("Flow name is required")

        stage_name = request.get("stage")
        ctx_data = request.get("context") or {}
        payload = request.get("payload") or {}

        ctx = Context(data=ctx_data)

        try:
            flow = self.get_flow(flow_name)
            result = flow.run(ctx, payload, stage=stage_name)
            return {
                "ok": True,
                "app": self.name,
                "flow": flow_name,
                "stage": stage_name,
                "context": ctx.data,
                "result": result,
                "error": None,
            }
        except Exception as e:
            return {
                "ok": False,
                "app": self.name,
                "flow": flow_name,
                "stage": stage_name,
                "context": ctx.data,
                "result": {},
                "error": str(e),
            }
