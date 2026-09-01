from fastapi import FastAPI
import logging
from fastapi.responses import JSONResponse
from src.schemas.models import GateEvaluateRequest, GateVerdict
from src.gate.engine import FinancialGateEngine, HeuristicRedTeamEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Kelan Gate Engine API")

# Initialize Gate Engine with heuristic stub for now
gate_engine = FinancialGateEngine(HeuristicRedTeamEngine())

@app.post("/api/v1/gate/evaluate", response_model=GateVerdict)
async def evaluate_gate(request: GateEvaluateRequest) -> GateVerdict:
    try:
        verdict = gate_engine.evaluate(request)
        return verdict
    except Exception as e:
        logger.error(f"HTTP Layer unhandled exception: {e}", exc_info=True)
        # Fail-closed guarantee at the HTTP layer
        return GateVerdict(
            verdict="ESCALATE",
            policy_rule_triggered="SYSTEM_FAILURE",
            reason="An unhandled exception occurred in the API layer. Failing closed."
        )
