from config import VIOLATION_THRESHOLD
from database import (
    record_violation,
    get_violation_count,
    update_license_status
)


class BlockchainSystem:
    """
    Simulated blockchain enforcement system.
    In a real system this would interact with a blockchain network.
    """

    def __init__(self):
        pass


    def log_violation(self, plate_number, violation_type):
        """
        Record violation to database (simulating blockchain logging)
        """

        print(f"[BLOCKCHAIN] Logging violation: {plate_number} -> {violation_type}")

        record_violation(plate_number, violation_type)


    def check_license_status(self, plate_number):
        """
        Check if violation threshold is exceeded
        """

        count = get_violation_count(plate_number)

        if count >= VIOLATION_THRESHOLD:

            print(f"[BLOCKCHAIN] License revoked for {plate_number}")

            update_license_status(plate_number, "REVOKED")

            return "REVOKED"

        return "ACTIVE"


    def process_violations(self, plate_number, violations):
        """
        Process all violations for a vehicle
        """

        for violation in violations:

            self.log_violation(plate_number, violation)

        status = self.check_license_status(plate_number)

        return status