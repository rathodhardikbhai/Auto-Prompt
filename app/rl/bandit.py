from __future__ import annotations
import math
import random
from typing import Dict, List

# Simple epsilon-greedy contextual bandit (in-memory).
class EpsilonGreedyBandit:
    def __init__(self, epsilon: float = 0.1):
        self.epsilon = epsilon
        self.counts: Dict[str, int] = {}
        self.values: Dict[str, float] = {}

    def select(self, arms: List[str]) -> str:
        for a in arms:
            self.counts.setdefault(a, 0)
            self.values.setdefault(a, 0.0)

        if random.random() < self.epsilon:
            return random.choice(arms)
        return max(arms, key=lambda a: self.values.get(a, 0.0))

    def update(self, arm: str, reward: float) -> None:
        c = self.counts.get(arm, 0) + 1
        v = self.values.get(arm, 0.0)
        # incremental mean
        new_v = v + (reward - v) / c
        self.counts[arm] = c
        self.values[arm] = new_v
