"""Exercise 3.4: rate a password by looping over its characters."""


def strength(password: str) -> str:
    has_upper = has_lower = has_digit = has_symbol = False
    for char in password:
        if char.isupper():
            has_upper = True
        elif char.islower():
            has_lower = True
        elif char.isdigit():
            has_digit = True
        else:
            has_symbol = True
    kinds = sum([has_upper, has_lower, has_digit, has_symbol])  # True counts as 1
    if len(password) >= 12 and kinds >= 3:
        return "strong"
    if len(password) >= 8 and kinds >= 2:
        return "medium"
    return "weak"


if __name__ == "__main__":
    for pw in ["abc", "password1", "Tr0ub4dor&3xyz"]:
        print(f"{pw:<16} {strength(pw)}")
