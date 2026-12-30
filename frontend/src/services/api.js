
const API_BASE_URL = "http://127.0.0.1:8000";

export const API_PREFIX = "/api/v1/requests";


// =====================================================
// REUSABLE API REQUEST HANDLER
// No authentication or JWT required.
// =====================================================

export async function apiRequest(endpoint, options = {}) {

  const headers = {
    Accept: "application/json",

    ...(options.body
      ? { "Content-Type": "application/json" }
      : {}),

    ...options.headers,
  };

  const response = await fetch(
    `${API_BASE_URL}${endpoint}`,
    {
      ...options,
      headers,
    }
  );

  if (response.status === 204) {
    return null;
  }

  const responseText = await response.text();

  let data = null;

  if (responseText) {
    try {
      data = JSON.parse(responseText);
    } catch {
      data = responseText;
    }
  }

  if (!response.ok) {

    const errorMessage =
      typeof data === "object" && data !== null
        ? data.detail || data.message || JSON.stringify(data)
        : data || "API request failed.";

    throw new Error(
      `API Error (${response.status}): ${errorMessage}`
    );
  }

  return data;
}


// =====================================================
// BACKEND HEALTH
// =====================================================

export async function checkBackendHealth() {

  try {

    return await apiRequest("/health");

  } catch (error) {

    console.error("Backend connection error:", error);

    return {
      status: "offline",
    };
  }
}


// =====================================================
// 1. AGENT ORCHESTRATION
// =====================================================

export async function executeAgent(message) {

  return apiRequest(`${API_PREFIX}/execute`, {
    method: "POST",
    body: JSON.stringify({
      message,
    }),
  });
}


export async function getRegisteredAgents() {

  return apiRequest(`${API_PREFIX}/agents`);
}


export async function getAgentExecutions(limit = 50) {

  return apiRequest(
    `${API_PREFIX}/executions?limit=${limit}`
  );
}


export async function getAgentExecution(executionId) {

  return apiRequest(
    `${API_PREFIX}/executions/${encodeURIComponent(executionId)}`
  );
}


// =====================================================
// 2. WORKFLOW ENGINE
// =====================================================

export async function executeWorkflow(
  taskName,
  steps,
  maxRetries = 2
) {

  return apiRequest(`${API_PREFIX}/workflow/execute`, {
    method: "POST",

    body: JSON.stringify({
      task_name: taskName,
      steps,
      max_retries: maxRetries,
    }),
  });
}


export async function getWorkflow(workflowId) {

  return apiRequest(
    `${API_PREFIX}/workflow/${encodeURIComponent(workflowId)}`
  );
}


export async function getWorkflows(limit = 50) {

  return apiRequest(
    `${API_PREFIX}/workflows?limit=${limit}`
  );
}


// =====================================================
// 3. MEMORY & CONTEXT LAYER
// =====================================================

export async function sendMemoryMessage(
  message,
  sessionId = null
) {

  return apiRequest(`${API_PREFIX}/memory/chat`, {
    method: "POST",

    body: JSON.stringify({
      message,
      session_id: sessionId,
    }),
  });
}


export async function getMemoryHistory(sessionId) {

  return apiRequest(
    `${API_PREFIX}/memory/${encodeURIComponent(sessionId)}`
  );
}


// =====================================================
// 4. COMPLIANCE & AUDIT ENGINE
// =====================================================

export async function getAuditLogs(limit = 50) {

  return apiRequest(
    `${API_PREFIX}/compliance/audit?limit=${limit}`
  );
}


export async function createAuditLog(data) {

  return apiRequest(`${API_PREFIX}/compliance/audit`, {
    method: "POST",
    body: JSON.stringify(data),
  });
}


export async function checkPermission(role, permission) {

  return apiRequest(`${API_PREFIX}/compliance/authorize`, {
    method: "POST",

    body: JSON.stringify({
      role,
      permission,
    }),
  });
}


export async function getRolePermissions(role) {

  return apiRequest(
    `${API_PREFIX}/compliance/roles/${encodeURIComponent(role)}`
  );
}


export async function redactSensitiveData(text) {

  return apiRequest(`${API_PREFIX}/compliance/redact`, {
    method: "POST",

    body: JSON.stringify({
      text,
    }),
  });
}


export async function getApprovalRequests() {

  return apiRequest(
    `${API_PREFIX}/compliance/approvals`
  );
}


export async function createApprovalRequest(
  action,
  requestedBy
) {

  return apiRequest(`${API_PREFIX}/compliance/approvals`, {
    method: "POST",

    body: JSON.stringify({
      action,
      requested_by: requestedBy,
    }),
  });
}


export async function reviewApproval(
  approvalId,
  reviewer,
  decision
) {

  return apiRequest(
    `${API_PREFIX}/compliance/approvals/${encodeURIComponent(approvalId)}/review`,
    {
      method: "POST",

      body: JSON.stringify({
        reviewer,
        decision,
      }),
    }
  );
}


export async function evaluateComplianceAction(
  action,
  role = "operator"
) {

  return apiRequest(`${API_PREFIX}/compliance/evaluate`, {
    method: "POST",

    body: JSON.stringify({
      action,
      role,
    }),
  });
}


export async function getCompliancePolicies() {

  return apiRequest(
    `${API_PREFIX}/compliance/policies`
  );
}


// =====================================================
// 5. INTEGRATION LAYER
// =====================================================

export async function getAvailableTools() {

  return apiRequest(
    `${API_PREFIX}/integrations/tools`
  );
}


export async function executeTool(
  toolName,
  argumentsData = {}
) {

  return apiRequest(`${API_PREFIX}/integrations/execute`, {
    method: "POST",

    body: JSON.stringify({
      tool_name: toolName,
      arguments: argumentsData,
    }),
  });
}


// =====================================================
// 6. AUTONOMOUS PLANNING SYSTEM
// =====================================================

export async function generatePlan(objective) {

  return apiRequest(`${API_PREFIX}/planning/generate`, {
    method: "POST",

    body: JSON.stringify({
      objective,
    }),
  });
}


export async function getPlan(planId) {

  return apiRequest(
    `${API_PREFIX}/planning/${encodeURIComponent(planId)}`
  );
}


export async function getPlans() {

  return apiRequest(
    `${API_PREFIX}/planning`
  );
}


export async function executePlan(planId) {

  return apiRequest(
    `${API_PREFIX}/planning/${encodeURIComponent(planId)}/execute`,
    {
      method: "POST",
    }
  );
}


// =====================================================
// 7. KNOWLEDGE INTELLIGENCE ENGINE
// =====================================================

export async function ingestKnowledgeDocument(documentData) {

  return apiRequest(`${API_PREFIX}/knowledge/ingest`, {
    method: "POST",

    body: JSON.stringify(documentData),
  });
}


export async function searchKnowledge(searchData) {

  return apiRequest(`${API_PREFIX}/knowledge/search`, {
    method: "POST",

    body: JSON.stringify(searchData),
  });
}


export async function getKnowledgeStats() {

  return apiRequest(
    `${API_PREFIX}/knowledge/stats`
  );
}


// =====================================================
// 8. AI PERFORMANCE OPTIMIZATION ENGINE
// =====================================================

export async function getPerformanceResources() {

  return apiRequest(
    `${API_PREFIX}/performance/resources`
  );
}


export async function getPerformanceReport() {

  return apiRequest(
    `${API_PREFIX}/performance/report`
  );
}


export async function getPerformanceHistory() {

  return apiRequest(
    `${API_PREFIX}/performance/history`
  );
}


export async function recordPerformanceMetric(
  operation,
  durationSeconds,
  status = "success"
) {

  return apiRequest(`${API_PREFIX}/performance/record`, {
    method: "POST",

    body: JSON.stringify({
      operation,
      duration_seconds: durationSeconds,
      status,
    }),
  });
}


export async function clearPerformanceHistory() {

  return apiRequest(
    `${API_PREFIX}/performance/history`,
    {
      method: "DELETE",
    }
  );
}


// =====================================================
// 9. AI OBSERVABILITY FRAMEWORK
// =====================================================

export async function getObservabilityHealth() {

  return apiRequest(
    `${API_PREFIX}/observability/health`
  );
}


export async function getObservabilityEvents(limit = 50) {

  return apiRequest(
    `${API_PREFIX}/observability/events?limit=${limit}`
  );
}


export async function recordObservabilityEvent(eventData) {

  return apiRequest(`${API_PREFIX}/observability/events`, {
    method: "POST",

    body: JSON.stringify(eventData),
  });
}


export async function getObservabilityTraces(limit = 50) {

  return apiRequest(
    `${API_PREFIX}/observability/traces?limit=${limit}`
  );
}


export async function startObservabilityTrace(traceData) {

  return apiRequest(`${API_PREFIX}/observability/traces`, {
    method: "POST",

    body: JSON.stringify(traceData),
  });
}


export async function finishObservabilityTrace(
  traceId,
  traceData
) {

  return apiRequest(
    `${API_PREFIX}/observability/traces/${encodeURIComponent(traceId)}/finish`,
    {
      method: "POST",

      body: JSON.stringify(traceData),
    }
  );
}


export async function getObservabilityErrors(limit = 50) {

  return apiRequest(
    `${API_PREFIX}/observability/errors?limit=${limit}`
  );
}


export async function evaluateAIQuality(evaluationData) {

  return apiRequest(`${API_PREFIX}/observability/quality`, {
    method: "POST",

    body: JSON.stringify(evaluationData),
  });
}


export async function getObservabilityReport() {

  return apiRequest(
    `${API_PREFIX}/observability/report`
  );
}
