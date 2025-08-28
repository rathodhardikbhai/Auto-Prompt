from __future__ import annotations
import uuid
import random
from typing import Dict, Any, List

class ABTester:
    def __init__(self):
        self.experiments: Dict[str, Dict[str, Any]] = {}
        self.assignments: Dict[str, str] = {}

    def create_experiment(self, variants: List[Dict[str, Any]], success_metric: str = "accuracy", sample_size: int = 1000) -> Dict[str, Any]:
        exp_id = f"exp-{uuid.uuid4()}"
        self.experiments[exp_id] = {"variants": variants, "success_metric": success_metric, "sample_size": sample_size}
        return {"experiment_id": exp_id, "variants": variants, "success_metric": success_metric, "sample_size": sample_size}

    def assign(self, request_id: str, experiment_id: str) -> Dict[str, Any]:
        if request_id in self.assignments:
            vid = self.assignments[request_id]
        else:
            vids = [v["id"] for v in self.experiments[experiment_id]["variants"]]
            vid = random.choice(vids)
            self.assignments[request_id] = vid
        return {"variant_id": vid}

    def record_outcome(self, experiment_id: str, variant_id: str, reward: float) -> None:
        # Stub: aggregate outcome for later stats
        exp = self.experiments.get(experiment_id, {})
        agg = exp.setdefault("agg", {})
        a = agg.setdefault(variant_id, {"n": 0, "sum": 0.0})
        a["n"] += 1
        a["sum"] += reward
