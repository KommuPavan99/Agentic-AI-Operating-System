
import { useState } from "react";
import {
  Bot,
  Brain,
  MessageCircle,
  Send,
  Activity,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
  Terminal,
  RotateCcw,
} from "lucide-react";

import { executeAgent } from "../services/api";

const registeredAgents = [
  {
    name: "Greeting Agent",
    description: "Handles greetings and introductory interactions.",
    icon: MessageCircle,
  },
  {
    name: "General Agent",
    description: "Handles general messages and user requests.",
    icon: Brain,
  },
];

export default function AgentOrchestration() {
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [execution, setExecution] = useState(null);
  const [history, setHistory] = useState([]);

  async function handleExecute(event) {
    event.preventDefault();

    const trimmedMessage = message.trim();

    if (!trimmedMessage || loading) {
      return;
    }

    setLoading(true);
    setError("");
    setExecution(null);

    try {
      const response = await executeAgent(trimmedMessage);

      setExecution(response);

      setHistory((previous) => [
        {
          id: Date.now(),
          message: trimmedMessage,
          agent: response.selected_agent,
          result: response.result,
          status: response.status,
          time: new Date().toLocaleTimeString(),
        },
        ...previous,
      ]);
    } catch (err) {
      setError(err.message || "Agent execution failed.");
    } finally {
      setLoading(false);
    }
  }

  function clearConsole() {
    setMessage("");
    setExecution(null);
    setError("");
  }

  function getAgentIcon(agentName) {
    if (agentName?.toLowerCase().includes("greeting")) {
      return MessageCircle;
    }

    return Brain;
  }

  const SelectedAgentIcon = getAgentIcon(execution?.selected_agent);

  return (
    <div className="dashboard agent-page">
      <div className="page-heading">
        <div>
          <div className="eyebrow">CORE COMPONENT / COMPONENT 01</div>
          <h1>Agent Orchestration</h1>
          <p>
            Coordinate, select and execute intelligent agents through a
            centralized orchestration system.
          </p>
        </div>

        <div className="agent-system-status">
          <span className="status-dot online"></span>
          Orchestrator API
        </div>
      </div>

      {/* Agent overview */}
      <div className="agent-stats-grid">
        <div className="agent-stat-card">
          <div className="agent-stat-icon">
            <Bot size={21} />
          </div>
          <div>
            <span>Registered Agents</span>
            <h2>{registeredAgents.length}</h2>
          </div>
        </div>

        <div className="agent-stat-card">
          <div className="agent-stat-icon">
            <Activity size={21} />
          </div>
          <div>
            <span>Executions This Session</span>
            <h2>{history.length}</h2>
          </div>
        </div>

        <div className="agent-stat-card">
          <div className="agent-stat-icon">
            <CheckCircle2 size={21} />
          </div>
          <div>
            <span>Successful Executions</span>
            <h2>
              {history.filter(
                (item) => item.status?.toLowerCase() === "success"
              ).length}
            </h2>
          </div>
        </div>
      </div>

      {/* Agent registry */}
      <section className="agent-section">
        <div className="section-heading">
          <div>
            <h2>Agent Registry</h2>
            <p>Agents currently registered with the backend orchestrator.</p>
          </div>
          <span className="section-count">
            {registeredAgents.length} AGENTS
          </span>
        </div>

        <div className="agent-registry-grid">
          {registeredAgents.map((agent) => {
            const AgentIcon = agent.icon;

            return (
              <div className="agent-card" key={agent.name}>
                <div className="agent-card-top">
                  <div className="agent-icon">
                    <AgentIcon size={23} />
                  </div>
                  <span className="agent-registered">
                    <span className="status-dot online"></span>
                    Registered
                  </span>
                </div>

                <h3>{agent.name}</h3>
                <p>{agent.description}</p>
                <div className="agent-card-footer">
                  <span>Backend agent</span>
                  <span>Available</span>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Execution console */}
      <section className="agent-section">
        <div className="section-heading">
          <div>
            <h2>Agent Execution Console</h2>
            <p>
              Submit a message. The orchestrator will classify the intent
              and select an agent.
            </p>
          </div>
          <Terminal size={21} />
        </div>

        <form className="agent-console" onSubmit={handleExecute}>
          <label htmlFor="agent-message">
            ENTER YOUR MESSAGE OR TASK
          </label>

          <textarea
            id="agent-message"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Example: Hello, how can you help me?"
            rows={5}
            disabled={loading}
          />

          <div className="console-footer">
            <span className="console-hint">
              Agent selection: Automatic
            </span>

            <div className="console-actions">
              <button
                type="button"
                className="secondary-button"
                onClick={clearConsole}
                disabled={loading}
              >
                <RotateCcw size={16} />
                Clear
              </button>

              <button
                type="submit"
                className="primary-button"
                disabled={loading || !message.trim()}
              >
                {loading ? (
                  <>
                    <LoaderCircle size={17} className="spin" />
                    Executing...
                  </>
                ) : (
                  <>
                    <Send size={17} />
                    Execute Agent
                  </>
                )}
              </button>
            </div>
          </div>
        </form>
      </section>

      {/* Error display */}
      {error && (
        <div className="agent-error">
          <AlertCircle size={20} />
          <div>
            <strong>Execution Failed</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {/* Actual execution response */}
      {execution && (
        <section className="agent-section execution-result">
          <div className="section-heading">
            <div>
              <h2>Execution Result</h2>
              <p>Response returned by the backend orchestrator.</p>
            </div>

            <span
              className={
                execution.status?.toLowerCase() === "success"
                  ? "result-status success"
                  : "result-status failed"
              }
            >
              {execution.status || "Unknown"}
            </span>
          </div>

          <div className="execution-details-grid">
            <div className="execution-detail">
              <span>SELECTED AGENT</span>
              <div>
                <SelectedAgentIcon size={19} />
                <strong>{execution.selected_agent || "Not specified"}</strong>
              </div>
            </div>

            <div className="execution-detail">
              <span>DETECTED INTENT</span>
              <strong>{execution.intent || "Not specified"}</strong>
            </div>
          </div>

          <div className="execution-message">
            <span>YOUR MESSAGE</span>
            <p>{execution.message}</p>
          </div>

          <div className="execution-response">
            <span>AGENT RESPONSE</span>
            <p>{execution.result}</p>
          </div>
        </section>
      )}

      {/* Session execution history */}
      <section className="agent-section">
        <div className="section-heading">
          <div>
            <h2>Recent Executions</h2>
            <p>Execution history from this page session.</p>
          </div>
          <span className="section-count">{history.length} RECORDS</span>
        </div>

        {history.length === 0 ? (
          <div className="empty-history">
            <Activity size={25} />
            <h3>No executions yet</h3>
            <p>Submit a message above to see your execution history.</p>
          </div>
        ) : (
          <div className="execution-history">
            {history.map((item) => (
              <div className="history-item" key={item.id}>
                <div className="history-icon">
                  <Bot size={19} />
                </div>

                <div className="history-content">
                  <strong>{item.agent || "Unknown Agent"}</strong>
                  <p>{item.message}</p>
                  <span>{item.time}</span>
                </div>

                <span
                  className={
                    item.status?.toLowerCase() === "success"
                      ? "result-status success"
                      : "result-status failed"
                  }
                >
                  {item.status || "Unknown"}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
