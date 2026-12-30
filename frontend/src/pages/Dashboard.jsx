
import {
  Bot,
  Workflow,
  Brain,
  ShieldCheck,
  Plug,
  BrainCircuit,
  BookOpen,
  ArrowUpRight,
  Activity,
  RefreshCw,
  Server,
  Clock3,
  Gauge,
  Eye
} from "lucide-react";

import { Link } from "react-router-dom";
import { useCallback, useEffect, useState } from "react";

import { checkBackendHealth } from "../services/api";

// Nine core components: Phase 1 + Phase 2
const components = [
  {
    name: "Agent Orchestration",
    description: "Coordinate, select and execute intelligent agents.",
    icon: Bot,
    path: "/agents",
    color: "purple",
    status: "API Endpoint Registered",
    number: "01"
  },
  {
    name: "Workflow Engine",
    description: "Create, execute and manage multi-step workflows.",
    icon: Workflow,
    path: "/workflows",
    color: "blue",
    status: "API Endpoint Registered",
    number: "02"
  },
  {
    name: "Memory & Context Layer",
    description: "Store conversations, maintain session context and retrieve relevant interaction history.",
    icon: Brain,
    path: "/memory",
    color: "cyan",
    status: "API Endpoint Registered",
    number: "03"
  },
  {
    name: "Compliance & Audit Engine",
    description: "Manage permissions, policy enforcement, approvals, risk evaluation and audit activities.",
    icon: ShieldCheck,
    path: "/compliance",
    color: "green",
    status: "API Endpoint Registered",
    number: "04"
  },
  {
    name: "Integration Layer",
    description: "Register, discover and execute external integration tools.",
    icon: Plug,
    path: "/integrations",
    color: "orange",
    status: "API Endpoint Registered",
    number: "05"
  },
  {
    name: "Autonomous Planning System",
    description: "Analyze objectives, decompose tasks, identify dependencies and generate validated execution plans.",
    icon: BrainCircuit,
    path: "/planning",
    color: "indigo",
    status: "API Endpoint Registered",
    phase: "PHASE 2",
    number: "06"
  },
  {
    name: "Knowledge Intelligence Engine",
    description: "Ingest documents, generate embeddings, store knowledge and retrieve relevant information through semantic search and RAG.",
    icon: BookOpen,
    path: "/knowledge",
    color: "purple",
    status: "API Endpoint Registered",
    phase: "PHASE 2",
    number: "07"
  },
  {
    name: "AI Performance Optimization Engine",
    description: "Monitor CPU, memory, execution latency and failures. Identify performance bottlenecks and generate optimization recommendations.",
    icon: Gauge,
    path: "/optimization",
    color: "orange",
    status: "API Endpoint Registered",
    phase: "PHASE 2",
    number: "08"
  },
  {
    name: "AI Observability Framework",
    description: "Monitor system events, execution traces, application errors, backend health and AI response quality.",
    icon: Eye,
    path: "/observability",
    color: "cyan",
    status: "API Endpoint Registered",
    phase: "PHASE 2",
    number: "09"
  }
];

export default function Dashboard() {

  const [backendStatus, setBackendStatus] = useState("checking");
  const [lastChecked, setLastChecked] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  // Backend health check
  const fetchBackendHealth = useCallback(async () => {

    setRefreshing(true);

    try {

      const result = await checkBackendHealth();

      setBackendStatus(
        result.status === "healthy" ? "healthy" : "offline"
      );

    } catch (error) {

      console.error("Backend health check failed:", error);
      setBackendStatus("offline");

    } finally {

      setLastChecked(new Date());
      setRefreshing(false);

    }

  }, []);

  // Automatic backend health monitoring
  useEffect(() => {

    fetchBackendHealth();

    const interval = setInterval(() => {
      fetchBackendHealth();
    }, 10000);

    return () => clearInterval(interval);

  }, [fetchBackendHealth]);

  const statusColors = {
    healthy: "#32d69b",
    offline: "#ef4444",
    checking: "#eab308"
  };

  const statusLabels = {
    healthy: "Backend Online",
    offline: "Backend Offline",
    checking: "Checking Backend..."
  };

  return (

    <div className="dashboard">

      {/* Page Heading */}
      <div className="page-heading">

        <div>

          <div className="eyebrow">
            CONTROL CENTER
          </div>

          <h1>
            System Overview
          </h1>

          <p>
            Monitor and manage your Agentic AI infrastructure.
          </p>

        </div>

        <div className="live-indicator">

          <span
            className="status-dot"
            style={{
              background: statusColors[backendStatus],
              boxShadow: `0 0 9px ${statusColors[backendStatus]}66`
            }}
          />

          {statusLabels[backendStatus]}

        </div>

      </div>

      {/* Welcome Banner */}
      <section className="welcome-banner">

        <div>

          <div className="banner-label">
            AGENTIC AI OPERATING SYSTEM
          </div>

          <h2>
            Intelligence. Orchestration. Autonomy.
          </h2>

          <p>
            Your centralized workspace for managing intelligent agents,
            workflows, memory, compliance, integrations, autonomous planning,
            knowledge intelligence, performance optimization and AI observability.
          </p>

        </div>

        <div className="banner-icon">
          <Activity size={76} strokeWidth={1.2} />
        </div>

      </section>

      {/* Backend Health Monitoring */}
      <section className="backend-monitor">

        <div className="monitor-left">

          <div className="monitor-icon">
            <Server size={23} />
          </div>

          <div>

            <h3>
              Backend Infrastructure
            </h3>

            <p>
              FastAPI service · 127.0.0.1:8000
            </p>

            <div className="backend-status-text">

              <span
                className="status-dot"
                style={{
                  background: statusColors[backendStatus],
                  boxShadow: `0 0 8px ${statusColors[backendStatus]}66`
                }}
              />

              {statusLabels[backendStatus]}

            </div>

          </div>

        </div>

        <div className="monitor-right">

          <div className="last-checked">

            <Clock3 size={14} />

            <span>
              {lastChecked
                ? `Last checked: ${lastChecked.toLocaleTimeString()}`
                : "Waiting for health check"}
            </span>

          </div>

          <button
            className="refresh-button"
            onClick={fetchBackendHealth}
            disabled={refreshing}
          >

            <RefreshCw
              size={15}
              className={refreshing ? "spin" : ""}
            />

            Refresh

          </button>

        </div>

      </section>

      {/* Core Components Heading */}
      <div className="section-heading">

        <div>

          <h2>
            Core Components
          </h2>

          <p>
            Five foundational modules and four Phase 2 components.
          </p>

        </div>

        <span className="component-count">
          09 MODULES
        </span>

      </div>

      {/* Component Cards */}
      <section className="component-grid">

        {components.map((component) => {

          const Icon = component.icon;

          return (

            <Link
              to={component.path}
              className={`component-card ${
                component.phase ? "phase-two-card" : ""
              }`}
              key={component.name}
            >

              <div className={`component-icon ${component.color}`}>
                <Icon size={23} />
              </div>

              <div className="card-arrow">
                <ArrowUpRight size={18} />
              </div>

              {component.phase && (

                <span className="component-phase">
                  {component.phase}
                </span>

              )}

              <div className="component-number">
                COMPONENT {component.number}
              </div>

              <h3>
                {component.name}
              </h3>

              <p>
                {component.description}
              </p>

              <div className="component-card-footer">

                <span className="status-dot" />

                {component.status}

              </div>

            </Link>

          );

        })}

      </section>

    </div>

  );

}
