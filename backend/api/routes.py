
import logging
import time
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, Body

# =====================================================
# COMPONENT 1: AGENT ORCHESTRATION
# =====================================================

from backend.components.agent_orchestration.orchestrator import AgentOrchestrator
from backend.components.agent_orchestration.schemas import AgentRequest
from backend.components.agent_orchestration.execution_store import ExecutionStore

# =====================================================
# COMPONENT 2: WORKFLOW ENGINE
# =====================================================

from backend.components.workflow_engine.workflow_executor import WorkflowExecutor
from backend.components.workflow_engine.workflow_schemas import WorkflowRequest

# =====================================================
# COMPONENT 3: MEMORY & CONTEXT LAYER
# =====================================================

from backend.components.memory_context.context_manager import ContextManager
from backend.components.memory_context.schemas import MemoryRequest, MemoryResponse

# =====================================================
# COMPONENT 4: COMPLIANCE & AUDIT ENGINE
# =====================================================

from backend.components.compliance_audit.audit_logger import AuditLogger
from backend.components.compliance_audit.access_control import AccessControl
from backend.components.compliance_audit.data_redactor import DataRedactor
from backend.components.compliance_audit.approval_manager import ApprovalManager
from backend.components.compliance_audit.policy_engine import PolicyEngine
from backend.components.compliance_audit.risk_assessor import RiskAssessor
from backend.components.compliance_audit.compliance_manager import ComplianceManager
from backend.components.compliance_audit.schemas import (
    AuditRequest,
    ApprovalRequest,
    ApprovalReview,
    PermissionRequest,
    RedactionRequest
)

# =====================================================
# COMPONENT 5: INTEGRATION LAYER
# =====================================================

from backend.components.integration_layer.tool_registry import ToolRegistry
from backend.components.integration_layer.tool_executor import ToolExecutor
from backend.components.integration_layer.built_in_tools import DateTimeTool
from backend.components.integration_layer.web_search_tool import WebSearchTool
from backend.components.integration_layer.schemas import ToolExecutionRequest

# =====================================================
# COMPONENT 6: AUTONOMOUS PLANNING SYSTEM
# =====================================================

from backend.components.autonomous_planning.planning_manager import PlanningManager
from backend.components.autonomous_planning.schemas import PlanningRequest

# =====================================================
# COMPONENT 7: KNOWLEDGE INTELLIGENCE ENGINE
# =====================================================

from backend.components.knowledge_intelligence.knowledge_manager import KnowledgeManager
from backend.components.knowledge_intelligence.schemas import (
    KnowledgeDocumentRequest,
    KnowledgeSearchRequest
)

# =====================================================
# COMPONENT 8: AI PERFORMANCE OPTIMIZATION ENGINE
# =====================================================

from backend.components.performance_optimization.optimization_manager import OptimizationManager

# =====================================================
# COMPONENT 9: AI OBSERVABILITY FRAMEWORK
# =====================================================

from backend.components.ai_observability.observability_manager import ObservabilityManager
from backend.components.ai_observability.schemas import (
    EventRequest,
    TraceRequest,
    QualityEvaluationRequest
)

# =====================================================
# LOGGING AND ROUTER
# =====================================================

logger = logging.getLogger(__name__)
router = APIRouter()

# =====================================================
# COMPONENT INITIALIZATION
# =====================================================

orchestrator = AgentOrchestrator()
execution_store = ExecutionStore()

workflow_executor = WorkflowExecutor()

context_manager = ContextManager()

audit_logger = AuditLogger()
access_control = AccessControl()
data_redactor = DataRedactor()
approval_manager = ApprovalManager()
policy_engine = PolicyEngine()
risk_assessor = RiskAssessor()
compliance_manager = ComplianceManager()

tool_registry = ToolRegistry()
tool_registry.register_tool(WebSearchTool())
tool_registry.register_tool(DateTimeTool())
tool_executor = ToolExecutor(tool_registry)

planning_manager = PlanningManager()
planning_store = {}

# Lazy initialization for Knowledge Intelligence Engine.
knowledge_manager = None


def get_knowledge_manager():
    global knowledge_manager

    if knowledge_manager is None:
        knowledge_manager = KnowledgeManager()

    return knowledge_manager


optimization_manager = OptimizationManager()
observability_manager = ObservabilityManager()

# =====================================================
# COMPONENT 8: PERFORMANCE HELPER
# =====================================================

def record_performance_safely(
    operation,
    duration_seconds,
    status="success"
):
    """Record performance metrics without interrupting the main operation."""

    try:
        optimization_manager.record_execution(
            operation=operation,
            duration_seconds=duration_seconds,
            status=status
        )

    except Exception:
        logger.exception(
            "Failed to record performance metric: %s",
            operation
        )


# =====================================================
# COMPONENT 9: OBSERVABILITY HELPERS
# =====================================================

def record_observability_event_safely(
    event_type,
    component,
    message,
    severity="INFO",
    trace_id=None,
    metadata=None
):
    """Record an event without interrupting the main operation."""

    try:
        return observability_manager.event_logger.log_event(
            event_type=event_type,
            component=component,
            message=message,
            severity=severity,
            trace_id=trace_id,
            metadata=metadata
        )

    except Exception:
        logger.exception(
            "Failed to record observability event: %s",
            event_type
        )
        return None


def capture_observability_error_safely(
    component,
    exception,
    trace_id=None,
    severity="ERROR",
    metadata=None
):
    """Capture an actual application exception safely."""

    try:
        return observability_manager.capture_error(
            component=component,
            exception=exception,
            trace_id=trace_id,
            severity=severity,
            metadata=metadata
        )

    except Exception:
        logger.exception("Failed to capture application error.")
        return None


def start_observability_trace_safely(
    operation,
    component,
    input_summary=None,
    metadata=None
):
    """
    Start an automatic trace.

    Returns the trace ID, or None if tracing fails.
    """

    try:
        request = TraceRequest(
            operation=operation,
            component=component,
            input_summary=input_summary,
            metadata=metadata or {}
        )

        trace = observability_manager.start_trace(request)

        trace_id = getattr(trace, "trace_id", None)

        record_observability_event_safely(
            event_type="OPERATION_STARTED",
            component=component,
            message=f"Started operation: {operation}",
            severity="INFO",
            trace_id=trace_id,
            metadata=metadata
        )

        return trace_id

    except Exception:
        logger.exception(
            "Unable to start automatic trace for %s",
            operation
        )
        return None


def finish_observability_trace_safely(
    trace_id,
    status,
    output_summary=None,
    metadata=None
):
    """Finish an automatic trace without affecting the main operation."""

    if not trace_id:
        return None

    try:
        trace = observability_manager.finish_trace(
            trace_id=trace_id,
            status=status,
            output_summary=output_summary,
            metadata=metadata
        )

        event_type = (
            "OPERATION_COMPLETED"
            if status == "SUCCESS"
            else "OPERATION_FAILED"
        )

        record_observability_event_safely(
            event_type=event_type,
            component="Application",
            message=f"Operation trace finished with {status}.",
            severity="INFO" if status == "SUCCESS" else "ERROR",
            trace_id=trace_id,
            metadata=metadata
        )

        return trace

    except Exception:
        logger.exception(
            "Unable to finish automatic trace: %s",
            trace_id
        )
        return None


# =====================================================
# HELPER: AUDIT LOGGING
# =====================================================

def record_audit(
    actor,
    action,
    resource,
    status,
    details=None
):
    """Redact sensitive details and record an audit event."""

    try:
        safe_details = data_redactor.redact(
            str(details or {})
        )

        audit_logger.log_activity(
            actor=actor,
            action=action,
            resource=resource,
            status=status,
            details={
                "redacted_details": safe_details
            }
        )

    except Exception:
        logger.exception(
            "Failed to record audit event: %s",
            action
        )


# =====================================================
# COMPONENT 1: AGENT ORCHESTRATION
# =====================================================

# 1.1 DYNAMIC AGENT REGISTRY

@router.get("/agents")
async def list_registered_agents():

    try:
        agents = orchestrator.list_agents()

        return {
            "total": len(agents),
            "agents": agents
        }

    except Exception:
        logger.exception("Unable to retrieve registered agents")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve registered agents."
        )


# 1.2 AGENT EXECUTION WITH AUTOMATIC OBSERVABILITY

@router.post("/execute")
async def execute_request(request: AgentRequest):

    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="agent_execution",
        component="Agent Orchestration",
        input_summary=request.message,
        metadata={"source": "execute_endpoint"}
    )

    record_observability_event_safely(
        event_type="AGENT_STARTED",
        component="Agent Orchestration",
        message="Agent execution started.",
        trace_id=trace_id
    )

    try:
        result = orchestrator.process_request(request.message)

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="agent_execution",
            duration_seconds=execution_time,
            status="success"
        )

        execution_store.save_execution(
            message=result["message"],
            intent=result["intent"],
            selected_agent=result["selected_agent"],
            result=result["result"],
            status=result["status"],
            execution_time=execution_time
        )

        record_audit(
            actor="system",
            action="agent_execution",
            resource="agent_orchestration",
            status="success",
            details={
                "intent": result["intent"],
                "selected_agent": result["selected_agent"],
                "execution_time": execution_time
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS",
            output_summary=str(result.get("result", ""))[:500],
            metadata={
                "execution_time": execution_time,
                "selected_agent": result.get("selected_agent")
            }
        )

        record_observability_event_safely(
            event_type="AGENT_COMPLETED",
            component="Agent Orchestration",
            message="Agent execution completed successfully.",
            trace_id=trace_id,
            metadata={"execution_time": execution_time}
        )

        return {
            **result,
            "execution_time": execution_time
        }

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="agent_execution",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Agent Orchestration",
            exception=error,
            trace_id=trace_id,
            metadata={
                "operation": "agent_execution",
                "execution_time": execution_time
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500],
            metadata={"execution_time": execution_time}
        )

        try:
            execution_store.save_execution(
                message=request.message,
                status="failed",
                error=str(error),
                execution_time=execution_time
            )
        except Exception:
            logger.exception(
                "Failed to save unsuccessful agent execution"
            )

        record_audit(
            actor="system",
            action="agent_execution",
            resource="agent_orchestration",
            status="failed",
            details={
                "error": str(error),
                "execution_time": execution_time
            }
        )

        logger.exception("Agent execution failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process agent request."
        )


# 1.3 PERSISTENT EXECUTION HISTORY

@router.get("/executions")
async def get_agent_executions(
    limit: int = Query(default=50, ge=1, le=200)
):

    try:
        records = execution_store.get_executions(limit)

        return {
            "total": len(records),
            "executions": records
        }

    except Exception:
        logger.exception("Unable to retrieve agent executions")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve agent execution history."
        )


# 1.4 RETRIEVE INDIVIDUAL EXECUTION

@router.get("/executions/{execution_id}")
async def get_agent_execution(execution_id: int):

    try:
        record = execution_store.get_execution(execution_id)

        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Execution record not found."
            )

        return record

    except HTTPException:
        raise

    except Exception:
        logger.exception("Unable to retrieve execution")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve execution record."
        )


# =====================================================
# COMPONENT 2: WORKFLOW ENGINE
# =====================================================

# 2.1 CREATE AND EXECUTE WORKFLOW

@router.post("/workflow/execute")
async def execute_workflow(request: WorkflowRequest):

    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="workflow_execution",
        component="Workflow Engine",
        input_summary=request.task_name,
        metadata={"total_steps": len(request.steps)}
    )

    try:
        result = workflow_executor.execute_workflow(
            task_name=request.task_name,
            steps=request.steps,
            max_retries=request.max_retries
        )

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        workflow_success = result["status"] == "completed"

        record_performance_safely(
            operation="workflow_execution",
            duration_seconds=execution_time,
            status="success" if workflow_success else "failed"
        )

        record_audit(
            actor="system",
            action="workflow_execution",
            resource=result["workflow_id"],
            status=result["status"],
            details={
                "task_name": request.task_name,
                "total_steps": result["total_steps"],
                "completed_steps": result["completed_steps"],
                "failed_steps": result["failed_steps"],
                "execution_time": execution_time
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS" if workflow_success else "FAILED",
            output_summary=str(result)[:500],
            metadata={
                "workflow_id": result.get("workflow_id"),
                "execution_time": execution_time
            }
        )

        return {
            "status": result["status"],
            "message": (
                "Workflow executed successfully."
                if workflow_success
                else "Workflow execution did not complete successfully."
            ),
            "execution_time": execution_time,
            "workflow": result
        }

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="workflow_execution",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Workflow Engine",
            exception=error,
            trace_id=trace_id,
            metadata={"operation": "workflow_execution"}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500],
            metadata={"execution_time": execution_time}
        )

        logger.exception("Workflow execution failed")

        record_audit(
            actor="system",
            action="workflow_execution",
            resource=request.task_name,
            status="failed",
            details={
                "error": str(error),
                "execution_time": execution_time
            }
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to execute workflow."
        )


# 2.2 RETRIEVE INDIVIDUAL WORKFLOW

@router.get("/workflow/{workflow_id}")
async def get_workflow(workflow_id: str):

    try:
        workflow = workflow_executor.get_workflow(workflow_id)

        if workflow is None:
            raise HTTPException(
                status_code=404,
                detail="Workflow not found."
            )

        return {
            "status": "success",
            "workflow": workflow
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Workflow retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve workflow."
        )


# 2.3 RETRIEVE ALL WORKFLOWS

@router.get("/workflows")
async def get_all_workflows(
    limit: int = Query(default=50, ge=1, le=200)
):

    try:
        workflows = workflow_executor.get_all_workflows(limit=limit)

        return {
            "total": len(workflows),
            "workflows": workflows
        }

    except Exception:
        logger.exception("Workflow history retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve workflow history."
        )


# =====================================================
# COMPONENT 3: MEMORY & CONTEXT LAYER
# =====================================================

# 3.1 MEMORY CHAT WITH RAG AND OBSERVABILITY

@router.post("/memory/chat", response_model=MemoryResponse)
async def memory_chat(request: MemoryRequest):

    session_id = request.session_id or str(uuid4())
    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="memory_chat",
        component="Memory & Context Layer",
        input_summary=request.message,
        metadata={"session_id": session_id}
    )

    try:
        history = context_manager.retrieve_context(session_id)

        context = context_manager.format_context(history)

        result = orchestrator.process_request(
            request.message,
            context
        )

        context_manager.save_interaction(
            session_id,
            request.message,
            result["result"]
        )

        knowledge_retrieval = result.get(
            "knowledge_retrieval",
            {
                "status": "NOT_PERFORMED",
                "total_sources": 0,
                "sources": []
            }
        )

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_audit(
            actor="user",
            action="memory_chat",
            resource=session_id,
            status="success",
            details={
                "retrieved_context_messages": len(history),
                "selected_agent": result["selected_agent"],
                "knowledge_sources": knowledge_retrieval.get(
                    "total_sources", 0
                ),
                "retrieval_status": knowledge_retrieval.get(
                    "status", "NOT_PERFORMED"
                )
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS",
            output_summary=str(result["result"])[:500],
            metadata={
                "session_id": session_id,
                "execution_time": execution_time,
                "retrieved_context": len(history),
                "knowledge_sources": knowledge_retrieval.get(
                    "total_sources", 0
                )
            }
        )

        record_observability_event_safely(
            event_type="MEMORY_CHAT_COMPLETED",
            component="Memory & Context Layer",
            message="Memory chat completed successfully.",
            trace_id=trace_id,
            metadata={
                "session_id": session_id,
                "knowledge_sources": knowledge_retrieval.get(
                    "total_sources", 0
                )
            }
        )

        return {
            "session_id": session_id,
            "message": request.message,
            "response": result["result"],
            "retrieved_context": len(history),
            "status": "success",
            "knowledge_retrieval": knowledge_retrieval
        }

    except Exception as error:

        capture_observability_error_safely(
            component="Memory & Context Layer",
            exception=error,
            trace_id=trace_id,
            metadata={"session_id": session_id}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.exception("Memory chat failed")

        record_audit(
            actor="user",
            action="memory_chat",
            resource=session_id,
            status="failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process memory chat request."
        )


# 3.2 RETRIEVE CONVERSATION HISTORY

@router.get("/memory/{session_id}")
async def get_memory(session_id: str):

    try:
        history = context_manager.retrieve_context(session_id)

        return {
            "session_id": session_id,
            "total_messages": len(history),
            "history": history
        }

    except Exception:
        logger.exception("Memory retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversation history."
        )


# =====================================================
# COMPONENT 4: COMPLIANCE & AUDIT ENGINE
# =====================================================

# 4.1 CREATE AUDIT LOG

@router.post("/compliance/audit")
async def create_audit_log(request: AuditRequest):

    try:
        record_audit(
            actor=request.actor,
            action=request.action,
            resource=request.resource,
            status=request.status,
            details=request.details
        )

        return {
            "status": "success",
            "message": "Audit activity recorded."
        }

    except Exception:
        logger.exception("Audit creation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to record audit activity."
        )


# 4.2 RETRIEVE AUDIT LOGS

@router.get("/compliance/audit")
async def retrieve_audit_logs(
    limit: int = Query(default=50, ge=1, le=200)
):

    try:
        logs = audit_logger.get_logs(limit)

        return {
            "total": len(logs),
            "logs": logs
        }

    except Exception:
        logger.exception("Audit retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve audit logs."
        )


# 4.3 ROLE-BASED ACCESS CONTROL

@router.post("/compliance/authorize")
async def check_authorization(request: PermissionRequest):

    allowed = access_control.check_permission(
        request.role,
        request.permission
    )

    return {
        "role": request.role,
        "permission": request.permission,
        "authorized": allowed
    }


@router.get("/compliance/roles/{role}")
async def get_role_permissions(role: str):

    return {
        "role": role,
        "permissions": access_control.get_permissions(role)
    }


# 4.4 SENSITIVE DATA REDACTION

@router.post("/compliance/redact")
async def redact_sensitive_data(request: RedactionRequest):

    try:
        redacted_text = data_redactor.redact(request.text)

        return {
            "redacted_text": redacted_text
        }

    except Exception:
        logger.exception("Data redaction failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to redact sensitive data."
        )


# 4.5 CREATE APPROVAL REQUEST

@router.post("/compliance/approvals")
async def create_approval(request: ApprovalRequest):

    try:
        result = approval_manager.create_request(
            action=request.action,
            requested_by=request.requested_by
        )

        record_audit(
            actor=request.requested_by,
            action="approval_requested",
            resource=result["approval_id"],
            status="Pending",
            details={"requested_action": request.action}
        )

        return result

    except Exception:
        logger.exception("Approval creation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to create approval request."
        )


# 4.6 RETRIEVE APPROVAL REQUESTS

@router.get("/compliance/approvals")
async def get_approval_requests():

    try:
        return {
            "approvals": approval_manager.get_requests()
        }

    except Exception:
        logger.exception("Approval retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve approval requests."
        )


# 4.7 REVIEW APPROVAL REQUEST

@router.post("/compliance/approvals/{approval_id}/review")
async def review_approval(
    approval_id: str,
    request: ApprovalReview
):

    try:
        # Prototype-only authorization.
        # Implement real authentication before production use.
        access_control.authorize("admin", "approve")

        result = approval_manager.review_request(
            approval_id=approval_id,
            reviewer=request.reviewer,
            decision=request.decision
        )

        if not result:
            raise HTTPException(
                status_code=404,
                detail="Approval not found or already reviewed."
            )

        record_audit(
            actor=request.reviewer,
            action="approval_review",
            resource=approval_id,
            status=request.decision
        )

        return result

    except PermissionError:
        raise HTTPException(
            status_code=403,
            detail="Reviewer is not authorized."
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Approval review failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to review approval request."
        )


# 4.8 COMPLIANCE POLICY EVALUATION

@router.post("/compliance/evaluate")
async def evaluate_compliance_action(
    action: str = Body(..., embed=True),
    role: str = Body(default="operator", embed=True)
):

    try:
        result = compliance_manager.evaluate_action(
            action=action,
            role=role
        )

        record_audit(
            actor=role,
            action="compliance_evaluation",
            resource=result["action"],
            status=result["decision"],
            details={
                "risk_level": result["risk"]["risk_level"],
                "risk_score": result["risk"]["risk_score"],
                "permission_granted": result["permission_granted"]
            }
        )

        return {
            "status": "success",
            "compliance_evaluation": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logger.exception("Compliance evaluation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to evaluate compliance action."
        )


# 4.9 RETRIEVE COMPLIANCE POLICIES

@router.get("/compliance/policies")
async def get_compliance_policies():

    try:
        return {
            "status": "success",
            "policies": policy_engine.get_policies(),
            "risk_levels": risk_assessor.get_risk_levels()
        }

    except Exception:
        logger.exception("Unable to retrieve compliance policies")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve compliance policies."
        )


# =====================================================
# COMPONENT 5: INTEGRATION LAYER
# =====================================================

# 5.1 TOOL REGISTRY

@router.get("/integrations/tools")
async def list_available_tools():

    try:
        tools = tool_registry.list_tools()

        return {
            "total_tools": len(tools),
            "tools": tools
        }

    except Exception:
        logger.exception("Tool registry retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve available tools."
        )


# 5.2 TOOL EXECUTION WITH AUTOMATIC OBSERVABILITY

@router.post("/integrations/execute")
async def execute_integration_tool(request: ToolExecutionRequest):

    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="integration_tool_execution",
        component="Integration Layer",
        input_summary=request.tool_name,
        metadata={"tool_name": request.tool_name}
    )

    try:
        result = tool_executor.execute_tool(
            tool_name=request.tool_name,
            arguments=request.arguments
        )

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="integration_tool_execution",
            duration_seconds=execution_time,
            status="success"
        )

        record_audit(
            actor="system",
            action="integration_tool_execution",
            resource=request.tool_name,
            status="success",
            details={"tool": request.tool_name}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS",
            output_summary=str(result)[:500],
            metadata={"execution_time": execution_time}
        )

        return result

    except ValueError as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="integration_tool_execution",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Integration Layer",
            exception=error,
            trace_id=trace_id,
            metadata={"tool_name": request.tool_name}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        record_audit(
            actor="system",
            action="integration_tool_execution",
            resource=request.tool_name,
            status="failed",
            details={"error": str(error)}
        )

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="integration_tool_execution",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Integration Layer",
            exception=error,
            trace_id=trace_id,
            metadata={"tool_name": request.tool_name}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.exception("Integration tool execution failed")

        record_audit(
            actor="system",
            action="integration_tool_execution",
            resource=request.tool_name,
            status="failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Integration tool execution failed."
        )


# =====================================================
# COMPONENT 6: AUTONOMOUS PLANNING SYSTEM
# =====================================================

# 6.1 GENERATE A PLAN

@router.post("/planning/generate")
async def generate_plan(request: PlanningRequest):

    start_time = time.perf_counter()
    objective = request.objective.strip()

    if len(objective) < 5:
        raise HTTPException(
            status_code=422,
            detail="Objective must contain at least 5 characters."
        )

    trace_id = start_observability_trace_safely(
        operation="planning_generate",
        component="Autonomous Planning System",
        input_summary=objective
    )

    try:
        logger.info(
            "Starting autonomous planning for objective: %s",
            objective
        )

        result = planning_manager.create_plan(objective)

        if not isinstance(result, dict):
            raise ValueError(
                "PlanningManager returned an invalid response."
            )

        if not result.get("plan_id"):
            raise ValueError(
                "Generated plan does not contain a plan ID."
            )

        if not isinstance(result.get("tasks"), list):
            raise ValueError(
                "Generated plan does not contain a valid task list."
            )

        if not result["tasks"]:
            raise ValueError(
                "Generated plan contains no tasks."
            )

        planning_store[result["plan_id"]] = result

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_audit(
            actor="system",
            action="planning_generate",
            resource=result["plan_id"],
            status="success",
            details={
                "objective": objective,
                "total_tasks": len(result["tasks"]),
                "execution_time": execution_time
            }
        )

        record_performance_safely(
            operation="planning_generate",
            duration_seconds=execution_time,
            status="success"
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS",
            output_summary=f"Generated {len(result['tasks'])} tasks.",
            metadata={
                "plan_id": result["plan_id"],
                "total_tasks": len(result["tasks"]),
                "execution_time": execution_time
            }
        )

        logger.info(
            "Plan generated successfully. Plan ID: %s",
            result["plan_id"]
        )

        return {
            "status": "success",
            "message": "Plan generated and validated successfully.",
            "execution_time": execution_time,
            "plan": result
        }

    except ValueError as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="planning_generate",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Autonomous Planning System",
            exception=error,
            trace_id=trace_id,
            metadata={"objective": objective}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.warning(
            "Planning validation failed: %s",
            str(error)
        )

        record_audit(
            actor="system",
            action="planning_generate",
            resource="autonomous_planning",
            status="failed",
            details={
                "objective": objective,
                "error": str(error)
            }
        )

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="planning_generate",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Autonomous Planning System",
            exception=error,
            trace_id=trace_id,
            metadata={"objective": objective}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.exception("Autonomous plan generation failed")

        record_audit(
            actor="system",
            action="planning_generate",
            resource="autonomous_planning",
            status="failed",
            details={
                "objective": objective,
                "error": str(error)
            }
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Plan generation failed: "
                f"{type(error).__name__}: {str(error)}"
            )
        )


# 6.2 RETRIEVE A GENERATED PLAN

@router.get("/planning/{plan_id}")
async def get_plan(plan_id: str):

    try:
        plan = planning_store.get(plan_id)

        if plan is None:
            raise HTTPException(
                status_code=404,
                detail=(
                    "Plan not found. "
                    "Plans are currently stored in memory."
                )
            )

        return {
            "status": "success",
            "plan": plan
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Plan retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve the requested plan."
        )


# 6.3 RETRIEVE GENERATED PLANS

@router.get("/planning")
async def get_all_plans(
    limit: int = Query(default=50, ge=1, le=200)
):

    try:
        plans = list(planning_store.values())[-limit:][::-1]

        return {
            "status": "success",
            "total": len(plans),
            "plans": plans
        }

    except Exception:
        logger.exception("Plan history retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve generated plans."
        )


# 6.4 EXECUTE A GENERATED PLAN

@router.post("/planning/{plan_id}/execute")
async def execute_generated_plan(
    plan_id: str,
    max_retries: int = Query(default=1, ge=0, le=5)
):

    plan = planning_store.get(plan_id)

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="Plan not found. Generate a plan before executing it."
        )

    if plan.get("status") == "EXECUTING":
        raise HTTPException(
            status_code=409,
            detail="This plan is already being executed."
        )

    tasks = plan.get("tasks", [])

    if not tasks:
        raise HTTPException(
            status_code=422,
            detail="The plan does not contain any tasks."
        )

    workflow_steps = []

    for task in tasks:
        task_name = task.get("task_name", "").strip()
        description = task.get("description", "").strip()

        if not task_name or not description:
            raise HTTPException(
                status_code=422,
                detail="The plan contains an invalid task."
            )

        workflow_steps.append(
            f"{task_name}: {description}"
        )

    previous_status = plan.get("status", "GENERATED")
    plan["status"] = "EXECUTING"

    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="planning_execution",
        component="Autonomous Planning System",
        input_summary=plan.get("objective", ""),
        metadata={
            "plan_id": plan_id,
            "total_tasks": len(tasks)
        }
    )

    try:
        workflow_result = workflow_executor.execute_workflow(
            task_name=f"Plan: {plan.get('objective', 'Autonomous plan')}",
            steps=workflow_steps,
            max_retries=max_retries
        )

        if not isinstance(workflow_result, dict):
            raise ValueError(
                "Workflow Engine returned an invalid response."
            )

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        workflow_status = str(
            workflow_result.get("status", "unknown")
        ).lower()

        plan["status"] = (
            "COMPLETED"
            if workflow_status == "completed"
            else "EXECUTION_FAILED"
        )

        plan["workflow_id"] = workflow_result.get("workflow_id")

        successful = workflow_status == "completed"

        record_performance_safely(
            operation="planning_execution",
            duration_seconds=execution_time,
            status="success" if successful else "failed"
        )

        record_audit(
            actor="system",
            action="planning_execute",
            resource=plan_id,
            status=plan["status"],
            details={
                "workflow_id": plan.get("workflow_id"),
                "total_tasks": len(tasks),
                "execution_time": execution_time
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS" if successful else "FAILED",
            output_summary=str(workflow_result)[:500],
            metadata={
                "plan_id": plan_id,
                "workflow_id": plan.get("workflow_id"),
                "execution_time": execution_time
            }
        )

        return {
            "status": plan["status"],
            "message": (
                "Plan execution completed."
                if successful
                else "Workflow execution did not complete successfully."
            ),
            "execution_time": execution_time,
            "plan": plan,
            "workflow": workflow_result
        }

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        plan["status"] = "EXECUTION_FAILED"

        record_performance_safely(
            operation="planning_execution",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Autonomous Planning System",
            exception=error,
            trace_id=trace_id,
            metadata={"plan_id": plan_id}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500],
            metadata={"execution_time": execution_time}
        )

        logger.exception("Generated plan execution failed")

        record_audit(
            actor="system",
            action="planning_execute",
            resource=plan_id,
            status="failed",
            details={
                "error": str(error),
                "previous_status": previous_status,
                "execution_time": execution_time
            }
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to execute the generated plan: "
                f"{type(error).__name__}: {str(error)}"
            )
        )


# =====================================================
# COMPONENT 7: KNOWLEDGE INTELLIGENCE ENGINE
# =====================================================

# 7.1 KNOWLEDGE DOCUMENT INGESTION

@router.post("/knowledge/ingest")
async def ingest_knowledge_document(
    request: KnowledgeDocumentRequest
):

    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="knowledge_ingestion",
        component="Knowledge Intelligence Engine",
        input_summary=request.title,
        metadata={"category": request.category}
    )

    try:
        manager = get_knowledge_manager()

        result = manager.ingest_document(
            title=request.title,
            content=request.content,
            category=request.category
        )

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="knowledge_ingestion",
            duration_seconds=execution_time,
            status="success"
        )

        record_audit(
            actor="system",
            action="knowledge_ingestion",
            resource=result["document_id"],
            status="success",
            details={
                "document_title": result["document_title"],
                "category": result["category"],
                "total_chunks": result["total_chunks"],
                "execution_time": execution_time
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS",
            output_summary=(
                f"Indexed {result['total_chunks']} knowledge chunks."
            ),
            metadata={
                "document_id": result["document_id"],
                "total_chunks": result["total_chunks"],
                "execution_time": execution_time
            }
        )

        logger.info(
            "Knowledge document indexed: %s",
            result["document_id"]
        )

        return {
            "status": "success",
            "message": "Knowledge document indexed successfully.",
            "execution_time": execution_time,
            "document": result
        }

    except ValueError as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="knowledge_ingestion",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Knowledge Intelligence Engine",
            exception=error,
            trace_id=trace_id,
            metadata={"document_title": request.title}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.warning(
            "Knowledge ingestion validation failed: %s",
            str(error)
        )

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="knowledge_ingestion",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Knowledge Intelligence Engine",
            exception=error,
            trace_id=trace_id,
            metadata={"document_title": request.title}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.exception("Knowledge ingestion failed")

        record_audit(
            actor="system",
            action="knowledge_ingestion",
            resource="knowledge_repository",
            status="failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to ingest knowledge document."
        )


# 7.2 SEMANTIC KNOWLEDGE SEARCH

@router.post("/knowledge/search")
async def search_knowledge(request: KnowledgeSearchRequest):

    start_time = time.perf_counter()

    trace_id = start_observability_trace_safely(
        operation="knowledge_search",
        component="Knowledge Intelligence Engine",
        input_summary=request.query,
        metadata={
            "top_k": request.top_k,
            "category": request.category
        }
    )

    try:
        manager = get_knowledge_manager()

        result = manager.search_knowledge(
            query=request.query,
            top_k=request.top_k,
            category=request.category
        )

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="knowledge_search",
            duration_seconds=execution_time,
            status="success"
        )

        record_audit(
            actor="system",
            action="knowledge_search",
            resource="knowledge_repository",
            status="success",
            details={
                "query": request.query,
                "total_results": result["total_results"],
                "execution_time": execution_time
            }
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="SUCCESS",
            output_summary=(
                f"Retrieved {result['total_results']} knowledge results."
            ),
            metadata={
                "total_results": result["total_results"],
                "execution_time": execution_time
            }
        )

        return {
            "status": "success",
            "message": "Knowledge retrieval completed.",
            "execution_time": execution_time,
            **result
        }

    except ValueError as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="knowledge_search",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Knowledge Intelligence Engine",
            exception=error,
            trace_id=trace_id,
            metadata={"query": request.query}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.warning(
            "Knowledge search validation failed: %s",
            str(error)
        )

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        execution_time = round(
            time.perf_counter() - start_time,
            4
        )

        record_performance_safely(
            operation="knowledge_search",
            duration_seconds=execution_time,
            status="failed"
        )

        capture_observability_error_safely(
            component="Knowledge Intelligence Engine",
            exception=error,
            trace_id=trace_id,
            metadata={"query": request.query}
        )

        finish_observability_trace_safely(
            trace_id=trace_id,
            status="FAILED",
            output_summary=str(error)[:500]
        )

        logger.exception("Knowledge search failed")

        record_audit(
            actor="system",
            action="knowledge_search",
            resource="knowledge_repository",
            status="failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve relevant knowledge."
        )


# 7.3 KNOWLEDGE REPOSITORY STATISTICS

@router.get("/knowledge/stats")
async def get_knowledge_statistics():

    try:
        manager = get_knowledge_manager()
        statistics = manager.get_knowledge_statistics()

        return {
            "status": "success",
            "message": "Knowledge statistics retrieved successfully.",
            "statistics": statistics
        }

    except Exception:
        logger.exception("Knowledge statistics retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve knowledge statistics."
        )


# =====================================================
# COMPONENT 8: AI PERFORMANCE OPTIMIZATION ENGINE
# =====================================================

# 8.1 CURRENT SYSTEM RESOURCE METRICS

@router.get("/performance/resources")
async def get_performance_resources():

    try:
        metrics = (
            optimization_manager.resource_monitor.get_resource_metrics()
        )

        return {
            "status": "success",
            "message": "System resource metrics retrieved.",
            "resources": metrics
        }

    except Exception:
        logger.exception("Resource monitoring failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve system resource metrics."
        )


# 8.2 COMPLETE PERFORMANCE REPORT

@router.get("/performance/report")
async def get_performance_report():

    try:
        report = optimization_manager.collect_performance_report()

        return {
            "status": "success",
            "message": "Performance report generated.",
            "report": report.model_dump(mode="json")
        }

    except Exception:
        logger.exception("Performance report generation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate performance report."
        )


# 8.3 EXECUTION PERFORMANCE HISTORY

@router.get("/performance/history")
async def get_performance_history():

    try:
        history = optimization_manager.get_execution_history()

        return {
            "status": "success",
            "total": len(history),
            "executions": history
        }

    except Exception:
        logger.exception("Performance history retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve performance history."
        )


# 8.4 MANUALLY RECORD EXECUTION METRICS

@router.post("/performance/record")
async def record_performance_metric(
    operation: str = Body(..., min_length=1),
    duration_seconds: float = Body(..., ge=0),
    status: str = Body(default="success")
):

    try:
        if not operation.strip():
            raise HTTPException(
                status_code=422,
                detail="Operation name cannot be empty."
            )

        metric = optimization_manager.record_execution(
            operation=operation.strip(),
            duration_seconds=duration_seconds,
            status=status
        )

        return {
            "status": "success",
            "message": "Performance metric recorded.",
            "metric": metric
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Performance metric recording failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to record performance metric."
        )


# 8.5 CLEAR PERFORMANCE HISTORY

@router.delete("/performance/history")
async def clear_performance_history():

    try:
        previous_count = len(
            optimization_manager.get_execution_history()
        )

        optimization_manager.reset_execution_history()

        return {
            "status": "success",
            "message": "Performance history cleared.",
            "deleted_records": previous_count
        }

    except Exception:
        logger.exception("Performance history reset failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to clear performance history."
        )


# =====================================================
# COMPONENT 9: AI OBSERVABILITY FRAMEWORK
# =====================================================

# 9.1 RECORD SYSTEM EVENT

@router.post("/observability/events")
async def record_observability_event(request: EventRequest):

    try:
        result = observability_manager.record_event(request)

        return {
            "status": "success",
            "message": "Observability event recorded.",
            "event": result.model_dump(mode="json")
        }

    except Exception:
        logger.exception("Observability event recording failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to record observability event."
        )


# 9.2 RETRIEVE SYSTEM EVENTS

@router.get("/observability/events")
async def get_observability_events(
    limit: int = Query(default=50, ge=1, le=1000),
    component: str = Query(default=None)
):

    try:
        events = observability_manager.get_events(
            limit=limit,
            component=component
        )

        return {
            "status": "success",
            "total": len(events),
            "events": [
                event.model_dump(mode="json")
                for event in events
            ]
        }

    except Exception:
        logger.exception("Observability event retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve observability events."
        )


# 9.3 START EXECUTION TRACE

@router.post("/observability/traces")
async def start_observability_trace(request: TraceRequest):

    try:
        trace = observability_manager.start_trace(request)

        return {
            "status": "success",
            "message": "Execution trace started.",
            "trace": trace.model_dump(mode="json")
        }

    except Exception:
        logger.exception("Trace creation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to start execution trace."
        )


# 9.4 RETRIEVE EXECUTION TRACES

@router.get("/observability/traces")
async def get_observability_traces(
    limit: int = Query(default=50, ge=1, le=1000)
):

    try:
        traces = observability_manager.get_traces(limit=limit)

        return {
            "status": "success",
            "total": len(traces),
            "traces": [
                trace.model_dump(mode="json")
                for trace in traces
            ]
        }

    except Exception:
        logger.exception("Trace retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve execution traces."
        )


# 9.5 RETRIEVE INDIVIDUAL TRACE

@router.get("/observability/traces/{trace_id}")
async def get_observability_trace(trace_id: str):

    try:
        trace = observability_manager.get_trace(trace_id)

        if trace is None:
            raise HTTPException(
                status_code=404,
                detail="Execution trace not found."
            )

        return {
            "status": "success",
            "trace": trace.model_dump(mode="json")
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Individual trace retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve execution trace."
        )


# 9.6 FINISH EXECUTION TRACE

@router.post("/observability/traces/{trace_id}/finish")
async def finish_observability_trace(
    trace_id: str,
    status: str = Body(default="SUCCESS", embed=True),
    output_summary: str = Body(default=None, embed=True)
):

    try:
        normalized_status = status.upper().strip()

        if normalized_status not in {"SUCCESS", "FAILED"}:
            raise HTTPException(
                status_code=422,
                detail="Trace status must be SUCCESS or FAILED."
            )

        trace = observability_manager.finish_trace(
            trace_id=trace_id,
            status=normalized_status,
            output_summary=output_summary
        )

        return {
            "status": "success",
            "message": "Execution trace updated.",
            "trace": trace.model_dump(mode="json")
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Trace completion failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to finish execution trace."
        )


# 9.7 RETRIEVE APPLICATION ERRORS

@router.get("/observability/errors")
async def get_observability_errors(
    limit: int = Query(default=50, ge=1, le=1000)
):

    try:
        errors = observability_manager.get_errors(limit=limit)

        return {
            "status": "success",
            "total": len(errors),
            "errors": [
                error.model_dump(mode="json")
                for error in errors
            ]
        }

    except Exception:
        logger.exception("Error monitoring retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve application errors."
        )


# 9.8 SYSTEM HEALTH MONITORING

@router.get("/observability/health")
async def get_observability_health():

    try:
        health = observability_manager.check_health()

        return {
            "status": "success",
            "health": health.model_dump(mode="json")
        }

    except Exception:
        logger.exception("Observability health check failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve system health."
        )


# 9.9 AI QUALITY EVALUATION

@router.post("/observability/quality")
async def evaluate_ai_quality(request: QualityEvaluationRequest):

    try:
        evaluation = observability_manager.evaluate_quality(request)

        return {
            "status": "success",
            "message": "AI quality evaluation completed.",
            "evaluation": evaluation.model_dump(mode="json")
        }

    except Exception:
        logger.exception("AI quality evaluation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to evaluate AI response quality."
        )


# 9.10 COMPLETE OBSERVABILITY REPORT

@router.get("/observability/report")
async def get_observability_report():

    try:
        report = observability_manager.generate_report()

        return {
            "status": "success",
            "message": "Observability report generated.",
            "report": report.model_dump(mode="json")
        }

    except Exception:
        logger.exception("Observability report generation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate observability report."
        )
