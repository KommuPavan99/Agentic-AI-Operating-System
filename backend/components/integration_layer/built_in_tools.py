import ast
import operator

from datetime import datetime, timezone

from backend.components.integration_layer.base_tool import BaseTool


class CalculatorTool(BaseTool):

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def __init__(self):
        super().__init__(
            name="calculator",
            description="Performs basic arithmetic calculations."
        )

    def calculate(self, node):

        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numeric values are allowed.")
            return node.value

        if isinstance(node, ast.BinOp):

            operator_type = type(node.op)

            if operator_type not in self.OPERATORS:
                raise ValueError("Unsupported arithmetic operator.")

            left = self.calculate(node.left)
            right = self.calculate(node.right)

            if operator_type is ast.Pow and abs(right) > 10:
                raise ValueError("Exponent is too large.")

            result = self.OPERATORS[operator_type](left, right)

            if isinstance(result, (int, float)) and abs(result) > 1e100:
                raise ValueError("Calculation result is too large.")

            return result

        if isinstance(node, ast.UnaryOp):

            operator_type = type(node.op)

            if operator_type not in self.OPERATORS:
                raise ValueError("Unsupported unary operator.")

            return self.OPERATORS[operator_type](
                self.calculate(node.operand)
            )

        raise ValueError("Invalid mathematical expression.")

    def execute(self, arguments: dict):

        expression = arguments.get("expression")

        if not isinstance(expression, str) or not expression.strip():
            raise ValueError("A mathematical expression is required.")

        if len(expression) > 100:
            raise ValueError("Expression is too long.")

        try:
            tree = ast.parse(expression, mode="eval")
            result = self.calculate(tree.body)

            return {
                "expression": expression,
                "result": result
            }

        except (SyntaxError, ZeroDivisionError, OverflowError) as error:
            raise ValueError("Invalid or undefined calculation.") from error


class DateTimeTool(BaseTool):

    def __init__(self):
        super().__init__(
            name="datetime",
            description="Returns the current UTC date and time."
        )

    def execute(self, arguments: dict):

        current_time = datetime.now(timezone.utc)

        return {
            "date": current_time.date().isoformat(),
            "time": current_time.time().isoformat(),
            "timezone": "UTC"
        }