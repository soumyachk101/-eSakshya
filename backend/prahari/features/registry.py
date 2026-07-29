from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Feature:
    name: str
    group: str
    dtype: str
    compute_fn: Callable[..., Any] | None
    reason_code: str
    direction: str
    plain_english: str
    receiver_observable: bool


FEATURES: list[Feature] = []
RECEIVER_FEATURES = [f for f in FEATURES if f.receiver_observable]
