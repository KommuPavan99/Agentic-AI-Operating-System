
import { useEffect, useMemo, useState } from "react";
import {
  sendMemoryMessage,
  getMemoryHistory,
} from "../services/api";
import "./MemoryContext.css";

function normalizeMessages(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.messages)) return data.messages;
  if (Array.isArray(data?.history)) return data.history;
  if (Array.isArray(data?.conversation)) return data.conversation;
  return [];
}

export default function MemoryContext() {
  const [sessionId, setSessionId] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");

  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [error, setError] = useState("");

  const messageCount = messages.length;

  const activeSession = useMemo(
    () => sessions.find((session) => session.id === sessionId),
    [sessions, sessionId]
  );

  useEffect(() => {
    if (!sessionId) return;

    async function loadHistory() {
      setHistoryLoading(true);
      setError("");

      try {
        const data = await getMemoryHistory(sessionId);
        setMessages(normalizeMessages(data));
      } catch (err) {
        setError(`Unable to retrieve conversation history: ${err.message}`);
      } finally {
        setHistoryLoading(false);
      }
    }

    loadHistory();
  }, [sessionId]);

  async function handleSend(event) {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading) return;

    setError("");
    setLoading(true);

    setMessages((current) => [
      ...current,
      {
        role: "user",
        content: message,
        temporary: true,
      },
    ]);

    setInput("");

    try {
      const response = await sendMemoryMessage(message, sessionId);

      const returnedSessionId = response?.session_id || sessionId;

      if (returnedSessionId) {
        setSessionId(returnedSessionId);

        setSessions((current) => {
          const exists = current.some(
            (session) => session.id === returnedSessionId
          );

          if (exists) return current;

          return [
            {
              id: returnedSessionId,
              title: message.slice(0, 45),
            },
            ...current,
          ];
        });
      }

      const assistantMessage =
        response?.response ||
        response?.message ||
        response?.result ||
        "The assistant returned no response.";

      setMessages((current) => [
        ...current.filter((item) => !item.temporary),
        {
          role: "user",
          content: message,
        },
        {
          role: "assistant",
          content: assistantMessage,
        },
      ]);
    } catch (err) {
      setMessages((current) =>
        current.filter((item) => !item.temporary)
      );

      setInput(message);
      setError(`Message could not be sent: ${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  function startNewSession() {
    setSessionId(null);
    setMessages([]);
    setInput("");
    setError("");
  }

  function selectSession(id) {
    setSessionId(id);
    setMessages([]);
    setError("");
  }

  function formatRole(role) {
    const value = String(role || "").toLowerCase();

    if (["assistant", "ai", "bot", "agent"].includes(value)) {
      return "assistant";
    }

    return "user";
  }

  function getMessageContent(message) {
    return (
      message.content ||
      message.message ||
      message.response ||
      ""
    );
  }

  return (
    <div className="dashboard memory-page">

      {/* HEADER */}
      <div className="page-heading memory-heading">
        <div>
          <div className="eyebrow">CORE COMPONENT / COMPONENT 03</div>
          <h1>Memory & Context Layer</h1>
          <p>
            Manage conversational memory, session context and
            context-aware AI interactions.
          </p>
        </div>

        <div className="memory-status">
          <span className="memory-online-dot"></span>
          Memory Workspace
        </div>
      </div>

      {/* STATISTICS */}
      <section className="memory-stats">

        <div className="memory-stat-card">
          <div className="memory-stat-icon purple">▤</div>
          <div>
            <span>Messages in Current Session</span>
            <h2>{messageCount}</h2>
          </div>
        </div>

        <div className="memory-stat-card">
          <div className="memory-stat-icon blue">◉</div>
          <div>
            <span>Current Session</span>
            <h2>{sessionId ? "Active" : "New"}</h2>
          </div>
        </div>

        <div className="memory-stat-card">
          <div className="memory-stat-icon green">✓</div>
          <div>
            <span>Context Management</span>
            <h2>Enabled</h2>
          </div>
        </div>
      </section>

      {/* ERROR */}
      {error && (
        <div className="memory-alert">
          {error}
          <button onClick={() => setError("")}>×</button>
        </div>
      )}

      {/* WORKSPACE */}
      <section className="memory-workspace">

        {/* SESSION SIDEBAR */}
        <aside className="memory-sessions-panel">

          <div className="memory-section-heading">
            <div>
              <div className="eyebrow">CONVERSATIONS</div>
              <h2>Sessions</h2>
            </div>

            <button
              className="new-session-button"
              onClick={startNewSession}
              title="Start a new session"
            >
              +
            </button>
          </div>

          <button
            className={`memory-session-item ${
              !sessionId ? "active" : ""
            }`}
            onClick={startNewSession}
          >
            <span className="session-icon">✦</span>
            <span>
              <strong>New Conversation</strong>
              <small>Start a fresh session</small>
            </span>
          </button>

          {sessions.length > 0 && (
            <>
              <div className="memory-history-label">
                CURRENTLY KNOWN SESSIONS
              </div>

              {sessions.map((session) => (
                <button
                  key={session.id}
                  className={`memory-session-item ${
                    sessionId === session.id ? "active" : ""
                  }`}
                  onClick={() => selectSession(session.id)}
                >
                  <span className="session-icon">◷</span>
                  <span>
                    <strong>{session.title}</strong>
                    <small>
                      {session.id.slice(0, 8)}...
                    </small>
                  </span>
                </button>
              ))}
            </>
          )}

          <div className="memory-session-note">
            <span>ⓘ</span>
            Sessions created during this browser visit are listed here.
          </div>

        </aside>

        {/* CHAT AREA */}
        <div className="memory-chat-panel">

          <div className="memory-chat-header">
            <div className="memory-assistant-avatar">AI</div>

            <div>
              <h2>General Assistant</h2>
              <p>
                <span className="memory-online-dot"></span>
                Connected to Memory & Context Layer
              </p>
            </div>

            <div className="memory-chat-session-id">
              {sessionId
                ? `Session: ${sessionId.slice(0, 8)}...`
                : "New Session"}
            </div>
          </div>

          <div className="memory-chat-messages">

            {messages.length === 0 && !historyLoading ? (
              <div className="memory-welcome">
                <div className="memory-welcome-icon">✧</div>
                <h2>Context-aware conversations</h2>
                <p>
                  Start a conversation. Your messages will be
                  associated with a session so the assistant can
                  use previous conversation context.
                </p>

                <div className="memory-suggestions">
                  <button
                    onClick={() =>
                      setInput("Explain how memory works in an Agentic AI OS.")
                    }
                  >
                    Explain AI memory
                  </button>

                  <button
                    onClick={() =>
                      setInput("What is the role of context in an AI agent?")
                    }
                  >
                    Explain context management
                  </button>
                </div>
              </div>
            ) : (
              <>
                {historyLoading && (
                  <div className="memory-loading">
                    Retrieving conversation history...
                  </div>
                )}

                {messages.map((message, index) => {
                  const role = formatRole(message.role);

                  return (
                    <div
                      key={message.id || index}
                      className={`memory-message ${role}`}
                    >
                      <div className="memory-message-avatar">
                        {role === "assistant" ? "AI" : "U"}
                      </div>

                      <div className="memory-message-body">
                        <span className="memory-message-role">
                          {role === "assistant"
                            ? "AI ASSISTANT"
                            : "YOU"}
                        </span>

                        <div className="memory-message-content">
                          {getMessageContent(message)}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </>
            )}

            {loading && (
              <div className="memory-typing">
                <span></span>
                <span></span>
                <span></span>
                AI Assistant is processing your message...
              </div>
            )}
          </div>

          <form
            className="memory-message-form"
            onSubmit={handleSend}
          >
            <input
              type="text"
              placeholder="Ask something or continue your conversation..."
              value={input}
              onChange={(event) => setInput(event.target.value)}
              disabled={loading}
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
            >
              {loading ? "..." : "Send ➤"}
            </button>
          </form>

          <div className="memory-chat-footer">
            <span>Powered by Agentic AI OS</span>
            <span>Conversation context enabled</span>
          </div>

        </div>
      </section>

      {/* MEMORY INFORMATION */}
      <section className="memory-information-grid">

        <div className="memory-info-card">
          <div className="memory-info-icon">▤</div>
          <h3>Conversation Storage</h3>
          <p>
            Conversations are associated with session identifiers
            and stored by the backend.
          </p>
        </div>

        <div className="memory-info-card">
          <div className="memory-info-icon">◉</div>
          <h3>Context Retrieval</h3>
          <p>
            Previous messages can be retrieved using the active
            conversation session.
          </p>
        </div>

        <div className="memory-info-card">
          <div className="memory-info-icon">✧</div>
          <h3>Agent Integration</h3>
          <p>
            Retrieved conversation context is supplied to the
            General Assistant Agent.
          </p>
        </div>

      </section>

    </div>
  );
}
