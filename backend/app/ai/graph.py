import asyncio
from decimal import Decimal
from typing import Any, TypedDict
from uuid import UUID

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.agents.comparison_agent import run_supplier_comparison_agent
from app.ai.agents.policy_agent import run_policy_verification_agent
from app.ai.tool_guard import ToolExecutionContext
from app.ai.tools import invoke_tool
from app.core.config import get_settings
from app.models.purchase_request import PRStatus, PurchaseRequest
from app.models.quotation import ExtractionStatus
from app.models.workflow import (
    WorkflowRun,
    WorkflowRunStatus,
    WorkflowStep,
    WorkflowStepStatus,
    utcnow,
)
from app.repositories.quotation_repo import QuotationRepository
from app.services.pricing_engine import ScoringWeightsConfig

STAGE_ORDER: dict[str, int] = {
    "document_extraction": 1,
    "policy_verification": 2,
    "supplier_comparison": 3,
    "deterministic_scoring_and_draft": 4,
    "hitl_approval": 5,
}


class ProcurementGraphState(TypedDict, total=False):
    workflow_run_id: str
    organization_id: str
    user_id: str
    user_role: str
    purchase_request_id: str
    weights: dict[str, Any]
    extracted_quotations: list[dict[str, Any]]
    policy_result: dict[str, Any]
    comparison_result: dict[str, Any]
    draft_po_payload: dict[str, Any]
    final_recommendation: dict[str, Any]
    hitl_decision: dict[str, Any]


class SimulatedStageFailureError(RuntimeError):
    """Raised when simulate_fail_stage matches the executing stage for recovery testing."""


_memory_checkpointer = MemorySaver()


def get_langgraph_checkpointer():
    """Return PostgresSaver for PostgreSQL or MemorySaver for SQLite test runs."""
    settings = get_settings()
    if settings.DATABASE_URL.startswith("postgresql"):
        try:
            from langgraph.checkpoint.postgres import PostgresSaver

            conn_str = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
            saver_cm = PostgresSaver.from_conn_string(conn_str)
            saver = saver_cm.__enter__()
            saver.setup()
            return saver
        except Exception:
            return _memory_checkpointer
    return _memory_checkpointer


def _get_step(db: Session, run_id: UUID, stage_name: str) -> WorkflowStep:
    step = db.execute(
        select(WorkflowStep).where(
            WorkflowStep.workflow_run_id == run_id,
            WorkflowStep.stage_name == stage_name,
        )
    ).scalar_one()
    return step


def _build_graph(db: Session, ctx: ToolExecutionContext, db_lock: asyncio.Lock):
    run_id = ctx.workflow_run_id
    assert run_id is not None

    async def node_document_extraction(state: ProcurementGraphState) -> dict[str, Any]:
        stage = "document_extraction"
        async with db_lock:
            run = db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id)).scalar_one()
            step = _get_step(db, run_id, stage)
            if step.status == WorkflowStepStatus.COMPLETED and step.output_json:
                return {"extracted_quotations": step.output_json["quotations"]}

            run.current_stage = stage
            step.status = WorkflowStepStatus.RUNNING
            step.attempt_count += 1
            step.started_at = utcnow()
            step.error_message = None
            db.commit()

            if run.simulate_fail_stage == stage:
                msg = f"Simulated failure at stage '{stage}'."
                step.status = WorkflowStepStatus.FAILED
                step.error_message = msg
                step.completed_at = utcnow()
                run.status = WorkflowRunStatus.FAILED
                run.error_message = msg
                db.commit()
                raise SimulatedStageFailureError(msg)

            pr_id = UUID(state["purchase_request_id"])
            quotes = QuotationRepository(db).list_by_pr(ctx.organization_id, pr_id)
            serialized: list[dict[str, Any]] = []
            for q in quotes:
                payload = q.extracted_payload or {}
                totals = q.deterministic_totals or {}
                serialized.append(
                    {
                        "quotation_id": str(q.id),
                        "supplier_id": str(q.supplier_id),
                        "file_name": q.file_name,
                        "extraction_status": q.extraction_status.value
                        if isinstance(q.extraction_status, ExtractionStatus)
                        else str(q.extraction_status),
                        "grand_total": totals.get("grand_total", "0.00"),
                        "subtotal": totals.get("subtotal", "0.00"),
                        "total_tax": totals.get("total_tax", "0.00"),
                        "variance_vs_budget": totals.get("variance_vs_budget"),
                        "estimated_savings": totals.get("estimated_savings"),
                        "delivery_lead_days": payload.get("delivery_lead_days"),
                        "payment_terms": payload.get("payment_terms"),
                        "line_items": totals.get("line_breakdowns", []),
                        "prompt_injection_detected": q.prompt_injection_detected,
                    }
                )
            step.input_summary_json = {"quotation_count": len(serialized)}
            step.output_json = {"quotations": serialized}
            step.status = WorkflowStepStatus.COMPLETED
            step.completed_at = utcnow()
            db.commit()
            return {"extracted_quotations": serialized}

    async def node_policy_verification(state: ProcurementGraphState) -> dict[str, Any]:
        stage = "policy_verification"
        async with db_lock:
            run = db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id)).scalar_one()
            step = _get_step(db, run_id, stage)
            if step.status == WorkflowStepStatus.COMPLETED and step.output_json:
                return {"policy_result": step.output_json}

            run.current_stage = stage
            step.status = WorkflowStepStatus.RUNNING
            step.attempt_count += 1
            step.started_at = utcnow()
            step.error_message = None
            db.commit()

            if run.simulate_fail_stage == stage:
                msg = f"Simulated failure at stage '{stage}'."
                step.status = WorkflowStepStatus.FAILED
                step.error_message = msg
                step.completed_at = utcnow()
                run.status = WorkflowRunStatus.FAILED
                run.error_message = msg
                db.commit()
                raise SimulatedStageFailureError(msg)

            pr = db.execute(
                select(PurchaseRequest).where(
                    PurchaseRequest.id == UUID(state["purchase_request_id"]),
                    PurchaseRequest.organization_id == ctx.organization_id,
                )
            ).scalar_one()
            pr_title = pr.title
            budget = Decimal(str(pr.estimated_budget))

        async with db_lock:
            policy_out = await run_policy_verification_agent(
                db=db,
                ctx=ctx,
                pr_title=pr_title,
                estimated_budget=budget,
                quotations_summary=state.get("extracted_quotations", []),
            )
            step = _get_step(db, run_id, stage)
            step.input_summary_json = {"budget": str(budget)}
            step.output_json = policy_out
            step.status = WorkflowStepStatus.COMPLETED
            step.completed_at = utcnow()
            db.commit()
            return {"policy_result": policy_out}

    async def node_supplier_comparison(state: ProcurementGraphState) -> dict[str, Any]:
        stage = "supplier_comparison"
        async with db_lock:
            run = db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id)).scalar_one()
            step = _get_step(db, run_id, stage)
            if step.status == WorkflowStepStatus.COMPLETED and step.output_json:
                return {"comparison_result": step.output_json}

            run.current_stage = stage
            step.status = WorkflowStepStatus.RUNNING
            step.attempt_count += 1
            step.started_at = utcnow()
            step.error_message = None
            db.commit()

            if run.simulate_fail_stage == stage:
                msg = f"Simulated failure at stage '{stage}'."
                step.status = WorkflowStepStatus.FAILED
                step.error_message = msg
                step.completed_at = utcnow()
                run.status = WorkflowRunStatus.FAILED
                run.error_message = msg
                db.commit()
                raise SimulatedStageFailureError(msg)

        weights = ScoringWeightsConfig.model_validate(state.get("weights") or {})
        async with db_lock:
            comp_out = await run_supplier_comparison_agent(
                db=db,
                ctx=ctx,
                quotations_data=state.get("extracted_quotations", []),
                weights=weights,
            )
            step = _get_step(db, run_id, stage)
            step.input_summary_json = {"weights": weights.model_dump(mode="json")}
            step.output_json = comp_out
            step.status = WorkflowStepStatus.COMPLETED
            step.completed_at = utcnow()
            db.commit()
            return {"comparison_result": comp_out}

    async def node_deterministic_draft(state: ProcurementGraphState) -> dict[str, Any]:
        stage = "deterministic_scoring_and_draft"
        async with db_lock:
            run = db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id)).scalar_one()
            step = _get_step(db, run_id, stage)
            if step.status == WorkflowStepStatus.COMPLETED and step.output_json:
                return {
                    "draft_po_payload": step.output_json["draft_po_payload"],
                    "final_recommendation": step.output_json["final_recommendation"],
                }

            run.current_stage = stage
            step.status = WorkflowStepStatus.RUNNING
            step.attempt_count += 1
            step.started_at = utcnow()
            step.error_message = None
            db.commit()

            if run.simulate_fail_stage == stage:
                msg = f"Simulated failure at stage '{stage}'."
                step.status = WorkflowStepStatus.FAILED
                step.error_message = msg
                step.completed_at = utcnow()
                run.status = WorkflowRunStatus.FAILED
                run.error_message = msg
                db.commit()
                raise SimulatedStageFailureError(msg)

            comparison = state.get("comparison_result") or {}
            policy = state.get("policy_result") or {}
            selected_q_id = comparison.get("recommended_quotation_id")
            draft_po: dict[str, Any] = {}
            if selected_q_id:
                draft_po = await invoke_tool(
                    db,
                    "prepare_draft_po",
                    {
                        "purchase_request_id": state["purchase_request_id"],
                        "selected_quotation_id": selected_q_id,
                        "policy_citations": policy.get("cited_documents", []),
                    },
                    ctx,
                )

            final_rec = {
                "recommended_quotation_id": selected_q_id,
                "recommended_supplier_id": comparison.get("recommended_supplier_id"),
                "rationale": comparison.get("rationale"),
                "tradeoffs": comparison.get("tradeoffs", []),
                "ranked_quotations": comparison.get("ranked_quotations", []),
                "policy_compliance": policy.get("compliance_status"),
                "policy_summary": policy.get("summary"),
                "policy_findings": policy.get("findings", []),
                "policy_citations": policy.get("citations", []),
            }

            run.final_recommendation_json = final_rec
            run.draft_po_payload = draft_po
            step.output_json = {
                "final_recommendation": final_rec,
                "draft_po_payload": draft_po,
            }
            step.status = WorkflowStepStatus.COMPLETED
            step.completed_at = utcnow()
            db.commit()
            return {"draft_po_payload": draft_po, "final_recommendation": final_rec}

    async def node_hitl_approval(state: ProcurementGraphState) -> dict[str, Any]:
        stage = "hitl_approval"
        async with db_lock:
            run = db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id)).scalar_one()
            step = _get_step(db, run_id, stage)
            run.current_stage = stage
            run.status = WorkflowRunStatus.PAUSED_HITL
            step.status = WorkflowStepStatus.RUNNING
            if step.started_at is None:
                step.started_at = utcnow()
            pr = db.execute(
                select(PurchaseRequest).where(
                    PurchaseRequest.id == UUID(state["purchase_request_id"]),
                    PurchaseRequest.organization_id == ctx.organization_id,
                )
            ).scalar_one()
            if pr.status in {PRStatus.SUBMITTED, PRStatus.UNDER_REVIEW, PRStatus.AI_PROCESSING}:
                pr.status = PRStatus.AWAITING_HITL
            db.commit()

        decision = interrupt(
            {
                "workflow_run_id": str(run_id),
                "message": "Awaiting authorized human approval before finalizing Purchase Order.",
                "recommended_quotation_id": (state.get("final_recommendation") or {}).get(
                    "recommended_quotation_id"
                ),
            }
        )
        return {"hitl_decision": decision}

    builder = StateGraph(ProcurementGraphState)
    builder.add_node("document_extraction", node_document_extraction)
    builder.add_node("policy_verification", node_policy_verification)
    builder.add_node("supplier_comparison", node_supplier_comparison)
    builder.add_node("deterministic_scoring_and_draft", node_deterministic_draft)
    builder.add_node("hitl_approval", node_hitl_approval)

    builder.add_edge(START, "document_extraction")
    # Parallel branch execution: Policy Verification & Supplier Comparison run concurrently
    builder.add_edge("document_extraction", "policy_verification")
    builder.add_edge("document_extraction", "supplier_comparison")
    builder.add_edge(
        ["policy_verification", "supplier_comparison"],
        "deterministic_scoring_and_draft",
    )
    builder.add_edge("deterministic_scoring_and_draft", "hitl_approval")
    builder.add_edge("hitl_approval", END)

    return builder.compile(checkpointer=get_langgraph_checkpointer())


async def execute_procurement_graph(
    db: Session,
    *,
    run: WorkflowRun,
    ctx: ToolExecutionContext,
) -> None:
    """Invoke or resume the LangGraph workflow up to the HITL pause or failure point."""
    db_lock = asyncio.Lock()
    graph = _build_graph(db, ctx, db_lock)
    config = {"configurable": {"thread_id": run.thread_id}}
    initial_state: ProcurementGraphState = {
        "workflow_run_id": str(run.id),
        "organization_id": str(run.organization_id),
        "user_id": str(ctx.user_id),
        "user_role": ctx.user_role.value,
        "purchase_request_id": str(run.purchase_request_id),
        "weights": run.weights_config or {},
    }
    try:
        await graph.ainvoke(initial_state, config=config)
    except SimulatedStageFailureError:
        return
    except Exception as exc:
        run_row = db.execute(select(WorkflowRun).where(WorkflowRun.id == run.id)).scalar_one()
        run_row.status = WorkflowRunStatus.FAILED
        run_row.error_message = str(exc)[:500]
        failed_step = db.execute(
            select(WorkflowStep).where(
                WorkflowStep.workflow_run_id == run.id,
                WorkflowStep.stage_name == run_row.current_stage,
            )
        ).scalar_one_or_none()
        if failed_step is not None and failed_step.status != WorkflowStepStatus.COMPLETED:
            failed_step.status = WorkflowStepStatus.FAILED
            failed_step.error_message = str(exc)[:500]
            failed_step.completed_at = utcnow()
        db.commit()
