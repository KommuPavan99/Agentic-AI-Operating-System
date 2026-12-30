
import { Search, Bell } from "lucide-react";
import { useLocation } from "react-router-dom";

const pageTitles = {
  "/": "Overview",
  "/agent-orchestration": "Agent Orchestration",
  "/workflow-engine": "Workflow Engine",
  "/memory-context": "Memory & Context",
  "/compliance-audit": "Compliance & Audit",
  "/integration-layer": "Integration Layer",
  "/autonomous-planning": "Autonomous Planning",
  "/knowledge-intelligence": "Knowledge Intelligence",
  "/performance-optimization": "AI Performance Optimization",
  "/ai-observability": "AI Observability"
};

export default function Header() {
  const location = useLocation();

  const currentPage =
    pageTitles[location.pathname] || "Overview";

  return (
    <header className="topbar">

      {/* PAGE BREADCRUMB */}
      <div className="breadcrumb">
        <span>Platform</span>
        <span className="breadcrumb-divider">/</span>
        <strong>{currentPage}</strong>
      </div>

      {/* HEADER RIGHT SECTION */}
      <div className="topbar-right">

        {/* SYSTEM STATUS */}
        <div className="system-status">
          <span className="status-dot"></span>
          <span>All Systems Online</span>
        </div>

        {/* SEARCH BUTTON */}
        <button
          type="button"
          className="icon-button"
          aria-label="Search"
          title="Search"
        >
          <Search size={19} />
        </button>

        {/* NOTIFICATION BUTTON */}
        <button
          type="button"
          className="icon-button"
          aria-label="Notifications"
          title="Notifications"
        >
          <Bell size={19} />
        </button>

        {/* ADMIN PROFILE */}
        <div className="profile">

          <div className="avatar">
            P
          </div>

          <div className="profile-info">
            <strong>Administrator</strong>
            <span>System Admin</span>
          </div>

        </div>

      </div>

    </header>
  );
}
