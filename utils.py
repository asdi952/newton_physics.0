from typing import TypeVar

A = TypeVar("A")
def require(val: A | None, msg: str = "Required value was None") -> A:
    if val is None:
        raise ValueError(msg)
    return val


