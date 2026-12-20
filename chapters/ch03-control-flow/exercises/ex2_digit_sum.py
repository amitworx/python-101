"""Exercise 3.2: add up the digits of a whole number using a while loop."""


def digit_sum(number: int) -> int:
    number = abs(number)
    total = 0
    while number > 0:
        total += number % 10  # last digit
        number //= 10  # drop the last digit
    return total


if __name__ == "__main__":
    print(digit_sum(2027))  # 11
