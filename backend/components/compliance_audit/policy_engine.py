
from datetime import datetime, timezone


class PolicyEngine:
    """
    Evaluates system actions against predefined compliance policies.

    Decisions:
        ALLOW
        DENY
        REQUIRES_APPROVAL
    """

    POLICY_VERSION = "1.0"

    BLOCKED_ACTIONS = {
        "delete_all_data",
        "disable_audit_logging",
        "bypass_access_control",
        "unauthorized_data_access",
    }

    APPROVAL_REQUIRED_ACTIONS = {
        "delete_record",
        "export_data",
        "modify_access_control",
        "deploy_to_production",
        "modify_compliance_policy",
    }

    def __init__(self):
        self.policies = {
            "blocked_actions": set(self.BLOCKED_ACTIONS),
            "approval_required_actions": set(
                self.APPROVAL_REQUIRED_ACTIONS
            ),
        }

    @staticmethod
    def normalize_action(action):
        if not isinstance(action, str) or not action.strip():
            raise ValueError("Action must be a non-empty string.")

        return action.strip().lower().replace(" ", "_")

    def evaluate(self, action, role="operator"):
        normalized_action = self.normalize_action(action)

        if normalized_action in self.policies["blocked_actions"]:
            decision = "DENY"
            reason = "This action is prohibited by system policy."
            matched_rule = "blocked_action"

        elif normalized_action in self.policies[
            "approval_required_actions"
        ]:
            decision = "REQUIRES_APPROVAL"
            reason = "This action requires administrator approval."
            matched_rule = "approval_required"

        else:
            decision = "ALLOW"
            reason = "No policy restriction matched this action."
            matched_rule = "default_allow"

        return {
            "action": normalized_action,
            "role": role,
            "decision": decision,
            "reason": reason,
            "matched_rule": matched_rule,
            "policy_version": self.POLICY_VERSION,
            "evaluated_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

    def get_policies(self):
        return {
            "policy_version": self.POLICY_VERSION,
            "blocked_actions": sorted(
                self.policies["blocked_actions"]
            ),
            "approval_required_actions": sorted(
                self.policies["approval_required_actions"]
            ),
        }
