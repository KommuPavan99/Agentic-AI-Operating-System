
import { useEffect, useMemo, useState } from "react";
import {
  executeWorkflow,
  getWorkflows,
  getWorkflow,
} from "../services/api";
import "./WorkflowEngine.css";

function normalizeWorkflows(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.workflows)) return data.workflows;
  if (Array.isArray(data?.items)) return data.items;
  if (Array.isArray(data?.results)) return data.results;
  return [];
}

function StatusBadge({ status }) {
  const value = String(status || "pending").toLowerCase();

  return (
    <span className={`workflow-status status-${value}`}>
      {value}
    </span>
  );
}

export default function WorkflowEngine() {
  const [taskName, setTaskName] = useState("");
  const [steps, setSteps] = useState([""]);
  const [maxRetries, setMaxRetries] = useState(2);

  const [workflows, setWorkflows] = useState([]);
  const [selectedWorkflow, setSelectedWorkflow] = useState(null);

  const [loading, setLoading] = useState(true);
  const [executing, setExecuting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function loadWorkflows() {
    try {
      const data = await getWorkflows(50);
      setWorkflows(normalizeWorkflows(data));
      setError("");
    } catch (err) {
      setError(`Unable to load workflow history: ${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadWorkflows();
  }, []);

  const statistics = useMemo(() => {
    return {
      total: workflows.length,
      running: workflows.filter(
        (item) => item.status === "running"
      ).length,
      completed: workflows.filter(
        (item) => item.status === "completed"
      ).length,
      failed: workflows.filter(
        (item) => item.status === "failed"
      ).length,
    };
  }, [workflows]);

  function updateStep(index, value) {
    setSteps((current) =>
      current.map((step, i) => (i === index ? value : step))
    );
  }

  function addStep() {
    setSteps((current) => [...current, ""]);
  }

  function removeStep(index) {
    setSteps((current) => current.filter((_, i) => i !== index));
  }

  async function handleExecute(event) {
    event.preventDefault();

    const cleanTaskName = taskName.trim();
    const cleanSteps = steps
      .map((step) => step.trim())
      .filter(Boolean);

    if (!cleanTaskName) {
      setError("Please enter a workflow name.");
      return;
    }

    if (cleanSteps.length === 0) {
      setError("Please add at least one workflow step.");
      return;
    }

    setExecuting(true);
    setError("");
    setSuccess("");
    setSelectedWorkflow(null);

    try {
      const response = await executeWorkflow(
        cleanTaskName,
        cleanSteps,
        Number(maxRetries)
      );

      const workflow = response?.workflow || response;

      if (workflow?.workflow_id) {
        setSelectedWorkflow(workflow);
      }

      setSuccess(
        response?.message ||
        `Workflow execution ${workflow?.status || "submitted"}.`
      );

      setTaskName("");
      setSteps([""]);

      await loadWorkflows();

      if (workflow?.workflow_id) {
        try {
          const details = await getWorkflow(workflow.workflow_id);
          setSelectedWorkflow(details?.workflow || details);
        } catch {
          // Keep the execution response if detail retrieval fails.
        }
      }
    } catch (err) {
      setError(`Workflow execution failed: ${err.message}`);
    } finally {
      setExecuting(false);
    }
  }

  async function openWorkflow(workflowId) {
    try {
      setError("");
      const data = await getWorkflow(workflowId);
      setSelectedWorkflow(data?.workflow || data);
    } catch (err) {
      setError(`Unable to load workflow details: ${err.message}`);
    }
  }

  const selectedSteps =
    selectedWorkflow?.steps ||
    selectedWorkflow?.results ||
    [];

  return (
    <div className="dashboard workflow-page">

      {/* PAGE HEADER */}
      <div className="page-heading workflow-heading">
        <div>
          <div className="eyebrow">CORE COMPONENT / COMPONENT 02</div>
          <h1>Workflow Engine</h1>
          <p>
            Design, execute and monitor multi-step AI workflows
            through centralized orchestration.
          </p>
        </div>

        <div className="workflow-engine-label">
          <span className="online-dot"></span>
          Workflow Management
        </div>
      </div>

      {/* ALERTS */}
      {error && (
        <div className="workflow-alert workflow-alert-error">
          {error}
          <button onClick={() => setError("")}>×</button>
        </div>
      )}

      {success && (
        <div className="workflow-alert workflow-alert-success">
          {success}
          <button onClick={() => setSuccess("")}>×</button>
        </div>
      )}

      {/* STATISTICS */}
      <section className="workflow-stats">

        <div className="workflow-stat-card">
          <div className="workflow-stat-icon purple">◈</div>
          <div>
            <span>Total Workflows</span>
            <h2>{statistics.total}</h2>
          </div>
        </div>

        <div className="workflow-stat-card">
          <div className="workflow-stat-icon blue">◷</div>
          <div>
            <span>Running</span>
            <h2>{statistics.running}</h2>
          </div>
        </div>

        <div className="workflow-stat-card">
          <div className="workflow-stat-icon green">✓</div>
          <div>
            <span>Completed</span>
            <h2>{statistics.completed}</h2>
          </div>
        </div>

        <div className="workflow-stat-card">
          <div className="workflow-stat-icon red">!</div>
          <div>
            <span>Failed</span>
            <h2>{statistics.failed}</h2>
          </div>
        </div>

      </section>

      {/* MAIN CONTENT */}
      <section className="workflow-main-grid">

        {/* CREATE WORKFLOW */}
        <div className="workflow-panel create-workflow-panel">

          <div className="workflow-panel-heading">
            <div>
              <div className="eyebrow">WORKFLOW DESIGNER</div>
              <h2>Create Workflow</h2>
              <p>Define your task and its execution steps.</p>
            </div>
            <div className="panel-icon">＋</div>
          </div>

          <form onSubmit={handleExecute}>

            <label htmlFor="workflow-name">Workflow Name</label>
            <input
              id="workflow-name"
              type="text"
              placeholder="e.g. AI Research Workflow"
              value={taskName}
              onChange={(event) => setTaskName(event.target.value)}
              disabled={executing}
            />

            <div className="workflow-steps-heading">
              <label>Execution Steps</label>
              <span>{steps.length} steps</span>
            </div>

            <div className="workflow-step-inputs">
              {steps.map((step, index) => (
                <div className="workflow-step-input" key={index}>
                  <div className="workflow-step-number">
                    {index + 1}
                  </div>

                  <input
                    type="text"
                    placeholder={`Describe step ${index + 1}`}
                    value={step}
                    onChange={(event) =>
                      updateStep(index, event.target.value)
                    }
                    disabled={executing}
                  />

                  <button
                    type="button"
                    className="remove-step-button"
                    onClick={() => removeStep(index)}
                    disabled={executing || steps.length === 1}
                    title="Remove step"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>

            <button
              type="button"
              className="add-step-button"
              onClick={addStep}
              disabled={executing}
            >
              + Add Execution Step
            </button>

            <div className="retry-setting">
              <div>
                <label htmlFor="workflow-retries">Maximum Retries</label>
                <p>Number of retry attempts if a step fails.</p>
              </div>

              <select
                id="workflow-retries"
                value={maxRetries}
                onChange={(event) =>
                  setMaxRetries(Number(event.target.value))
                }
                disabled={executing}
              >
                <option value={0}>0 Retries</option>
                <option value={1}>1 Retry</option>
                <option value={2}>2 Retries</option>
                <option value={3}>3 Retries</option>
                <option value={4}>4 Retries</option>
                <option value={5}>5 Retries</option>
              </select>
            </div>

            <button
              type="submit"
              className="execute-workflow-button"
              disabled={executing}
            >
              {executing ? (
                "Executing Workflow..."
              ) : (
                <>
                  <span>▶</span> Execute Workflow
                </>
              )}
            </button>

          </form>
        </div>

        {/* EXECUTION HISTORY */}
        <div className="workflow-panel history-panel">

          <div className="workflow-panel-heading">
            <div>
              <div className="eyebrow">WORKFLOW RECORDS</div>
              <h2>Execution History</h2>
              <p>Previously submitted workflows.</p>
            </div>

            <button
              className="refresh-workflows-button"
              onClick={loadWorkflows}
              disabled={loading || executing}
              title="Refresh history"
            >
              ↻
            </button>
          </div>

          {loading ? (
            <div className="workflow-empty-state">
              Loading workflow history...
            </div>
          ) : workflows.length === 0 ? (
            <div className="workflow-empty-state">
              <div className="empty-workflow-icon">◇</div>
              <h3>No workflows yet</h3>
              <p>Create your first workflow to see its execution history here.</p>
            </div>
          ) : (
            <div className="workflow-history-list">
              {workflows.map((workflow) => (
                <button
                  className={`workflow-history-item ${
                    selectedWorkflow?.workflow_id === workflow.workflow_id
                      ? "selected"
                      : ""
                  }`}
                  key={workflow.workflow_id}
                  onClick={() => openWorkflow(workflow.workflow_id)}
                >
                  <div className="history-item-main">
                    <div className="history-workflow-icon">◇</div>
                    <div className="history-workflow-info">
                      <h3>{workflow.task_name}</h3>
                      <p>
                        {workflow.completed_steps || 0}/
                        {workflow.total_steps || 0} steps completed
                      </p>
                    </div>
                  </div>

                  <StatusBadge status={workflow.status} />
                </button>
              ))}
            </div>
          )}

        </div>
      </section>

      {/* WORKFLOW DETAILS */}
      {selectedWorkflow && (
        <section className="workflow-panel workflow-details-panel">

          <div className="workflow-panel-heading">
            <div>
              <div className="eyebrow">EXECUTION INSPECTOR</div>
              <h2>{selectedWorkflow.task_name}</h2>
              <p>
                Workflow ID: {selectedWorkflow.workflow_id}
              </p>
            </div>

            <StatusBadge status={selectedWorkflow.status} />
          </div>

          <div className="workflow-progress-summary">
            <div>
              <span>Completed</span>
              <strong>{selectedWorkflow.completed_steps || 0}</strong>
            </div>
            <div>
              <span>Total Steps</span>
              <strong>{selectedWorkflow.total_steps || selectedSteps.length}</strong>
            </div>
            <div>
              <span>Failed</span>
              <strong>{selectedWorkflow.failed_steps || 0}</strong>
            </div>
          </div>

          <div className="workflow-detail-steps">
            {selectedSteps.map((step) => (
              <div className="workflow-detail-step" key={step.step_id}>
                <div className="detail-step-number">
                  {step.step_id}
                </div>

                <div className="detail-step-content">
                  <h3>{step.description}</h3>

                  {step.result && (
                    <p className="step-result">{step.result}</p>
                  )}

                  {step.error && (
                    <p className="step-error">{step.error}</p>
                  )}

                  <span className="step-attempts">
                    Attempts: {step.attempts ?? 0}
                  </span>
                </div>

                <StatusBadge status={step.status} />
              </div>
            ))}
          </div>

          {selectedWorkflow.final_result && (
            <div className="workflow-final-result">
              <h3>Final Workflow Result</h3>
              <pre>{selectedWorkflow.final_result}</pre>
            </div>
          )}

        </section>
      )}

    </div>
  );
}
