
import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Cpu,
  Gauge,
  HardDrive,
  Lightbulb,
  RefreshCw,
  Server,
  Trash2,
  TrendingUp,
  XCircle,
  Zap,
} from "lucide-react";

import "./PerformanceOptimization.css";

const API_BASE_URL = "http://127.0.0.1:8000/api/v1/requests";

function MetricCard({ title, value, subtitle, icon: Icon, color }) {
  return (
    <div className="optimization-card metric-card">
      <div className="optimization-card-heading">
        <span>{title}</span>
        <span className={`optimization-icon ${color}`}>
          <Icon size={19} />
        </span>
      </div>

      <div className="optimization-metric-value">{value}</div>
      <div className="optimization-subtitle">{subtitle}</div>
    </div>
  );
}

function SectionHeader({ icon: Icon, title, description }) {
  return (
    <div className="optimization-section-header">
      <div className="optimization-section-icon">
        <Icon size={19} />
      </div>
      <div>
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
    </div>
  );
}

function formatTime(value) {
  if (!value) return "N/A";

  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleString();
}

function formatDuration(seconds) {
  return `${(Number(seconds || 0) * 1000).toFixed(2)} ms`;
}

function ResourceBar({ label, value, icon: Icon }) {
  const percentage = Math.min(100, Math.max(0, Number(value || 0)));

  return (
    <div className="resource-item">
      <div className="resource-label-row">
        <span>
          <Icon size={17} />
          {label}
        </span>
        <strong>{percentage.toFixed(1)}%</strong>
      </div>

      <div className="resource-progress">
        <div
          className={`resource-progress-fill ${
            percentage >= 85
              ? "resource-danger"
              : percentage >= 70
                ? "resource-warning"
                : ""
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}

export default function PerformanceOptimization() {
  const [resources, setResources] = useState(null);
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);
  const [clearing, setClearing] = useState(false);

  const loadPerformanceData = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [resourceResponse, reportResponse, historyResponse] =
        await Promise.all([
          fetch(`${API_BASE_URL}/performance/resources`),
          fetch(`${API_BASE_URL}/performance/report`),
          fetch(`${API_BASE_URL}/performance/history`),
        ]);

      if (!resourceResponse.ok || !reportResponse.ok || !historyResponse.ok) {
        throw new Error("Unable to retrieve performance information.");
      }

      const resourceData = await resourceResponse.json();
      const reportData = await reportResponse.json();
      const historyData = await historyResponse.json();

      setResources(resourceData.resources);
      setReport(reportData.report);
      setHistory(historyData.executions || []);
      setLastUpdated(new Date());
    } catch (err) {
      setError(err.message || "Backend connection failed.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadPerformanceData();
  }, [loadPerformanceData]);

  async function clearHistory() {
    const confirmed = window.confirm(
      "Are you sure you want to clear all recorded performance history?"
    );

    if (!confirmed) return;

    setClearing(true);
    setError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/performance/history`,
        { method: "DELETE" }
      );

      if (!response.ok) {
        throw new Error("Unable to clear performance history.");
      }

      await loadPerformanceData();
    } catch (err) {
      setError(err.message);
    } finally {
      setClearing(false);
    }
  }

  const summary = report?.performance_summary || {};
  const bottlenecks = report?.bottlenecks || [];
  const recommendations = report?.recommendations || [];

  const cpu = resources?.cpu_usage_percent ?? 0;
  const memory = resources?.memory_usage_percent ?? 0;

  return (
    <div className="optimization-page">
      <div className="optimization-topbar">
        <div>
          <div className="optimization-eyebrow">
            PHASE 2 · COMPONENT 08
          </div>

          <h1>AI Performance Optimization Engine</h1>

          <p>
            Monitor system resources, analyze execution performance,
            identify bottlenecks and generate optimization recommendations.
          </p>
        </div>

        <button
          className="optimization-refresh-button"
          onClick={loadPerformanceData}
          disabled={loading}
        >
          <RefreshCw size={16} className={loading ? "spin" : ""} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="optimization-error">
          <AlertTriangle size={18} />
          {error}
        </div>
      )}

      <div className="optimization-status-row">
        <div className="optimization-status">
          <span className="status-dot" />
          Performance monitoring
          <strong>Active</strong>
        </div>

        <span className="optimization-updated">
          Last updated: {lastUpdated ? lastUpdated.toLocaleTimeString() : "Not yet"}
        </span>
      </div>

      {/* RESOURCE MONITORING */}

      <section className="optimization-section">
        <SectionHeader
          icon={Server}
          title="System Resource Monitoring"
          description="Current system and backend process resource utilization."
        />

        <div className="optimization-grid optimization-grid-4">
          <MetricCard
            title="CPU Usage"
            value={`${Number(cpu).toFixed(1)}%`}
            subtitle="System processor utilization"
            icon={Cpu}
            color="purple"
          />

          <MetricCard
            title="Memory Usage"
            value={`${Number(memory).toFixed(1)}%`}
            subtitle="System memory utilization"
            icon={HardDrive}
            color="blue"
          />

          <MetricCard
            title="Process Memory"
            value={`${Number(resources?.process_memory_mb || 0).toFixed(1)} MB`}
            subtitle="Agentic AI OS process"
            icon={Activity}
            color="green"
          />

          <MetricCard
            title="Available Memory"
            value={`${Number(resources?.memory_available_mb || 0).toFixed(1)} MB`}
            subtitle="Currently available RAM"
            icon={Server}
            color="orange"
          />
        </div>

        <div className="optimization-card resource-panel">
          <h3>Resource Utilization</h3>

          <ResourceBar label="CPU Usage" value={cpu} icon={Cpu} />
          <ResourceBar label="Memory Usage" value={memory} icon={HardDrive} />

          <div className="resource-details">
            <span>
              Used RAM:{" "}
              <strong>
                {Number(resources?.memory_used_mb || 0).toFixed(1)} MB
              </strong>
            </span>

            <span>
              Total RAM:{" "}
              <strong>
                {Number(resources?.memory_total_mb || 0).toFixed(1)} MB
              </strong>
            </span>
          </div>
        </div>
      </section>

      {/* PERFORMANCE ANALYTICS */}

      <section className="optimization-section">
        <SectionHeader
          icon={TrendingUp}
          title="Execution Performance Analytics"
          description="Execution statistics collected by the performance monitoring system."
        />

        <div className="optimization-grid optimization-grid-4">
          <MetricCard
            title="Total Executions"
            value={summary.total_executions ?? 0}
            subtitle="Recorded operations"
            icon={Zap}
            color="purple"
          />

          <MetricCard
            title="Successful"
            value={summary.successful_executions ?? 0}
            subtitle="Successfully completed"
            icon={CheckCircle2}
            color="green"
          />

          <MetricCard
            title="Failed"
            value={summary.failed_executions ?? 0}
            subtitle="Failed operations"
            icon={XCircle}
            color="red"
          />

          <MetricCard
            title="Failure Rate"
            value={`${Number(summary.failure_rate_percent || 0).toFixed(2)}%`}
            subtitle="Execution failure percentage"
            icon={Activity}
            color="orange"
          />
        </div>

        <div className="optimization-grid optimization-grid-2">
          <MetricCard
            title="Average Latency"
            value={`${Number(summary.average_latency_ms || 0).toFixed(2)} ms`}
            subtitle="Average execution duration"
            icon={Clock}
            color="blue"
          />

          <MetricCard
            title="Maximum Latency"
            value={`${Number(summary.maximum_latency_ms || 0).toFixed(2)} ms`}
            subtitle="Longest recorded execution"
            icon={Gauge}
            color="orange"
          />
        </div>
      </section>

      {/* BOTTLENECK DETECTION */}

      <section className="optimization-section">
        <SectionHeader
          icon={AlertTriangle}
          title="Performance Bottleneck Detection"
          description="Potential performance issues identified by the analysis engine."
        />

        {bottlenecks.length === 0 ? (
          <div className="optimization-card optimization-empty">
            <CheckCircle2 size={25} />
            <h3>No bottlenecks detected</h3>
            <p>The current analysis has not identified any performance issues.</p>
          </div>
        ) : (
          <div className="optimization-list">
            {bottlenecks.map((item, index) => (
              <div className="optimization-card bottleneck-card" key={index}>
                <div className="bottleneck-heading">
                  <div>
                    <h3>{item.component}</h3>
                    <p>{item.description}</p>
                  </div>

                  <span
                    className={`severity-badge ${String(
                      item.severity || "medium"
                    ).toLowerCase()}`}
                  >
                    {item.severity}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* OPTIMIZATION RECOMMENDATIONS */}

      <section className="optimization-section">
        <SectionHeader
          icon={Lightbulb}
          title="Optimization Recommendations"
          description="Rule-based recommendations generated from the current performance analysis."
        />

        {recommendations.length === 0 ? (
          <div className="optimization-card optimization-empty">
            <Lightbulb size={25} />
            <h3>No recommendations available</h3>
            <p>Refresh the report to analyze current system performance.</p>
          </div>
        ) : (
          <div className="optimization-grid optimization-grid-2">
            {recommendations.map((item, index) => (
              <div className="optimization-card recommendation-card" key={index}>
                <div className="recommendation-heading">
                  <Lightbulb size={19} />
                  <span
                    className={`priority-badge ${String(
                      item.priority || "medium"
                    ).toLowerCase()}`}
                  >
                    {item.priority}
                  </span>
                </div>

                <h3>{item.title}</h3>
                <p>{item.description}</p>

                <div className="suggested-action">
                  <strong>Suggested Action</strong>
                  <p>{item.suggested_action}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* EXECUTION HISTORY */}

      <section className="optimization-section">
        <div className="optimization-history-heading">
          <SectionHeader
            icon={Activity}
            title="Execution History"
            description="Recent agent and workflow execution measurements."
          />

          <button
            className="optimization-clear-button"
            onClick={clearHistory}
            disabled={clearing || history.length === 0}
          >
            <Trash2 size={15} />
            {clearing ? "Clearing..." : "Clear History"}
          </button>
        </div>

        <div className="optimization-card history-card">
          {history.length === 0 ? (
            <div className="optimization-empty">
              <Activity size={25} />
              <h3>No execution history</h3>
              <p>Execute an agent or workflow to start collecting metrics.</p>
            </div>
          ) : (
            <div className="optimization-table-wrapper">
              <table className="optimization-table">
                <thead>
                  <tr>
                    <th>Operation</th>
                    <th>Duration</th>
                    <th>Status</th>
                    <th>Timestamp</th>
                  </tr>
                </thead>

                <tbody>
                  {history.map((item, index) => (
                    <tr key={`${item.operation}-${index}`}>
                      <td>{item.operation}</td>
                      <td>{formatDuration(item.duration_seconds)}</td>
                      <td>
                        <span
                          className={`execution-status ${String(
                            item.status
                          ).toLowerCase()}`}
                        >
                          {item.status}
                        </span>
                      </td>
                      <td>{formatTime(item.timestamp)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>

      <div className="optimization-footer">
        <span>
          <Activity size={15} />
          AI Performance Optimization Engine
        </span>
        <span>Component 08 · Phase 2</span>
      </div>
    </div>
  );
}
