# calculator/pkg/calculator.py

from collections.abc import Callable
import re # Import the re module

class Calculator:
    def __init__(self) -> None:
        self.operators: dict[str, Callable[[float, float], float]] = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: a / b,
        }
        self.precedence: dict[str, int] = {
            "+": 1,
            "-": 1,
            "*": 2,
            "/": 2,
            "(": 0,  # Lower precedence for '(' to ensure it stays on the stack
        }

    def evaluate(self, expression: str) -> float | None:
        if not expression or expression.isspace():
            return None
        # Improved tokenization to handle parentheses and multi-digit numbers
        tokens = self._tokenize(expression)
        return self._evaluate_infix(tokens)

    def _tokenize(self, expression: str) -> list[str]:
        # Updated tokenizer to handle expressions without relying on spaces
        # It now correctly extracts numbers, operators, and parentheses.
        token_pattern = re.compile(r'\d+\.?\d*|[+\-*/()]')
        tokens = token_pattern.findall(expression)
        return tokens

    def _evaluate_infix(self, tokens: list[str]) -> float:
        values: list[float] = []
        operators: list[str] = []

        for token in tokens:
            if token == "(":
                operators.append(token)
            elif token == ")":
                while operators and operators[-1] != "(":
                    self._apply_operator(operators, values)
                if not operators or operators[-1] != "(":
                    raise ValueError("mismatched parentheses")
                operators.pop()  # Pop the opening parenthesis
            elif token in self.operators:
                while (
                    operators
                    and operators[-1] != "("
                    and self.precedence.get(operators[-1], 0) >= self.precedence[token]
                ):
                    self._apply_operator(operators, values)
                operators.append(token)
            else:
                try:
                    values.append(float(token))
                except ValueError:
                    raise ValueError(f"invalid token: {token}")

        while operators:
            if operators[-1] == "(":
                raise ValueError("mismatched parentheses")
            self._apply_operator(operators, values)

        if len(values) != 1:
            raise ValueError("invalid expression")

        return values[0]

    def _apply_operator(self, operators: list[str], values: list[float]) -> None:
        if not operators:
            return

        operator = operators.pop()
        if len(values) < 2:
            raise ValueError(f"not enough operands for operator {operator}")

        b = values.pop()
        a = values.pop()

        if operator == "/" and b == 0:
            raise ZeroDivisionError("division by zero")
        
        values.append(self.operators[operator](a, b))
