

def calculator(operator: str, first_number: float, second_number: float):
    """Execute basic arithmetic operations"""
    if operator == 'add' or operator == "+":
        return first_number + second_number
    elif operator == 'substract' or operator == "-":
        return first_number - second_number
    elif operator == 'multiply' or operator == "*":
        return first_number * second_number
    elif operator == 'divide' or operator == "/":
        if second_number == 0:
            raise ValueError("Cannot divide by zero")
        return first_number / second_number
    else:
        raise ValueError(f"Unsupported operator: {operator}")
