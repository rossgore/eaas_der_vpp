import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import math
import random
import json

# Solar Array Simulation Component
class SolarArraySimulation:
    def __init__(self, panel_count=60, panel_rating=410, bifacial_gain=0.30, tilt_angle=35):
        self.panel_count = panel_count
        self.panel_rating = panel_rating  # Watts per panel
        self.max_power = panel_count * panel_rating / 1000  # kW
        self.bifacial_gain = bifacial_gain
        self.tilt_angle = tilt_angle
        self.mppt1_panels = panel_count // 2
        self.mppt2_panels = panel_count - self.mppt1_panels
        
    def calculate_solar_position(self, hour, day_of_year=235):  # Aug 23 = day 235
        # Solar position calculation for Yorktown, VA (37.2288°N, 76.5086°W)
        lat = 37.2288
        declination = 23.45 * math.sin(math.radians(360 * (284 + day_of_year) / 365))
        hour_angle = 15 * (hour - 12)  # degrees from solar noon
        
        solar_elevation = math.asin(
            math.sin(math.radians(lat)) * math.sin(math.radians(declination)) +
            math.cos(math.radians(lat)) * math.cos(math.radians(declination)) * 
            math.cos(math.radians(hour_angle))
        )
        
        return max(0, math.degrees(solar_elevation))
    
    def simulate_irradiance(self, hour, weather_factor=1.0):
        """Simulate solar irradiance based on time of day and weather"""
        elevation = self.calculate_solar_position(hour)
        if elevation <= 0:
            return 0
        
        # Base irradiance calculation with atmospheric effects
        air_mass = 1 / math.sin(math.radians(elevation)) if elevation > 0 else float('inf')
        direct_irradiance = 900 * math.exp(-0.357 * air_mass**0.678) if air_mass < 10 else 0
        
        # Add diffuse component and weather effects
        diffuse_irradiance = 100 * (elevation / 90)  # Simple diffuse model
        total_irradiance = (direct_irradiance + diffuse_irradiance) * weather_factor
        
        # Add some realistic variation
        variation = random.uniform(0.9, 1.1)
        return max(0, total_irradiance * variation)
    
    def simulate_temperature(self, hour, ambient_temp=25, irradiance=0):
        """Simulate panel temperature based on ambient and irradiance"""
        # Panel heating due to solar irradiance (NOCT effects)
        temp_rise = (irradiance / 800) * 25  # Approximate temperature rise
        panel_temp = ambient_temp + temp_rise + random.uniform(-2, 2)
        return max(0, panel_temp)
    
    def calculate_power_output(self, irradiance, panel_temp):
        """Calculate power output with temperature and irradiance effects"""
        if irradiance <= 0:
            return 0, 0, 0, 0, 0, 0
        
        # Standard Test Conditions: 1000 W/m², 25°C
        stc_irradiance = 1000
        stc_temp = 25
        temp_coeff = -0.004  # Power temperature coefficient per °C
        
        # Power calculation with irradiance and temperature effects
        irradiance_factor = irradiance / stc_irradiance
        temp_factor = 1 + temp_coeff * (panel_temp - stc_temp)
        
        # Base power output
        base_power = self.max_power * irradiance_factor * temp_factor
        
        # Add bifacial gain (rear side contribution)
        bifacial_contribution = base_power * self.bifacial_gain * 0.7  # Rear albedo factor
        total_power = base_power + bifacial_contribution
        
        # Calculate MPPT parameters (simplified)
        # Voltage decreases with temperature, current increases with irradiance
        base_voltage = 400  # Nominal string voltage
        base_current = 25   # Nominal string current
        
        mppt1_voltage = base_voltage * (1 - 0.003 * (panel_temp - 25)) * random.uniform(0.98, 1.02)
        mppt2_voltage = base_voltage * (1 - 0.003 * (panel_temp - 25)) * random.uniform(0.98, 1.02)
        
        mppt1_current = base_current * irradiance_factor * random.uniform(0.95, 1.05)
        mppt2_current = base_current * irradiance_factor * random.uniform(0.95, 1.05)
        
        # Calculate efficiency
        theoretical_max = self.max_power * (irradiance / 1000)
        efficiency = (total_power / theoretical_max * 100) if theoretical_max > 0 else 0
        
        return (total_power, mppt1_voltage, mppt1_current, mppt2_voltage, 
                mppt2_current, min(efficiency, 22))  # Cap efficiency at realistic max

# Battery Storage Simulation Component
class BatteryStorageSimulation:
    def __init__(self, capacity_kwh=40.8, max_power_kw=15, initial_soc=80):
        self.capacity_kwh = capacity_kwh
        self.max_power_kw = max_power_kw
        self.soc = initial_soc  # State of charge percentage
        self.temperature = 25
        self.cycles = 0
        self.health = 100
        self.nominal_voltage = 51.2  # LiFePO4 nominal voltage
        
    def simulate_charge_discharge(self, power_command, dt_hours=1):
        """Simulate battery charge/discharge with realistic constraints"""
        # Power limits based on SOC and temperature
        max_charge_power = self.max_power_kw
        max_discharge_power = self.max_power_kw
        
        # Reduce power at extreme SOC levels
        if self.soc > 95:
            max_charge_power *= (100 - self.soc) / 5
        if self.soc < 10:
            max_discharge_power *= self.soc / 10
        
        # Temperature derating
        temp_factor = 1.0
        if self.temperature > 40:
            temp_factor = max(0.8, 1 - (self.temperature - 40) / 100)
        elif self.temperature < 0:
            temp_factor = max(0.5, 1 + self.temperature / 100)
        
        max_charge_power *= temp_factor
        max_discharge_power *= temp_factor
        
        # Limit power command
        if power_command > 0:  # Charging
            actual_power = min(power_command, max_charge_power)
        else:  # Discharging
            actual_power = max(power_command, -max_discharge_power)
        
        # Update SOC based on energy transfer
        energy_kwh = actual_power * dt_hours
        soc_change = (energy_kwh / self.capacity_kwh) * 100
        
        # Round-trip efficiency
        efficiency = 0.95 if actual_power > 0 else 1/0.95
        self.soc += soc_change * efficiency
        self.soc = max(0, min(100, self.soc))
        
        # Update temperature (simplified thermal model)
        heat_generation = abs(actual_power) * (1 - efficiency) * 0.1
        self.temperature += heat_generation * dt_hours - 0.5  # Cooling
        self.temperature = max(15, min(50, self.temperature))
        
        # Update cycles and health
        cycle_increment = abs(soc_change) / 200  # Full cycle = 100% SOC change
        self.cycles += cycle_increment
        self.health = max(70, 100 - self.cycles / 100)  # Gradual degradation
        
        # Calculate electrical parameters
        voltage = self.nominal_voltage * (0.95 + 0.1 * self.soc / 100)
        current = actual_power * 1000 / voltage if voltage > 0 else 0
        
        return actual_power, voltage, current

print("Component simulations created successfully!")
print("Solar Array and Battery Storage classes defined")