
import { useEffect, useState, useCallback } from "react";
import {
  Activity,
  HeartPulse,
  Radio,
  GitBranch,
  AlertTriangle,
  ShieldCheck,
  RefreshCw,
  Play,
  CheckCircle,
  XCircle,
  Clock,
  Plus,
  Search,
  BarChart3
} from "lucide-react";

import "./Observability.css";

const API_BASE =
  "http://127.0.0.1:8000/api/v1/requests";

function Observability() {

  const [health, setHealth] = useState(null);
  const [events, setEvents] = useState([]);
  const [traces, setTraces] = useState([]);
  const [errors, setErrors] = useState([]);
  const [report, setReport] = useState(null);

  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [eventForm, setEventForm] = useState({
    event_type: "SYSTEM_EVENT",
    component: "Agent Orchestration",
    message: "",
    severity: "INFO"
  });

  const [traceForm, setTraceForm] = useState({
    operation: "agent_execution",
    component: "Agent Orchestration",
    input_summary: ""
  });

  const [qualityForm, setQualityForm] = useState({
    response: "",
    execution_status: "SUCCESS",
    retrieval_source_count: 0
  });

  const [qualityResult, setQualityResult] = useState(null);

  const request = async (endpoint, options = {}) => {

    const response = await fetch(
      `${API_BASE}${endpoint}`,
      {
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
          ...options.headers
        },
        ...options
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "API request failed."
      );
    }

    return data;
  };

  const loadDashboard = useCallback(async () => {

    setLoading(true);
    setError("");

    try {

      const [
        healthData,
        eventData,
        traceData,
        errorData,
        reportData
      ] = await Promise.all([

        request("/observability/health"),

        request("/observability/events?limit=50"),

        request("/observability/traces?limit=50"),

        request("/observability/errors?limit=50"),

        request("/observability/report")

      ]);

      setHealth(healthData.health);
      setEvents(eventData.events || []);
      setTraces(traceData.traces || []);
      setErrors(errorData.errors || []);
      setReport(reportData.report);

    } catch (err) {

      setError(err.message);

    } finally {

      setLoading(false);

    }

  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const submitEvent = async (e) => {

    e.preventDefault();
    setMessage("");
    setError("");

    try {

      await request("/observability/events", {
        method: "POST",
        body: JSON.stringify(eventForm)
      });

      setMessage("Observability event recorded successfully.");

      setEventForm({
        event_type: "SYSTEM_EVENT",
        component: "Agent Orchestration",
        message: "",
        severity: "INFO"
      });

      loadDashboard();

    } catch (err) {
      setError(err.message);
    }

  };

  const startTrace = async (e) => {

    e.preventDefault();
    setMessage("");
    setError("");

    try {

      const result = await request(
        "/observability/traces",
        {
          method: "POST",
          body: JSON.stringify(traceForm)
        }
      );

      setMessage(
        `Trace started: ${result.trace.trace_id}`
      );

      setTraceForm({
        operation: "agent_execution",
        component: "Agent Orchestration",
        input_summary: ""
      });

      loadDashboard();

    } catch (err) {
      setError(err.message);
    }

  };

  const finishTrace = async (traceId, status) => {

    setMessage("");
    setError("");

    try {

      await request(
        `/observability/traces/${traceId}/finish`,
        {
          method: "POST",
          body: JSON.stringify({
            status,
            output_summary:
              status === "SUCCESS"
                ? "Execution completed successfully."
                : "Execution failed."
          })
        }
      );

      setMessage("Execution trace updated successfully.");

      loadDashboard();

    } catch (err) {
      setError(err.message);
    }

  };

  const evaluateQuality = async (e) => {

    e.preventDefault();
    setMessage("");
    setError("");
    setQualityResult(null);

    try {

      const result = await request(
        "/observability/quality",
        {
          method: "POST",
          body: JSON.stringify({
            ...qualityForm,
            retrieval_source_count: Number(
              qualityForm.retrieval_source_count
            )
          })
        }
      );

      setQualityResult(result.evaluation);

      setMessage("AI quality evaluation completed.");

      loadDashboard();

    } catch (err) {
      setError(err.message);
    }

  };

  const getStatusClass = (status) => {

    const value = String(status || "").toUpperCase();

    if (
      ["HEALTHY", "SUCCESS", "COMPLETED", "EXCELLENT", "GOOD"].includes(value)
    ) {
      return "obs-status success";
    }

    if (
      ["RUNNING", "DEGRADED", "FAIR", "WARNING"].includes(value)
    ) {
      return "obs-status warning";
    }

    if (
      ["FAILED", "UNHEALTHY", "ERROR", "POOR"].includes(value)
    ) {
      return "obs-status danger";
    }

    return "obs-status neutral";
  };

  const formatDate = (value) => {

    if (!value) return "—";

    return new Date(value).toLocaleString();

  };

  return (

    <div className="dashboard observability-page">

      <div className="page-heading obs-heading">

        <div>
          <div className="obs-eyebrow">
            PHASE 2 / COMPONENT 09
          </div>

          <h1>AI Observability Framework</h1>

          <p>
            Monitor system events, execution traces,
            application errors, health and AI quality.
          </p>
        </div>

        <button
          className="obs-refresh-button"
          onClick={loadDashboard}
          disabled={loading}
        >
          <RefreshCw size={16} />
          {loading ? "Refreshing..." : "Refresh"}
        </button>

      </div>

      {message && (
        <div className="obs-alert success-alert">
          <CheckCircle size={17} />
          {message}
        </div>
      )}

      {error && (
        <div className="obs-alert error-alert">
          <AlertTriangle size={17} />
          {error}
        </div>
      )}

      {/* SYSTEM HEALTH */}

      <section className="obs-health-panel">

        <div className="obs-health-icon">
          <HeartPulse size={25} />
        </div>

        <div className="obs-health-info">

          <span>BACKEND SYSTEM HEALTH</span>

          <h2>
            {health?.overall_status || "Checking..."}
          </h2>

          <p>
            Application and observability database health
          </p>

        </div>

        <div className={getStatusClass(health?.overall_status)}>
          {health?.overall_status || "UNKNOWN"}
        </div>

      </section>

      {/* METRIC CARDS */}

      <section className="obs-metrics-grid">

        <div className="obs-metric-card">
          <div className="obs-metric-top">
            <span>Total Events</span>
            <Radio size={20} />
          </div>

          <h2>{report?.total_events ?? 0}</h2>

          <p>Recorded system events</p>
        </div>

        <div className="obs-metric-card">
          <div className="obs-metric-top">
            <span>Total Traces</span>
            <GitBranch size={20} />
          </div>

          <h2>{report?.total_traces ?? 0}</h2>

          <p>Tracked executions</p>
        </div>

        <div className="obs-metric-card">
          <div className="obs-metric-top">
            <span>Successful Traces</span>
            <CheckCircle size={20} />
          </div>

          <h2>{report?.successful_traces ?? 0}</h2>

          <p>Successfully completed</p>
        </div>

        <div className="obs-metric-card">
          <div className="obs-metric-top">
            <span>Failed Traces</span>
            <XCircle size={20} />
          </div>

          <h2>{report?.failed_traces ?? 0}</h2>

          <p>Failed executions</p>
        </div>

        <div className="obs-metric-card">
          <div className="obs-metric-top">
            <span>Application Errors</span>
            <AlertTriangle size={20} />
          </div>

          <h2>{report?.total_errors ?? 0}</h2>

          <p>Captured application errors</p>
        </div>

        <div className="obs-metric-card">
          <div className="obs-metric-top">
            <span>Quality Evaluations</span>
            <ShieldCheck size={20} />
          </div>

          <h2>{report?.quality_evaluations ?? 0}</h2>

          <p>AI response evaluations</p>
        </div>

      </section>

      {/* EVENT AND TRACE MANAGEMENT */}

      <section className="obs-two-column">

        <div className="obs-panel">

          <div className="obs-panel-heading">
            <Radio size={19} />
            <h3>Record System Event</h3>
          </div>

          <form onSubmit={submitEvent} className="obs-form">

            <label>Event Type</label>

            <input
              value={eventForm.event_type}
              onChange={(e) =>
                setEventForm({
                  ...eventForm,
                  event_type: e.target.value
                })
              }
              required
            />

            <label>Component</label>

            <select
              value={eventForm.component}
              onChange={(e) =>
                setEventForm({
                  ...eventForm,
                  component: e.target.value
                })
              }
            >
              <option>Agent Orchestration</option>
              <option>Workflow Engine</option>
              <option>Memory & Context Layer</option>
              <option>Compliance & Audit Engine</option>
              <option>Integration Layer</option>
              <option>Autonomous Planning System</option>
              <option>Knowledge Intelligence Engine</option>
              <option>AI Performance Optimization Engine</option>
              <option>AI Observability Framework</option>
            </select>

            <label>Severity</label>

            <select
              value={eventForm.severity}
              onChange={(e) =>
                setEventForm({
                  ...eventForm,
                  severity: e.target.value
                })
              }
            >
              <option>INFO</option>
              <option>WARNING</option>
              <option>ERROR</option>
              <option>CRITICAL</option>
            </select>

            <label>Event Message</label>

            <textarea
              rows="3"
              placeholder="Describe the event..."
              value={eventForm.message}
              onChange={(e) =>
                setEventForm({
                  ...eventForm,
                  message: e.target.value
                })
              }
              required
            />

            <button className="obs-primary-button" type="submit">
              <Plus size={16} />
              Record Event
            </button>

          </form>

        </div>

        <div className="obs-panel">

          <div className="obs-panel-heading">
            <GitBranch size={19} />
            <h3>Start Execution Trace</h3>
          </div>

          <form onSubmit={startTrace} className="obs-form">

            <label>Operation</label>

            <input
              value={traceForm.operation}
              onChange={(e) =>
                setTraceForm({
                  ...traceForm,
                  operation: e.target.value
                })
              }
              required
            />

            <label>Component</label>

            <select
              value={traceForm.component}
              onChange={(e) =>
                setTraceForm({
                  ...traceForm,
                  component: e.target.value
                })
              }
            >
              <option>Agent Orchestration</option>
              <option>Workflow Engine</option>
              <option>Memory & Context Layer</option>
              <option>Autonomous Planning System</option>
              <option>Knowledge Intelligence Engine</option>
            </select>

            <label>Input Summary</label>

            <textarea
              rows="3"
              placeholder="Describe the execution input..."
              value={traceForm.input_summary}
              onChange={(e) =>
                setTraceForm({
                  ...traceForm,
                  input_summary: e.target.value
                })
              }
              required
            />

            <button className="obs-primary-button" type="submit">
              <Play size={16} />
              Start Trace
            </button>

          </form>

        </div>

      </section>

      {/* EXECUTION TRACES */}

      <section className="obs-panel">

        <div className="obs-panel-heading">
          <Activity size={19} />
          <h3>Execution Traces</h3>
          <span className="obs-count">{traces.length}</span>
        </div>

        <div className="obs-table-wrapper">

          <table className="obs-table">

            <thead>
              <tr>
                <th>Operation</th>
                <th>Component</th>
                <th>Status</th>
                <th>Duration</th>
                <th>Started At</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>

              {traces.length === 0 ? (

                <tr>
                  <td colSpan="6" className="obs-empty">
                    No execution traces available.
                  </td>
                </tr>

              ) : (

                traces.map((trace) => (

                  <tr key={trace.trace_id}>

                    <td>
                      <strong>{trace.operation}</strong>
                      <small>{trace.trace_id}</small>
                    </td>

                    <td>{trace.component}</td>

                    <td>
                      <span className={getStatusClass(trace.status)}>
                        {trace.status}
                      </span>
                    </td>

                    <td>
                      {trace.duration_ms != null
                        ? `${trace.duration_ms} ms`
                        : "—"}
                    </td>

                    <td>{formatDate(trace.started_at)}</td>

                    <td>

                      {trace.status === "RUNNING" ? (

                        <div className="obs-action-buttons">

                          <button
                            title="Finish successfully"
                            onClick={() =>
                              finishTrace(trace.trace_id, "SUCCESS")
                            }
                          >
                            <CheckCircle size={16} />
                          </button>

                          <button
                            title="Mark as failed"
                            onClick={() =>
                              finishTrace(trace.trace_id, "FAILED")
                            }
                          >
                            <XCircle size={16} />
                          </button>

                        </div>

                      ) : (
                        <span className="obs-muted">Completed</span>
                      )}

                    </td>

                  </tr>

                ))

              )}

            </tbody>

          </table>

        </div>

      </section>

      {/* AI QUALITY EVALUATION */}

      <section className="obs-panel">

        <div className="obs-panel-heading">
          <ShieldCheck size={19} />
          <h3>AI Quality Evaluation</h3>
        </div>

        <form
          onSubmit={evaluateQuality}
          className="obs-quality-form"
        >

          <div>
            <label>AI Response</label>

            <textarea
              rows="4"
              placeholder="Enter the AI-generated response..."
              value={qualityForm.response}
              onChange={(e) =>
                setQualityForm({
                  ...qualityForm,
                  response: e.target.value
                })
              }
              required
            />
          </div>

          <div>
            <label>Execution Status</label>

            <select
              value={qualityForm.execution_status}
              onChange={(e) =>
                setQualityForm({
                  ...qualityForm,
                  execution_status: e.target.value
                })
              }
            >
              <option>SUCCESS</option>
              <option>FAILED</option>
            </select>
          </div>

          <div>
            <label>Retrieved Knowledge Sources</label>

            <input
              type="number"
              min="0"
              value={qualityForm.retrieval_source_count}
              onChange={(e) =>
                setQualityForm({
                  ...qualityForm,
                  retrieval_source_count: e.target.value
                })
              }
            />
          </div>

          <button className="obs-primary-button" type="submit">
            <ShieldCheck size={16} />
            Evaluate Response
          </button>

        </form>

        {qualityResult && (

          <div className="obs-quality-result">

            <div>
              <span>Evaluation Score</span>
              <h2>{qualityResult.score}/100</h2>
            </div>

            <div>
              <span>Rating</span>
              <h2 className={getStatusClass(qualityResult.rating)}>
                {qualityResult.rating}
              </h2>
            </div>

            <div>
              <span>Knowledge Sources</span>
              <h2>{qualityResult.retrieval_source_count}</h2>
            </div>

            {qualityResult.suggestions?.map((item, index) => (
              <p key={index}>• {item}</p>
            ))}

          </div>

        )}

      </section>

      {/* EVENT LOG */}

      <section className="obs-panel">

        <div className="obs-panel-heading">
          <Radio size={19} />
          <h3>Recent System Events</h3>
          <span className="obs-count">{events.length}</span>
        </div>

        <div className="obs-table-wrapper">

          <table className="obs-table">

            <thead>
              <tr>
                <th>Event</th>
                <th>Component</th>
                <th>Severity</th>
                <th>Message</th>
                <th>Timestamp</th>
              </tr>
            </thead>

            <tbody>

              {events.length === 0 ? (

                <tr>
                  <td colSpan="5" className="obs-empty">
                    No system events recorded.
                  </td>
                </tr>

              ) : (

                events.map((event) => (

                  <tr key={event.event_id}>

                    <td><strong>{event.event_type}</strong></td>

                    <td>{event.component}</td>

                    <td>
                      <span className={getStatusClass(event.severity)}>
                        {event.severity}
                      </span>
                    </td>

                    <td>{event.message}</td>

                    <td>{formatDate(event.timestamp)}</td>

                  </tr>

                ))

              )}

            </tbody>

          </table>

        </div>

      </section>

      {/* APPLICATION ERRORS */}

      <section className="obs-panel">

        <div className="obs-panel-heading">
          <AlertTriangle size={19} />
          <h3>Application Errors</h3>
          <span className="obs-count">{errors.length}</span>
        </div>

        {errors.length === 0 ? (

          <div className="obs-empty-block">
            <CheckCircle size={24} />
            <p>No application errors have been captured.</p>
          </div>

        ) : (

          <div className="obs-error-list">

            {errors.map((item) => (

              <div className="obs-error-item" key={item.error_id}>

                <div>
                  <strong>{item.component}</strong>
                  <p>{item.exception_type}: {item.message}</p>
                  <small>{formatDate(item.timestamp)}</small>
                </div>

                <span className={getStatusClass(item.severity)}>
                  {item.severity}
                </span>

              </div>

            ))}

          </div>

        )}

      </section>

      {/* COMPLETE REPORT */}

      <section className="obs-panel">

        <div className="obs-panel-heading">
          <BarChart3 size={19} />
          <h3>Observability Summary</h3>
        </div>

        {report ? (

          <div className="obs-report-grid">

            <div>
              <span>Total Events</span>
              <strong>{report.total_events}</strong>
            </div>

            <div>
              <span>Total Traces</span>
              <strong>{report.total_traces}</strong>
            </div>

            <div>
              <span>Successful Traces</span>
              <strong>{report.successful_traces}</strong>
            </div>

            <div>
              <span>Failed Traces</span>
              <strong>{report.failed_traces}</strong>
            </div>

            <div>
              <span>Total Errors</span>
              <strong>{report.total_errors}</strong>
            </div>

            <div>
              <span>Quality Evaluations</span>
              <strong>{report.quality_evaluations}</strong>
            </div>

          </div>

        ) : (

          <p className="obs-muted">Report not available.</p>

        )}

      </section>

    </div>

  );

}

export default Observability;
