class ReliabilityMetrics:
    """
    Standard utility reliability indices.
    SAIDI, SAIFI, CAIDI — simplified versions.
    """

    def __init__(self, total_customers=100000):
        self.total_customers = total_customers
        self._interruptions = []

    def record_interruption(self, customers_affected, duration_hours, cause=""):
        self._interruptions.append({
            "customers": customers_affected,
            "duration_h": duration_hours,
            "cause": cause,
        })

    @property
    def saidi(self):
        """System Average Interruption Duration Index (minutes)"""
        if self.total_customers <= 0:
            return 0
        total_min = sum(
            i["customers"] * i["duration_h"] * 60
            for i in self._interruptions
        )
        return total_min / self.total_customers

    @property
    def saifi(self):
        """System Average Interruption Frequency Index"""
        if self.total_customers <= 0:
            return 0
        total_affected = sum(i["customers"] for i in self._interruptions)
        return total_affected / self.total_customers

    @property
    def caidi(self):
        """Customer Average Interruption Duration Index (minutes)"""
        if self.saifi <= 0:
            return 0
        return self.saidi / self.saifi

    @property
    def interruption_count(self):
        return len(self._interruptions)

    def summary(self):
        return {
            "saidi_min": round(self.saidi, 2),
            "saifi": round(self.saifi, 4),
            "caidi_min": round(self.caidi, 2),
            "total_interruptions": self.interruption_count,
            "total_customers": self.total_customers,
        }
