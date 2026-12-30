
from uuid import uuid4
from datetime import datetime, timezone

from .schemas import (
    QualityEvaluationRequest,
    QualityEvaluationResponse
)


class QualityEvaluator:

    def __init__(self, store, event_logger=None):
        self.store = store
        self.event_logger = event_logger

    def evaluate(self, request: QualityEvaluationRequest):

        execution_success = (
            request.execution_status.upper() == "SUCCESS"
        )

        response_available = bool(
            request.response and request.response.strip()
        )

        retrieval_available = (
            request.retrieval_source_count > 0
        )

        # Basic rule-based score out of 100.
        score = 0

        if execution_success:
            score += 50

        if response_available:
            score += 50

        if score >= 90:
            rating = "EXCELLENT"
        elif score >= 70:
            rating = "GOOD"
        elif score >= 40:
            rating = "FAIR"
        else:
            rating = "POOR"

        suggestions = []

        if not execution_success:
            suggestions.append(
                "Investigate the execution failure."
            )

        if not response_available:
            suggestions.append(
                "Ensure the AI system generates a non-empty response."
            )

        if not retrieval_available:
            suggestions.append(
                "No knowledge sources were retrieved. "
                "Check whether retrieval was required for this request."
            )

        if not suggestions:
            suggestions.append(
                "Basic execution and response checks passed."
            )

        evaluated_at = datetime.now(timezone.utc)

        evaluation = {
            "evaluation_id": str(uuid4()),
            "score": float(score),
            "rating": rating,
            "execution_success": execution_success,
            "response_available": response_available,
            "retrieval_source_count": max(
                0, request.retrieval_source_count
            ),
            "indicators": {
                "execution_status": request.execution_status,
                "execution_success": execution_success,
                "response_available": response_available,
                "retrieval_available": retrieval_available,
                "retrieval_source_count": max(
                    0, request.retrieval_source_count
                )
            },
            "suggestions": suggestions,
            "evaluated_at": evaluated_at.isoformat()
        }

        self.store.insert_quality_evaluation(evaluation)

        if self.event_logger:
            self.event_logger.log_event(
                event_type="QUALITY_EVALUATED",
                component="AI Quality Evaluator",
                message=f"AI response evaluated with score {score}/100",
                metadata={
                    "evaluation_id": evaluation["evaluation_id"],
                    "rating": rating
                }
            )

        return QualityEvaluationResponse(
            score=score,
            rating=rating,
            execution_success=execution_success,
            response_available=response_available,
            retrieval_source_count=evaluation[
                "retrieval_source_count"
            ],
            indicators=evaluation["indicators"],
            suggestions=suggestions,
            evaluated_at=evaluated_at
        )
