
from database import add_violation, get_vehicle, update_license


class BlockchainSystem:

    def __init__(self):
        self.violation_threshold = 3

    def process_violations(self, plate, violations):

        for v in violations:
            print(f"[BLOCKCHAIN] Logging violation: {plate} -> {v}")
            add_violation(plate, v)

        vehicle = get_vehicle(plate)

        if vehicle:
            violation_count = vehicle[1]

            if violation_count >= self.violation_threshold:
                update_license(plate, "REVOKED")
                print(f"[BLOCKCHAIN] License revoked for {plate}")
                return "REVOKED"

        return "ACTIVE"
