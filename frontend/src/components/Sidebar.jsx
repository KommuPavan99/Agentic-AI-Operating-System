
import {
  LayoutDashboard,
  Bot,
  Workflow,
  Brain,
  ShieldCheck,
  Plug,
  BrainCircuit,
  BookOpen,
  Gauge,
  Activity,
  Settings,
  Cpu
} from "lucide-react";

import { NavLink } from "react-router-dom";

// =====================================================
// SIDEBAR NAVIGATION CONFIGURATION
// =====================================================

const navigation = [
  // -------------------------------------------------
  // OVERVIEW
  // -------------------------------------------------

  {
    name: "Overview",
    path: "/",
    icon: LayoutDashboard,
    section: "PLATFORM"
  },

  // -------------------------------------------------
  // PHASE 1 - CORE AGENTIC COMPONENTS
  // -------------------------------------------------

  {
    name: "Agent Orchestration",
    path: "/agent-orchestration",
    icon: Bot,
    phase: "P1"
  },
  {
    name: "Workflow Engine",
    path: "/workflow-engine",
    icon: Workflow,
    phase: "P1"
  },
  {
    name: "Memory & Context",
    path: "/memory-context",
    icon: Brain,
    phase: "P1"
  },
  {
    name: "Compliance & Audit",
    path: "/compliance-audit",
    icon: ShieldCheck,
    phase: "P1"
  },
  {
    name: "Integration Layer",
    path: "/integration-layer",
    icon: Plug,
    phase: "P1"
  },

  // -------------------------------------------------
  // PHASE 2 - ADVANCED INTELLIGENCE COMPONENTS
  // -------------------------------------------------

  {
    name: "Autonomous Planning",
    path: "/autonomous-planning",
    icon: BrainCircuit,
    phase: "P2"
  },
  {
    name: "Knowledge Intelligence",
    path: "/knowledge-intelligence",
    icon: BookOpen,
    phase: "P2"
  },
  {
    name: "AI Performance Optimization",
    path: "/performance-optimization",
    icon: Gauge,
    phase: "P2"
  },
  {
    name: "AI Observability",
    path: "/ai-observability",
    icon: Activity,
    phase: "P2"
  }
];

// =====================================================
// SIDEBAR COMPONENT
// =====================================================

export default function Sidebar() {
  return (
    <aside className="sidebar" aria-label="Main sidebar">

      {/* =================================================
          BRAND SECTION
      ================================================= */}

      <div className="brand">

        <div className="brand-icon">
          <Cpu size={25} strokeWidth={2} />
        </div>

        <div className="brand-text">
          <h2>
            Agentic<span>OS</span>
          </h2>

          <p>INTELLIGENT PLATFORM</p>
        </div>

      </div>

      {/* =================================================
          PLATFORM NAVIGATION
      ================================================= */}

      <div className="nav-section-label">
        PLATFORM
      </div>

      <nav className="sidebar-nav" aria-label="Platform navigation">

        {navigation.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              title={item.name}
              className={({ isActive }) =>
                [
                  "nav-item",
                  isActive ? "active" : "",
                  item.phase === "P2" ? "phase-two-nav" : ""
                ]
                  .filter(Boolean)
                  .join(" ")
              }
            >

              {/* NAVIGATION ICON */}

              <Icon
                size={19}
                strokeWidth={1.9}
                className="nav-icon"
              />

              {/* NAVIGATION LABEL */}

              <span className="nav-item-label">
                {item.name}
              </span>

              {/* PHASE INDICATOR */}

              {item.phase && (
                <small
                  className="nav-phase-label"
                  aria-label={
                    item.phase === "P1"
                      ? "Phase 1"
                      : "Phase 2"
                  }
                >
                  {item.phase}
                </small>
              )}

            </NavLink>
          );
        })}

      </nav>

      {/* =================================================
          BOTTOM SYSTEM SECTION
      ================================================= */}

      <div className="sidebar-bottom">

        <div className="nav-section-label">
          SYSTEM
        </div>

        {/* SETTINGS */}

        <div
          className="nav-item settings-button"
          title="Settings - Not yet available"
          aria-disabled="true"
        >

          <Settings
            size={19}
            strokeWidth={1.9}
          />

          <span className="nav-item-label">
            Settings
          </span>

        </div>

        {/* =================================================
            SYSTEM ENVIRONMENT STATUS
        ================================================= */}

        <div className="sidebar-version">

          <span
            className="status-dot"
            aria-label="System environment indicator"
          />

          <span>
            System Environment
          </span>

          <small>
            v0.1.0
          </small>

        </div>

      </div>

    </aside>
  );
}
