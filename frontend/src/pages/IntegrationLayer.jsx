
import { useEffect, useState } from "react";
import {
  getAvailableTools,
  executeTool,
} from "../services/api";
import "./IntegrationLayer.css";

export default function IntegrationLayer() {
  const [tools, setTools] = useState([]);
  const [selectedTool, setSelectedTool] = useState("web_search");

  const [searchQuery, setSearchQuery] = useState(
    "Latest developments in Agentic AI in 2026"
  );
  const [maxResults, setMaxResults] = useState(5);

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingTools, setLoadingTools] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadTools();
  }, []);

  async function loadTools() {
    try {
      setLoadingTools(true);
      setError("");

      const response = await getAvailableTools();
      const availableTools = response.tools || [];

      setTools(availableTools);

      if (availableTools.length > 0) {
        setSelectedTool((current) =>
          availableTools.some((tool) => tool.name === current)
            ? current
            : availableTools.some((tool) => tool.name === "web_search")
              ? "web_search"
              : availableTools[0].name
        );
      }
    } catch (err) {
      setError(err.message || "Unable to load registered tools.");
    } finally {
      setLoadingTools(false);
    }
  }

  async function handleExecute() {
    try {
      setLoading(true);
      setError("");
      setResult(null);

      let argumentsData = {};

      if (selectedTool === "web_search") {
        if (!searchQuery.trim()) {
          setError("Please enter a search query.");
          return;
        }

        const parsedMaxResults = Number(maxResults);

        if (
          !Number.isInteger(parsedMaxResults) ||
          parsedMaxResults < 1 ||
          parsedMaxResults > 10
        ) {
          setError("Maximum results must be between 1 and 10.");
          return;
        }

        argumentsData = {
          query: searchQuery.trim(),
          max_results: parsedMaxResults,
        };
      }

      const response = await executeTool(
        selectedTool,
        argumentsData
      );

      setResult(response);
    } catch (err) {
      setError(err.message || "Tool execution failed.");
    } finally {
      setLoading(false);
    }
  }

  const selectedToolInfo = tools.find(
    (tool) => tool.name === selectedTool
  );

  return (
    <div className="integration-page">
      <div className="page-heading">
        <div>
          <div className="eyebrow">CORE COMPONENT / COMPONENT 05</div>
          <h1>Integration Layer</h1>
          <p>
            Connect, discover and execute tools through a centralized
            integration system.
          </p>
        </div>

        <div className="integration-status">
          <span className="status-dot"></span>
          Integration Engine
          <strong>Active</strong>
        </div>
      </div>

      <div className="integration-stats">
        <div className="integration-stat-card">
          <span>Registered Tools</span>
          <h2>{tools.length}</h2>
          <small>Available in the registry</small>
        </div>

        <div className="integration-stat-card">
          <span>Execution Status</span>
          <h2>
            {result?.status === "success"
              ? "Success"
              : error
                ? "Failed"
                : loading
                  ? "Running"
                  : "Ready"}
          </h2>
          <small>Latest execution state</small>
        </div>

        <div className="integration-stat-card">
          <span>Selected Tool</span>
          <h2>{selectedTool || "None"}</h2>
          <small>Current tool selection</small>
        </div>
      </div>

      <section className="integration-panel">
        <div className="integration-panel-heading">
          <div>
            <div className="eyebrow">TOOL REGISTRY</div>
            <h2>Available Tools</h2>
            <p>Tools registered with the Integration Layer.</p>
          </div>

          <button
            className="integration-secondary-button"
            onClick={loadTools}
            disabled={loadingTools}
          >
            {loadingTools ? "Loading..." : "Refresh Tools"}
          </button>
        </div>

        {loadingTools ? (
          <p className="integration-muted">
            Loading registered tools...
          </p>
        ) : tools.length === 0 ? (
          <p className="integration-muted">
            No tools are currently registered.
          </p>
        ) : (
          <div className="integration-tool-grid">
            {tools.map((tool) => (
              <button
                type="button"
                key={tool.name}
                className={`integration-tool-card ${
                  selectedTool === tool.name ? "selected" : ""
                }`}
                onClick={() => {
                  setSelectedTool(tool.name);
                  setResult(null);
                  setError("");
                }}
              >
                <div className="integration-tool-icon">
                  {tool.name === "web_search"
                    ? "🌐"
                    : tool.name === "datetime"
                      ? "◷"
                      : "⚙"}
                </div>

                <div>
                  <h3>{tool.name}</h3>
                  <p>{tool.description}</p>
                  <span className="integration-tool-available">
                    Available
                  </span>
                </div>
              </button>
            ))}
          </div>
        )}
      </section>

      <section className="integration-panel">
        <div className="eyebrow">TOOL EXECUTION</div>
        <h2>Execute an Integration Tool</h2>
        <p className="integration-description">
          Select a registered tool, provide its required input and execute it.
        </p>

        <label className="integration-label" htmlFor="tool-select">
          Select Tool
        </label>

        <select
          id="tool-select"
          className="integration-input"
          value={selectedTool}
          onChange={(event) => {
            setSelectedTool(event.target.value);
            setResult(null);
            setError("");
          }}
          disabled={tools.length === 0}
        >
          {tools.map((tool) => (
            <option key={tool.name} value={tool.name}>
              {tool.name}
            </option>
          ))}
        </select>

        {selectedTool === "web_search" && (
          <>
            <label
              className="integration-label"
              htmlFor="search-query"
            >
              Search Query
            </label>

            <input
              id="search-query"
              type="text"
              className="integration-input"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              placeholder="Example: Latest developments in Agentic AI"
            />

            <label
              className="integration-label"
              htmlFor="max-results"
            >
              Maximum Results (1–10)
            </label>

            <input
              id="max-results"
              type="number"
              className="integration-input"
              min="1"
              max="10"
              step="1"
              value={maxResults}
              onChange={(event) => setMaxResults(event.target.value)}
            />
          </>
        )}

        {selectedToolInfo && (
          <div className="integration-selected-info">
            <strong>{selectedToolInfo.name}</strong>
            <p>{selectedToolInfo.description}</p>
          </div>
        )}

        <button
          className="integration-primary-button"
          onClick={handleExecute}
          disabled={loading || loadingTools || !selectedTool}
        >
          {loading ? "Executing..." : "Execute Tool"}
        </button>

        {error && (
          <div className="integration-error">
            <strong>Execution Error</strong>
            <p>{error}</p>
          </div>
        )}

        {result && (
          <div className="integration-result">
            <div className="integration-result-heading">
              <div>
                <div className="eyebrow">EXECUTION OUTPUT</div>
                <h3>Tool Result</h3>
              </div>

              <span className="integration-success-badge">
                {result.status || "Completed"}
              </span>
            </div>

            <p>
              <strong>Tool:</strong>{" "}
              {result.tool || selectedTool}
            </p>

            {selectedTool === "web_search" &&
            Array.isArray(result.result?.results) ? (
              <div className="integration-search-results">
                <p>
                  <strong>Query:</strong>{" "}
                  {result.result.query}
                </p>

                <p>
                  <strong>Total Results:</strong>{" "}
                  {result.result.total_results}
                </p>

                {result.result.results.map((item, index) => {
                  let safeUrl = null;

                  try {
                    const parsedUrl = new URL(item.url);

                    if (
                      ["http:", "https:"].includes(parsedUrl.protocol) &&
                      !parsedUrl.username &&
                      !parsedUrl.password
                    ) {
                      safeUrl = parsedUrl.href;
                    }
                  } catch {
                    safeUrl = null;
                  }

                  return (
                    <article
                      className="integration-search-result"
                      key={`${item.url}-${index}`}
                    >
                      <h4>{item.title || "Untitled result"}</h4>

                      {safeUrl ? (
                        <a
                          href={safeUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          {safeUrl}
                        </a>
                      ) : (
                        <p>URL hidden because it is invalid or contains credentials.</p>
                      )}

                      <p>{item.content}</p>

                      <small>
                        Relevance Score:{" "}
                        {typeof item.score === "number"
                          ? item.score.toFixed(3)
                          : "N/A"}
                      </small>
                    </article>
                  );
                })}
              </div>
            ) : (
              <pre>
                {JSON.stringify(result.result ?? result, null, 2)}
              </pre>
            )}
          </div>
        )}
      </section>
    </div>
  );
}
