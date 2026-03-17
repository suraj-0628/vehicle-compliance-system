
class ViolationEngine:

    def __init__(self):
        self.speed_limit = 60
        self.emission_limit = 300

    def evaluate(self, plate_number, speed, emission,
                 helmet_detected=True, rider_count=1):

        violations = []

        if speed > self.speed_limit:
            violations.append("OVERSPEED")

        if emission > self.emission_limit:
            violations.append("HIGH_EMISSION")

        if not helmet_detected:
            violations.append("NO_HELMET")

        if rider_count > 2:
            violations.append("TRIPLE_RIDING")

        return violations
