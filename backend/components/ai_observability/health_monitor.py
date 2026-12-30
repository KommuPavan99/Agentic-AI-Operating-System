
from datetime import datetime, timezone

from .schemas import HealthCheck, HealthResponse


class HealthMonitor:

    def __init__(self, store):
        self.store = store

    def check_health(self):

        checked_at = datetime.now(timezone.utc)

        checks = []

        # Check observability database
        try:
            self.store.health_check()

            checks.append(
                HealthCheck(
                    component="Observability Database",
                    status="HEALTHY",
                    message="SQLite database is accessible.",
                    checked_at=checked_at
                )
            )

        except Exception as error:

            checks.append(
                HealthCheck(
                    component="Observability Database",
                    status="UNHEALTHY",
                    message=str(error),
                    checked_at=checked_at
                )
            )

        # Check backend process
        try:
            import os

            process_id = os.getpid()

            checks.append(
                HealthCheck(
                    component="Backend Application",
                    status="HEALTHY",
                    message=f"Backend process is running. PID: {process_id}",
                    checked_at=checked_at
                )
            )

        except Exception as error:

            checks.append(
                HealthCheck(
                    component="Backend Application",
                    status="UNHEALTHY",
                    message=str(error),
                    checked_at=checked_at
                )
            )

        healthy = sum(
            1 for check in checks
            if check.status == "HEALTHY"
        )

        unhealthy = len(checks) - healthy

        if unhealthy == 0:
            overall_status = "HEALTHY"
        elif healthy > 0:
            overall_status = "DEGRADED"
        else:
            overall_status = "UNHEALTHY"

        return HealthResponse(
            overall_status=overall_status,
            total_checks=len(checks),
            healthy_checks=healthy,
            unhealthy_checks=unhealthy,
            checks=checks,
            checked_at=checked_at
        )
