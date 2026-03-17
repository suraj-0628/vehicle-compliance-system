from datetime import datetime
from config import SPEED_LIMIT, EMISSION_THRESHOLD
from database import get_insurance_expiry


class ViolationEngine:

    def __init__(self):
        pass


    def check_speed(self, speed):
        """
        Check overspeed violation
        """

        if speed > SPEED_LIMIT:
            return "OVERSPEED"

        return None


    def check_emission(self, emission):
        """
        Check emission violation
        """

        if emission > EMISSION_THRESHOLD:
            return "HIGH_EMISSION"

        return None


    def check_insurance(self, plate_number):
        """
        Check if vehicle insurance has expired
        """

        expiry = get_insurance_expiry(plate_number)

        if expiry is None:
            return None

        expiry_date = datetime.strptime(expiry, "%Y-%m-%d")
        today = datetime.today()

        if today > expiry_date:
            return "INSURANCE_EXPIRED"

        return None


    def check_helmet(self, helmet_detected):
        """
        Helmet detection violation
        """

        if helmet_detected is False:
            return "NO_HELMET"

        return None


    def check_triple_riding(self, rider_count):
        """
        Triple riding violation
        """

        if rider_count > 2:
            return "TRIPLE_RIDING"

        return None


    def evaluate(self, plate_number, speed, emission,
                 helmet_detected=True,
                 rider_count=1):
        """
        Evaluate all violations
        """

        violations = []

        speed_violation = self.check_speed(speed)
        emission_violation = self.check_emission(emission)
        insurance_violation = self.check_insurance(plate_number)
        helmet_violation = self.check_helmet(helmet_detected)
        triple_violation = self.check_triple_riding(rider_count)

        if speed_violation:
            violations.append(speed_violation)

        if emission_violation:
            violations.append(emission_violation)

        if insurance_violation:
            violations.append(insurance_violation)

        if helmet_violation:
            violations.append(helmet_violation)

        if triple_violation:
            violations.append(triple_violation)

        return violations