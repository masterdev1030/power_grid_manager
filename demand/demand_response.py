import logging

log = logging.getLogger(__name__)


class DemandResponse:
    """
    Manages demand-side response programs.
    When prices spike or supply is tight, certain loads can be curtailed.
    """

    def __init__(self, max_curtailment_pct=20):
        self.max_curtailment_pct = max_curtailment_pct
        self._enrolled = []
        self._active = False
        self._events = []

    def enroll(self, consumer):
        self._enrolled.append(consumer)

    @property
    def enrolled_count(self):
        return len(self._enrolled)

    def activate(self, curtailment_pct, reason=""):
        pct = min(curtailment_pct, self.max_curtailment_pct)
        total_reduction = 0.0

        for consumer in self._enrolled:
            reduction = consumer.curtail(pct)
            total_reduction += reduction

        self._active = True
        self._events.append({
            "curtailment_pct": pct,
            "reduction_mw": total_reduction,
            "reason": reason,
        })

        log.info(f"DR activated: {pct}% curtailment, {total_reduction:.1f}MW reduced — {reason}")
        return total_reduction

    def deactivate(self):
        for consumer in self._enrolled:
            consumer.restore()
        self._active = False

    @property
    def is_active(self):
        return self._active

    @property
    def events(self):
        return list(self._events)

    @property
    def total_reductions_mw(self):
        return sum(e["reduction_mw"] for e in self._events)
