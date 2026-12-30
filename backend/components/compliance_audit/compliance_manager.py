
from backend.components.compliance_audit.policy_engine import PolicyEngine
from backend.components.compliance_audit.risk_assessor import RiskAssessor
from backend.components.compliance_audit.access_control import AccessControl


class ComplianceManager:
    """
    Coordinates policy evaluation, risk assessment,
    and role-based access control.
    """

    def __init__(self):
        self.policy_engine = PolicyEngine()
        self.risk_assessor = RiskAssessor()
        self.access_control = AccessControl()

    def evaluate_action(self, action, role="operator"):

        policy_result = self.policy_engine.evaluate(
            action, role
        )

        risk_result = self.risk_assessor.assess(action)

        permission_granted = self.access_control.check_permission(
            role, "execute"
        )

        if not permission_granted:
            final_decision = "DENY"
            reason = "The user's role does not have execution permission."

        elif policy_result["decision"] == "DENY":
            final_decision = "DENY"
            reason = policy_result["reason"]

        elif policy_result["decision"] == "REQUIRES_APPROVAL":
            final_decision = "REQUIRES_APPROVAL"
            reason = policy_result["reason"]

        else:
            final_decision = "ALLOW"
            reason = "Access control and policy checks passed."

        return {
            "action": policy_result["action"],
            "role": role,
            "decision": final_decision,
            "reason": reason,
            "permission_granted": permission_granted,
            "policy": policy_result,
            "risk": risk_result,
        }
