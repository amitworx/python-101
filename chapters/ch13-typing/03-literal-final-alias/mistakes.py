"""Chapter 13.3: four bugs mypy catches with Literal, Final and NewType.

uv run mypy --strict chapters/ch13-typing/03-literal-final-alias/mistakes.py
"""

import main
from main import OrderId, UserId, cancel_order, message

message("admin", "hi")  # 1: "admin" is not a Role

main.MAX_TOKENS = 4096  # 2: can't assign to a Final name

order = OrderId(5)
user = UserId(9)
cancel_order(order, user)  # 3 and 4: arguments swapped
