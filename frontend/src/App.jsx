
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import "./App.css";

import Dashboard from "./pages/Dashboard";
import AgentOrchestration from "./pages/AgentOrchestration";
import WorkflowEngine from "./pages/WorkflowEngine";
import MemoryContext from "./pages/MemoryContext";
import ComplianceAudit from "./pages/ComplianceAudit";
import IntegrationLayer from "./pages/IntegrationLayer";
import AutonomousPlanning from "./pages/AutonomousPlanning";
import KnowledgeIntelligence from "./pages/KnowledgeIntelligence";
import PerformanceOptimization from "./pages/PerformanceOptimization";
import Observability from "./pages/Observability";

function AppLayout() {
    return (
        <div className="app-container">

            <Sidebar />

            {/* Main application area */}
            <div className="main-area">

                <Header />

                <div className="page-content">

                    <Routes>
                        <Route path="/" element={<Dashboard />} />

                        <Route
                            path="/agent-orchestration"
                            element={<AgentOrchestration />}
                        />

                        <Route
                            path="/workflow-engine"
                            element={<WorkflowEngine />}
                        />

                        <Route
                            path="/memory-context"
                            element={<MemoryContext />}
                        />

                        <Route
                            path="/compliance-audit"
                            element={<ComplianceAudit />}
                        />

                        <Route
                            path="/integration-layer"
                            element={<IntegrationLayer />}
                        />

                        <Route
                            path="/autonomous-planning"
                            element={<AutonomousPlanning />}
                        />

                        <Route
                            path="/knowledge-intelligence"
                            element={<KnowledgeIntelligence />}
                        />

                        <Route
                            path="/performance-optimization"
                            element={<PerformanceOptimization />}
                        />

                        <Route
                            path="/ai-observability"
                            element={<Observability />}
                        />

                        <Route
                            path="*"
                            element={<Navigate to="/" replace />}
                        />
                    </Routes>

                </div>
            </div>
        </div>
    );
}

function App() {
    return (
        <BrowserRouter>
            <AppLayout />
        </BrowserRouter>
    );
}

export default App;
