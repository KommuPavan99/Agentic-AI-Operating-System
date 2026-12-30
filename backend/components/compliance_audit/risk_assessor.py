
from datetime import datetime, timezone


class RiskAssessor:
    """
    Evaluates the potential risk associated with system actions.

    Risk levels:
        LOW
        MEDIUM
        HIGH
    """

    RISK_LEVELS = {
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3,
    }

    HIGH_RISK_ACTIONS = {
        "delete_all_data",
        "disable_audit_logging",
        "bypass_access_control",
        "unauthorized_data_access",
        "modify_compliance_policy",
    }

    MEDIUM_RISK_ACTIONS = {
        "delete_record",
        "export_data",
        "modify_access_control",
        "deploy_to_production",
        "update_user_permissions",
    }

    def assess(self, action):
        if not isinstance(action, str) or not action.strip():
            raise ValueError("Action must be a non-empty string.")

        normalized_action = (
            action.strip().lower().replace(" ", "_")
        )

        if normalized_action in self.HIGH_RISK_ACTIONS:
            risk_level = "HIGH"
            risk_score = 90
            reason = "This action may significantly affect system security or integrity."

        elif normalized_action in self.MEDIUM_RISK_ACTIONS:
            risk_level = "MEDIUM"
            risk_score = 60
            reason = "This action involves sensitive system operations or data."

        else:
            risk_level = "LOW"
            risk_score = 20
            reason = "This action has a relatively low operational risk."

        return {
            "action": normalized_action,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "reason": reason,
            "assessed_at": datetime.now(timezone.utc).isoformat(),
        }

    def get_risk_levels(self):
        return self.RISK_LEVELS.copy()
