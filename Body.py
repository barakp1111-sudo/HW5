class Body:
    def __init__(self, mass, heat_capacity, temperature):
        if mass <= 0:
            raise ValueError("Mass must be greater than 0.")
        if heat_capacity <= 0:
            raise ValueError("Heat capacity must be greater than 0.")
        if temperature < 0:
            raise ValueError("Temperature must be 0 or higher.")

        self.mass = float(mass)
        self.heat_capacity = float(heat_capacity)
        self.temperature = float(temperature)

    def add_heat(self, heat):
        delta_t = heat / (self.mass * self.heat_capacity)
        self.temperature = max(0.0, self.temperature + delta_t)
        return self.temperature


if __name__ == "__main__":
    body = Body(mass=100, heat_capacity=0.15, temperature=200)
    print("After +20 J:", body.add_heat(20))
    print("After -40 J:", body.add_heat(-40))
