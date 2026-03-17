
import random


class SensorSystem:

    def __init__(self):

        self.speed_base = 50
        self.emission_base = 300


    def read_sensors(self):

        # simulate speed variation
        speed = self.speed_base + random.randint(-20, 30)

        # simulate emission fluctuation
        emission = self.emission_base + random.randint(-80, 120)

        # keep values realistic
        speed = max(0, speed)
        emission = max(0, emission)

        return {
            "speed": speed,
            "emission": emission
        }
