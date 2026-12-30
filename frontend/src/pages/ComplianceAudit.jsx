
import { useEffect, useState } from "react";

import {
  evaluateComplianceAction,
  getCompliancePolicies,
  getAuditLogs,
} from "../services/api";

import "./ComplianceAudit.css";

// =====================================================
// HELPER: NORMALIZE API RESPONSE ARRAYS
// =====================================================

function getItems(data, keys = []) {
  if (Array.isArray(data)) {
    return data;
  }

  for (const key of keys) {
    if (Array.isArray(data?.[key])) {
      return data[key];
    }
  }

  return [];
}

// =====================================================
// HELPER: COMPLIANCE DECISION BADGE
// =====================================================

function DecisionBadge({ decision }) {
  const value = decision || "UNKNOWN";

  return (
    <span className={`compliance-badge ${value.toLowerCase()}`}>
      {value.replace(/_/g, " ")}
    </span>
  );
}

// =====================================================
// COMPONENT 04: COMPLIANCE & AUDIT ENGINE
// =====================================================

export default function ComplianceAudit() {
  // Form state
  const [action, setAction] = useState("read_dashboard");
  const [role, setRole] = useState("operator");

  // API data
  const [evaluation, setEvaluation] = useState(null);
  const [policies, setPolicies] = useState(null);
  const [auditLogs, setAuditLogs] = useState([]);

  // Loading and error states
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [error, setError] = useState("");

  // ===================================================
  // LOAD POLICY CONFIGURATION AND AUDIT LOGS
  // ===================================================

  async function loadDashboardData() {
    setInitialLoading(true);
    setError("");

    try {
      const [policyData, logData] = await Promise.all([
        getCompliancePolicies(),
        getAuditLogs(20),
      ]);

      setPolicies(policyData);

      setAuditLogs(
        getItems(logData, [
          "logs",
          "audit_logs",
          "items",
          "results",
        ])
      );
    } catch (err) {
      console.error("Compliance dashboard error:", err);

      setError(
        err.message || "Unable to load compliance information."
      );
    } finally {
      setInitialLoading(false);
    }
  }

  useEffect(() => {
    loadDashboardData();
  }, []);

  // ===================================================
  // EVALUATE COMPLIANCE ACTION
  // ===================================================

  async function handleEvaluate(event) {
    event.preventDefault();

    if (!action.trim()) {
      setError("Please enter an action to evaluate.");
      return;
    }

    setLoading(true);
    setError("");
    setEvaluation(null);

    try {
      const response = await evaluateComplianceAction(
        action.trim(),
        role
      );

      const result =
        response?.compliance_evaluation || response;

      setEvaluation(result);

      // Refresh audit logs after evaluation.
      try {
        const logData = await getAuditLogs(20);

        setAuditLogs(
          getItems(logData, [
            "logs",
            "audit_logs",
            "items",
            "results",
          ])
        );
      } catch (logError) {
        console.error("Unable to refresh audit logs:", logError);
      }
    } catch (err) {
      console.error("Compliance evaluation error:", err);

      setError(
        err.message || "Compliance evaluation failed."
      );
    } finally {
      setLoading(false);
    }
  }

  // ===================================================
  // POLICY AND RISK DATA
  // ===================================================

  const risk = evaluation?.risk;
  const policy = evaluation?.policy;

  const blockedActions =
    policies?.policies?.blocked_actions ||
    policies?.blocked_actions ||
    [];

  const approvalActions =
    policies?.policies?.approval_required_actions ||
    policies?.approval_required_actions ||
    [];

  const riskLevels =
    policies?.risk_levels ||
    policies?.policies?.risk_levels ||
    {};

  const riskScore = Number(risk?.risk_score ?? 0);

  const riskPercentage = Math.min(
    100,
    Math.max(0, riskScore)
  );

  // ===================================================
  // UI
  // ===================================================

  return (
    <div className="compliance-page">

      {/* PAGE HEADER */}

      <div className="compliance-heading">
        <div>
          <div className="eyebrow">
            CORE COMPONENT / COMPONENT 04
          </div>

          <h1>Compliance &amp; Audit Engine</h1>

          <p>
            Enforce system policies, assess operational risks,
            and maintain an auditable record of system activities.
          </p>
        </div>

        <div className="compliance-status">
          <span className="status-dot" />
          Policy Engine Active
        </div>
      </div>

      {/* ERROR MESSAGE */}

      {error && (
        <div className="compliance-error">
          {error}
        </div>
      )}

      {/* STATISTICS */}

      <div className="compliance-stats">

        <div className="compliance-stat-card">
          <span className="stat-label">
            Blocked Actions
          </span>

          <strong>{blockedActions.length}</strong>

          <span className="stat-description">
            Prohibited by policy
          </span>
        </div>

        <div className="compliance-stat-card">
          <span className="stat-label">
            Approval Required
          </span>

          <strong>{approvalActions.length}</strong>

          <span className="stat-description">
            Require administrator approval
          </span>
        </div>

        <div className="compliance-stat-card">
          <span className="stat-label">
            Audit Records
          </span>

          <strong>{auditLogs.length}</strong>

          <span className="stat-description">
            Recently retrieved records
          </span>
        </div>

        <div className="compliance-stat-card">
          <span className="stat-label">
            Policy Version
          </span>

          <strong>
            {policies?.policy_version ||
              policies?.policies?.policy_version ||
              "—"}
          </strong>

          <span className="stat-description">
            Active policy configuration
          </span>
        </div>

      </div>

      {/* MAIN GRID */}

      <div className="compliance-main-grid">

        {/* ACTION EVALUATION FORM */}

        <section className="compliance-panel">

          <div className="panel-heading">
            <div>
              <span className="panel-eyebrow">
                POLICY EVALUATION
              </span>

              <h2>Evaluate System Action</h2>
            </div>

            <span className="panel-icon">⚖</span>
          </div>

          <p className="panel-description">
            Check whether an action is permitted, prohibited,
            or requires administrator approval.
          </p>

          <form
            onSubmit={handleEvaluate}
            className="evaluation-form"
          >

            <label htmlFor="compliance-action">
              Action
            </label>

            <input
              id="compliance-action"
              type="text"
              value={action}
              onChange={(event) =>
                setAction(event.target.value)
              }
              placeholder="Enter action, e.g. delete_record"
            />

            <label htmlFor="compliance-role">
              User Role
            </label>

            <select
              id="compliance-role"
              value={role}
              onChange={(event) =>
                setRole(event.target.value)
              }
            >
              <option value="admin">
                Administrator
              </option>

              <option value="operator">
                Operator
              </option>

              <option value="viewer">
                Viewer
              </option>
            </select>

            <button type="submit" disabled={loading}>
              {loading
                ? "Evaluating..."
                : "Evaluate Action"}
            </button>

          </form>

          {/* EXAMPLE ACTIONS */}

          <div className="example-actions">

            <span>Try an example</span>

            <div>
              {[
                "read_dashboard",
                "delete_record",
                "disable_audit_logging",
              ].map((item) => (
                <button
                  type="button"
                  key={item}
                  onClick={() => setAction(item)}
                >
                  {item}
                </button>
              ))}
            </div>

          </div>

        </section>

        {/* EVALUATION RESULT */}

        <section className="compliance-panel evaluation-result-panel">

          <div className="panel-heading">
            <div>
              <span className="panel-eyebrow">
                EVALUATION OUTPUT
              </span>

              <h2>Compliance Decision</h2>
            </div>

            <span className="panel-icon">◈</span>
          </div>

          {!evaluation ? (

            <div className="empty-evaluation">

              <div className="empty-evaluation-icon">
                ⚖
              </div>

              <h3>No Evaluation Yet</h3>

              <p>
                Submit an action to see its policy decision
                and risk assessment.
              </p>

            </div>

          ) : (

            <div className="evaluation-output">

              <div className="decision-row">
                <span>Final Decision</span>

                <DecisionBadge
                  decision={evaluation.decision}
                />
              </div>

              <div className="decision-reason">
                {evaluation.reason}
              </div>

              <div className="result-divider" />

              <div className="result-detail">
                <span>Action</span>

                <strong>
                  {evaluation.action}
                </strong>
              </div>

              <div className="result-detail">
                <span>Role</span>

                <strong>
                  {evaluation.role}
                </strong>
              </div>

              <div className="result-detail">
                <span>Permission Granted</span>

                <strong>
                  {evaluation.permission_granted
                    ? "Yes"
                    : "No"}
                </strong>
              </div>

              <div className="result-divider" />

              {/* RISK ASSESSMENT */}

              <div className="risk-heading">
                <strong>Risk Assessment</strong>

                <span
                  className={`risk-label ${
                    (risk?.risk_level || "low").toLowerCase()
                  }`}
                >
                  {risk?.risk_level || "UNKNOWN"} RISK
                </span>
              </div>

              <div className="risk-score-row">
                <strong>
                  {risk?.risk_score ?? "—"}
                </strong>

                <span>/ 100 Risk Score</span>
              </div>

              <div className="risk-track">

                <div
                  className={`risk-fill ${
                    (risk?.risk_level || "low").toLowerCase()
                  }`}
                  style={{
                    width: `${riskPercentage}%`,
                  }}
                />

              </div>

              <p className="risk-reason">
                {risk?.reason ||
                  "No risk assessment available."}
              </p>

              {policy && (
                <div className="policy-match">
                  <span>Matched Policy Rule</span>

                  <strong>
                    {policy.matched_rule || "—"}
                  </strong>
                </div>
              )}

            </div>

          )}

        </section>

      </div>

      {/* LOWER GRID */}

      <div className="compliance-lower-grid">

        {/* ACTIVE POLICIES */}

        <section className="compliance-panel">

          <div className="panel-heading">
            <div>
              <span className="panel-eyebrow">
                POLICY CONFIGURATION
              </span>

              <h2>Active System Policies</h2>
            </div>
          </div>

          {initialLoading ? (

            <p className="muted-message">
              Loading policies...
            </p>

          ) : (

            <>

              {/* PROHIBITED ACTIONS */}

              <div className="policy-section">

                <h3>Prohibited Actions</h3>

                {blockedActions.length > 0 ? (

                  blockedActions.map((item) => (

                    <div
                      className="policy-item blocked"
                      key={item}
                    >
                      <span className="policy-indicator" />

                      <span>{item}</span>

                      <strong>DENY</strong>
                    </div>

                  ))

                ) : (

                  <p className="muted-message">
                    No blocked actions configured.
                  </p>

                )}

              </div>

              {/* APPROVAL REQUIRED ACTIONS */}

              <div className="policy-section">

                <h3>Approval Required Actions</h3>

                {approvalActions.length > 0 ? (

                  approvalActions.map((item) => (

                    <div
                      className="policy-item approval"
                      key={item}
                    >
                      <span className="policy-indicator" />

                      <span>{item}</span>

                      <strong>APPROVAL</strong>
                    </div>

                  ))

                ) : (

                  <p className="muted-message">
                    No approval rules configured.
                  </p>

                )}

              </div>

              {/* RISK CLASSIFICATION */}

              <div className="policy-section">

                <h3>Risk Classification</h3>

                {Object.entries(riskLevels).length > 0 ? (

                  Object.entries(riskLevels).map(
                    ([level, score]) => (

                      <div
                        className="risk-level-item"
                        key={level}
                      >
                        <span>{level}</span>

                        <strong>{score}</strong>
                      </div>

                    )
                  )

                ) : (

                  <p className="muted-message">
                    Risk classification levels are not available.
                  </p>

                )}

              </div>

            </>

          )}

        </section>

        {/* AUDIT LOGS */}

        <section className="compliance-panel audit-panel">

          <div className="panel-heading">
            <div>
              <span className="panel-eyebrow">
                ACTIVITY MONITORING
              </span>

              <h2>Recent Audit Logs</h2>
            </div>

            <button
              type="button"
              className="refresh-button"
              onClick={loadDashboardData}
              disabled={initialLoading}
            >
              Refresh
            </button>
          </div>

          {initialLoading ? (

            <p className="muted-message">
              Loading audit records...
            </p>

          ) : auditLogs.length === 0 ? (

            <div className="empty-audit">
              No audit records available yet.
            </div>

          ) : (

            <div className="audit-list">

              {auditLogs.map((log, index) => (

                <div
                  className="audit-item"
                  key={log.id || index}
                >

                  <div className="audit-item-top">

                    <strong>
                      {log.action || "System activity"}
                    </strong>

                    <span
                      className={`audit-status ${
                        (log.status || "unknown").toLowerCase()
                      }`}
                    >
                      {log.status || "Unknown"}
                    </span>

                  </div>

                  <div className="audit-meta">

                    <span>
                      Actor: {log.actor || "System"}
                    </span>

                    <span>
                      Resource: {log.resource || "—"}
                    </span>

                  </div>

                  <time>
                    {log.created_at
                      ? new Date(
                          log.created_at
                        ).toLocaleString()
                      : "Timestamp unavailable"}
                  </time>

                </div>

              ))}

            </div>

          )}

        </section>

      </div>

    </div>
  );
}
