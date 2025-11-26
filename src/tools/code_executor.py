"""Safe code execution tool for calculations."""

import ast
import operator
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


class SafeCodeExecutor:
    """Execute safe Python code for calculations."""

    # Allowed operations
    ALLOWED_OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    # Allowed functions
    ALLOWED_FUNCTIONS = {
        'abs': abs,
        'min': min,
        'max': max,
        'sum': sum,
        'len': len,
        'round': round,
        'sorted': sorted,
    }

    def __init__(self):
        self.namespace = self.ALLOWED_FUNCTIONS.copy()

    def evaluate_expression(self, expression: str) -> Any:
        """
        Safely evaluate a mathematical expression.

        Args:
            expression: String expression to evaluate

        Returns:
            Result of the evaluation
        """
        try:
            # Parse the expression
            tree = ast.parse(expression, mode='eval')

            # Validate it only contains safe operations
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if not isinstance(node.func, ast.Name):
                        raise ValueError("Function calls must be simple names")
                    if node.func.id not in self.ALLOWED_FUNCTIONS:
                        raise ValueError(f"Function '{node.func.id}' not allowed")

                elif isinstance(node, (ast.BinOp, ast.UnaryOp)):
                    op_type = type(node.op)
                    if op_type not in self.ALLOWED_OPS:
                        raise ValueError(f"Operation {op_type.__name__} not allowed")

            # Evaluate the expression
            result = eval(compile(tree, '<string>', 'eval'), {"__builtins__": {}}, self.namespace)
            logger.info(f"Evaluated: {expression} = {result}")
            return result

        except Exception as e:
            logger.error(f"Evaluation failed for '{expression}': {e}")
            raise ValueError(f"Failed to evaluate expression: {e}")

    def execute_calculation(self, description: str, expression: str) -> Dict[str, Any]:
        """
        Execute a calculation with description.

        Args:
            description: What is being calculated
            expression: The expression to evaluate

        Returns:
            Dictionary with description, expression, and result
        """
        try:
            result = self.evaluate_expression(expression)
            return {
                "description": description,
                "expression": expression,
                "result": result,
                "success": True
            }
        except Exception as e:
            return {
                "description": description,
                "expression": expression,
                "error": str(e),
                "success": False
            }

    def get_tool_description(self) -> Dict[str, Any]:
        """Get tool description for LLM."""
        return {
            "name": "calculate",
            "description": "Safely execute mathematical calculations and expressions",
            "parameters": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '2 + 2', 'sum([1,2,3])')"
                },
                "description": {
                    "type": "string",
                    "description": "Description of what is being calculated"
                }
            },
            "allowed_operations": list(self.ALLOWED_FUNCTIONS.keys())
        }
