
import { useCallback, useEffect, useState } from "react";

import {
  BrainCircuit,
  Sparkles,
  Target,
  ListChecks,
  GitBranch,
  Play,
  RefreshCw,
  CheckCircle2,
  Circle,
  Clock3,
  AlertCircle,
  ArrowRight,
  Layers3,
  LoaderCircle,
  FileText
} from "lucide-react";

import {
  generatePlan,
  getPlans,
  executePlan
} from "../services/api";


function getPlanObject(response) {
  return response?.plan || response?.data?.plan || response?.data || response;
}


function getPlanList(response) {
  if (Array.isArray(response)) return response;
  if (Array.isArray(response?.plans)) return response.plans;
  if (Array.isArray(response?.data)) return response.data;
  if (Array.isArray(response?.data?.plans)) return response.data.plans;

  return [];
}


export default function AutonomousPlanning() {

  const [objective, setObjective] = useState("");

  const [plan, setPlan] = useState(null);

  const [plans, setPlans] = useState([]);

  const [generating, setGenerating] = useState(false);

  const [executing, setExecuting] = useState(false);

  const [loadingHistory, setLoadingHistory] = useState(false);

  const [error, setError] = useState("");

  const [executionResult, setExecutionResult] = useState(null);


  // Load previously generated plans
  const loadPlans = useCallback(async () => {
    setLoadingHistory(true);

    try {
      const response = await getPlans();
      setPlans(getPlanList(response));
    } catch (err) {
      console.error("Unable to load planning history:", err);
    } finally {
      setLoadingHistory(false);
    }
  }, []);


  useEffect(() => {
    loadPlans();
  }, [loadPlans]);


  // Generate a new plan
  const handleGeneratePlan = async (event) => {
    event.preventDefault();

    if (objective.trim().length < 5) {
      setError("Please enter an objective containing at least 5 characters.");
      return;
    }

    setGenerating(true);
    setError("");
    setPlan(null);
    setExecutionResult(null);

    try {
      const response = await generatePlan(objective.trim());
      const generatedPlan = getPlanObject(response);

      if (!generatedPlan?.plan_id || !Array.isArray(generatedPlan.tasks)) {
        throw new Error(
          "The backend response does not contain a valid generated plan."
        );
      }

      setPlan(generatedPlan);

      await loadPlans();

    } catch (err) {
      console.error("Plan generation failed:", err);
      setError(err.message || "Unable to generate a plan.");
    } finally {
      setGenerating(false);
    }
  };


  // Execute the generated plan
  const handleExecutePlan = async () => {
    if (!plan?.plan_id) return;

    setExecuting(true);
    setError("");
    setExecutionResult(null);

    try {
      const response = await executePlan(plan.plan_id);

      setExecutionResult(response);

      const updatedPlan = {
        ...plan,
        status: response?.status || "EXECUTED"
      };

      setPlan(updatedPlan);

      await loadPlans();

    } catch (err) {
      console.error("Plan execution failed:", err);
      setError(err.message || "Unable to execute the plan.");
    } finally {
      setExecuting(false);
    }
  };


  // Select a plan from history
  const handleSelectPlan = (selectedPlan) => {
    setPlan(selectedPlan);
    setObjective(selectedPlan.objective || "");
    setExecutionResult(null);
    setError("");
  };


  const getStatusClass = (status) => {
    const normalized = String(status || "PENDING").toUpperCase();

    if (
      normalized.includes("COMPLETE") ||
      normalized.includes("EXECUTED")
    ) {
      return "success";
    }

    if (
      normalized.includes("FAIL") ||
      normalized.includes("ERROR")
    ) {
      return "danger";
    }

    if (
      normalized.includes("EXECUT") ||
      normalized.includes("RUNNING")
    ) {
      return "running";
    }

    return "pending";
  };


  const taskCount = plan?.tasks?.length || 0;


  return (
    <div className="dashboard planning-page">

      {/* PAGE HEADER */}
      <div className="page-heading">

        <div>
          <div className="eyebrow">
            PHASE 2 / COMPONENT 06
          </div>

          <h1>Autonomous Planning System</h1>

          <p>
            Analyze objectives, decompose tasks, identify dependencies
            and generate structured execution plans.
          </p>
        </div>

        <div className="planning-header-icon">
          <BrainCircuit size={27} />
          <span>PLANNING ENGINE</span>
        </div>

      </div>


      {/* INTRODUCTION BANNER */}
      <section className="planning-banner">

        <div className="planning-banner-content">

          <div className="planning-banner-label">
            <Sparkles size={14} />
            INTELLIGENT TASK PLANNING
          </div>

          <h2>
            Turn objectives into actionable plans.
          </h2>

          <p>
            Submit an objective. The planning engine analyzes the goal,
            breaks it into logical tasks, identifies dependencies and
            validates the resulting plan.
          </p>

        </div>

        <div className="planning-banner-art">
          <Target size={76} strokeWidth={1.1} />
        </div>

      </section>


      {/* ERROR MESSAGE */}
      {error && (
        <div className="planning-alert">
          <AlertCircle size={19} />
          <span>{error}</span>
        </div>
      )}


      {/* OBJECTIVE INPUT */}
      <section className="planning-panel">

        <div className="planning-panel-heading">

          <div className="planning-panel-title">
            <div className="planning-section-icon purple">
              <Target size={20} />
            </div>

            <div>
              <h2>Define Your Objective</h2>
              <p>Describe what you want the AI system to accomplish.</p>
            </div>
          </div>

          <span className="planning-step-label">
            STEP 01
          </span>

        </div>


        <form onSubmit={handleGeneratePlan}>

          <label className="planning-label" htmlFor="planning-objective">
            MAIN OBJECTIVE
          </label>

          <textarea
            id="planning-objective"
            className="planning-objective-input"
            value={objective}
            onChange={(event) => setObjective(event.target.value)}
            placeholder="Example: Research the latest developments in Agentic AI and prepare a structured technical report..."
            rows={4}
            minLength={5}
            required
          />

          <div className="planning-input-footer">

            <span>
              {objective.length} characters
            </span>

            <button
              type="submit"
              className="planning-primary-button"
              disabled={generating || objective.trim().length < 5}
            >
              {generating ? (
                <>
                  <LoaderCircle size={17} className="planning-spin" />
                  Generating Plan...
                </>
              ) : (
                <>
                  <Sparkles size={17} />
                  Generate Plan
                </>
              )}
            </button>

          </div>

        </form>

      </section>


      {/* PLAN SUMMARY */}
      <section className="planning-stat-grid">

        <div className="planning-stat-card">
          <div className="planning-stat-icon purple">
            <FileText size={20} />
          </div>

          <div>
            <span>Generated Plans</span>
            <strong>{plans.length}</strong>
          </div>
        </div>


        <div className="planning-stat-card">
          <div className="planning-stat-icon blue">
            <ListChecks size={20} />
          </div>

          <div>
            <span>Current Plan Tasks</span>
            <strong>{taskCount}</strong>
          </div>
        </div>


        <div className="planning-stat-card">
          <div className="planning-stat-icon cyan">
            <GitBranch size={20} />
          </div>

          <div>
            <span>Task Dependencies</span>
            <strong>
              {plan?.tasks
                ? plan.tasks.reduce(
                    (total, task) =>
                      total + (task.dependencies?.length || 0),
                    0
                  )
                : 0}
            </strong>
          </div>
        </div>


        <div className="planning-stat-card">
          <div className="planning-stat-icon green">
            <CheckCircle2 size={20} />
          </div>

          <div>
            <span>Plan Status</span>
            <strong className="planning-stat-status">
              {plan?.status || "NOT STARTED"}
            </strong>
          </div>
        </div>

      </section>


      {/* GENERATED PLAN */}
      {plan && (

        <section className="planning-results">

          {/* PLAN HEADING */}
          <div className="planning-panel">

            <div className="planning-panel-heading">

              <div className="planning-panel-title">

                <div className="planning-section-icon green">
                  <Layers3 size={20} />
                </div>

                <div>
                  <h2>Generated Execution Plan</h2>
                  <p>Your objective has been converted into structured tasks.</p>
                </div>

              </div>

              <span className={`planning-status ${getStatusClass(plan.status)}`}>
                {plan.status || "GENERATED"}
              </span>

            </div>


            <div className="planning-plan-meta">

              <div>
                <span>PLAN IDENTIFIER</span>
                <strong>{plan.plan_id}</strong>
              </div>

              <div>
                <span>TOTAL TASKS</span>
                <strong>{plan.total_tasks ?? taskCount}</strong>
              </div>

              <div>
                <span>OBJECTIVE</span>
                <strong>{plan.objective}</strong>
              </div>

            </div>

          </div>


          {/* TASK BREAKDOWN */}
          <div className="planning-panel">

            <div className="planning-panel-heading">

              <div className="planning-panel-title">

                <div className="planning-section-icon blue">
                  <ListChecks size={20} />
                </div>

                <div>
                  <h2>Task Decomposition</h2>
                  <p>Tasks generated from the submitted objective.</p>
                </div>

              </div>

              <span className="planning-step-label">
                STEP 02
              </span>

            </div>


            <div className="planning-task-list">

              {plan.tasks.map((task, index) => (

                <div className="planning-task-card" key={task.task_id || index}>

                  <div className="planning-task-number">
                    {String(task.sequence || index + 1).padStart(2, "0")}
                  </div>

                  <div className="planning-task-content">

                    <div className="planning-task-title-row">
                      <h3>{task.task_name}</h3>

                      <span className={`planning-status ${getStatusClass(task.status)}`}>
                        {task.status || "PENDING"}
                      </span>
                    </div>

                    <p>{task.description}</p>

                    <div className="planning-task-dependencies">

                      <GitBranch size={14} />

                      <span>
                        Dependencies:{" "}
                        {task.dependencies?.length
                          ? task.dependencies.join(", ")
                          : "None"}
                      </span>

                    </div>

                  </div>

                </div>

              ))}

            </div>

          </div>


          {/* REASONING */}
          {plan.reasoning && (

            <div className="planning-panel">

              <div className="planning-panel-heading">

                <div className="planning-panel-title">

                  <div className="planning-section-icon purple">
                    <BrainCircuit size={20} />
                  </div>

                  <div>
                    <h2>Planning Reasoning</h2>
                    <p>Objective analysis returned by the planning engine.</p>
                  </div>

                </div>

              </div>

              <div className="planning-reasoning">
                {plan.reasoning}
              </div>

            </div>

          )}


          {/* EXECUTION */}
          <div className="planning-execution-panel">

            <div>
              <div className="planning-execution-title">
                <Play size={19} />
                Ready for Workflow Execution
              </div>

              <p>
                Send this generated plan to the existing Workflow Engine
                for execution.
              </p>
            </div>

            <button
              type="button"
              className="planning-execute-button"
              onClick={handleExecutePlan}
              disabled={
                executing ||
                String(plan.status || "").toUpperCase().includes("EXECUTING") ||
                String(plan.status || "").toUpperCase().includes("COMPLETED")
              }
            >

              {executing ? (
                <>
                  <LoaderCircle size={17} className="planning-spin" />
                  Executing...
                </>
              ) : (
                <>
                  <Play size={17} />
                  Execute Plan
                </>
              )}

            </button>

          </div>


          {/* EXECUTION RESPONSE */}
          {executionResult && (

            <div className="planning-execution-result">

              <div className="planning-result-heading">
                <CheckCircle2 size={19} />
                Workflow Engine Response
              </div>

              <pre>
                {JSON.stringify(executionResult, null, 2)}
              </pre>

            </div>

          )}

        </section>

      )}


      {/* PLANNING HISTORY */}
      <section className="planning-panel planning-history">

        <div className="planning-panel-heading">

          <div className="planning-panel-title">

            <div className="planning-section-icon cyan">
              <Clock3 size={20} />
            </div>

            <div>
              <h2>Planning History</h2>
              <p>Previously generated plans available from the backend.</p>
            </div>

          </div>

          <button
            type="button"
            className="planning-refresh-button"
            onClick={loadPlans}
            disabled={loadingHistory}
            title="Refresh planning history"
          >
            <RefreshCw
              size={16}
              className={loadingHistory ? "planning-spin" : ""}
            />
            Refresh
          </button>

        </div>


        {loadingHistory && plans.length === 0 ? (

          <div className="planning-empty-state">
            <LoaderCircle size={22} className="planning-spin" />
            Loading planning history...
          </div>

        ) : plans.length === 0 ? (

          <div className="planning-empty-state">
            <Circle size={22} />
            No generated plans available yet.
          </div>

        ) : (

          <div className="planning-history-list">

            {plans.map((historyPlan, index) => (

              <button
                type="button"
                className={`planning-history-item ${
                  plan?.plan_id === historyPlan.plan_id ? "selected" : ""
                }`}
                key={historyPlan.plan_id || index}
                onClick={() => handleSelectPlan(historyPlan)}
              >

                <div className="planning-history-icon">
                  <FileText size={18} />
                </div>

                <div className="planning-history-content">
                  <strong>{historyPlan.objective || "Untitled objective"}</strong>

                  <span>
                    {historyPlan.total_tasks ?? historyPlan.tasks?.length ?? 0}
                    {" "}tasks · {historyPlan.plan_id}
                  </span>
                </div>

                <span className={`planning-status ${getStatusClass(historyPlan.status)}`}>
                  {historyPlan.status || "GENERATED"}
                </span>

                <ArrowRight size={16} />

              </button>

            ))}

          </div>

        )}

      </section>


      {/* COMPONENT FLOW */}
      <section className="planning-flow-panel">

        <div className="planning-flow-heading">
          HOW COMPONENT 06 WORKS
        </div>

        <div className="planning-flow">

          <div className="planning-flow-step">
            <Target size={21} />
            <span>Objective</span>
          </div>

          <ArrowRight size={17} />

          <div className="planning-flow-step">
            <BrainCircuit size={21} />
            <span>Analysis</span>
          </div>

          <ArrowRight size={17} />

          <div className="planning-flow-step">
            <ListChecks size={21} />
            <span>Decomposition</span>
          </div>

          <ArrowRight size={17} />

          <div className="planning-flow-step">
            <GitBranch size={21} />
            <span>Dependencies</span>
          </div>

          <ArrowRight size={17} />

          <div className="planning-flow-step">
            <Play size={21} />
            <span>Workflow Engine</span>
          </div>

        </div>

      </section>

    </div>
  );
}
