class OptimizationEngine:

    def generate_recommendations(self, analysis):

        recommendations = []

        for bottleneck in analysis["bottlenecks"]:

            component = bottleneck["component"]

            if component == "CPU":
                recommendations.append({
                    "priority": "HIGH",
                    "title": "Optimize CPU utilization",
                    "description": (
                        "System CPU utilization has exceeded "
                        "the configured threshold."
                    ),
                    "suggested_action": (
                        "Profile CPU-intensive operations, "
                        "reduce unnecessary computations, "
                        "and consider asynchronous or background "
                        "processing where appropriate."
                    )
                })

            elif component == "Memory":
                recommendations.append({
                    "priority": "HIGH",
                    "title": "Reduce memory consumption",
                    "description": (
                        "System memory utilization is high."
                    ),
                    "suggested_action": (
                        "Review memory-intensive objects, "
                        "release unused resources, limit "
                        "unnecessary model instances, and "
                        "optimize caching."
                    )
                })

            elif component == "Execution Reliability":
                recommendations.append({
                    "priority": "HIGH",
                    "title": "Improve execution reliability",
                    "description": (
                        "A significant percentage of tracked "
                        "operations have failed."
                    ),
                    "suggested_action": (
                        "Inspect error logs, validate inputs, "
                        "improve exception handling, and "
                        "review external service availability."
                    )
                })

            else:
                recommendations.append({
                    "priority": "MEDIUM",
                    "title": f"Improve {component} performance",
                    "description": bottleneck["description"],
                    "suggested_action": (
                        "Profile this operation, identify "
                        "the slowest processing steps, and "
                        "reduce unnecessary work."
                    )
                })

        if not recommendations:
            recommendations.append({
                "priority": "LOW",
                "title": "Maintain current performance",
                "description": (
                    "No significant performance bottlenecks "
                    "were detected in the collected metrics."
                ),
                "suggested_action": (
                    "Continue monitoring system resources "
                    "and execution performance."
                )
            })

        return recommendations