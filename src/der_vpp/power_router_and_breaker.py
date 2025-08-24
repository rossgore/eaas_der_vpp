# Power Router Simulation Component
class PowerRouterSimulation:
    def __init__(self, max_capacity_kw=200, efficiency=0.98):
        self.max_capacity_kw = max_capacity_kw
        self.base_efficiency = efficiency
        self.temperature = 35
        self.status = 0  # 0=Grid-tied, 1=Island, 2=Backup
        self.fault_status = 0
        
    def route_power(self, solar_power, battery_power, load_power, grid_limit=None):
        """Route power between sources and loads with efficiency losses"""
        
        # Calculate power flow priorities
        available_solar = max(0, solar_power)
        available_battery = battery_power  # Can be positive (discharge) or negative (charge)
        required_load = max(0, load_power)
        
        # Power routing logic
        # 1. Solar first serves load
        solar_to_load = min(available_solar, required_load)
        excess_solar = available_solar - solar_to_load
        remaining_load = required_load - solar_to_load
        
        # 2. Battery serves remaining load or absorbs excess solar
        if remaining_load > 0:  # Battery discharges to serve load
            battery_to_load = min(available_battery, remaining_load) if available_battery > 0 else 0
            remaining_load -= battery_to_load
            grid_power = remaining_load  # Import from grid
            solar_to_battery = 0
        else:  # Excess solar can charge battery
            solar_to_battery = min(excess_solar, -available_battery) if available_battery < 0 else 0
            excess_after_battery = excess_solar - solar_to_battery
            grid_power = -excess_after_battery  # Export to grid
            battery_to_load = 0
        
        # Apply grid limits if specified
        if grid_limit is not None:
            grid_power = max(-grid_limit, min(grid_limit, grid_power))
        
        # Calculate efficiency losses
        total_throughput = abs(solar_to_load) + abs(battery_to_load) + abs(solar_to_battery)
        efficiency = self.base_efficiency - (total_throughput / self.max_capacity_kw) * 0.02
        efficiency = max(0.9, efficiency)
        
        # Temperature effects on efficiency
        if self.temperature > 40:
            efficiency *= (1 - (self.temperature - 40) / 200)
        
        # Update temperature based on losses
        power_loss = total_throughput * (1 - efficiency)
        self.temperature += power_loss * 0.1 - 1  # Cooling
        self.temperature = max(25, min(60, self.temperature))
        
        return {
            'solar_power': available_solar,
            'battery_power': battery_power,
            'load_power': required_load,
            'grid_power': grid_power,
            'efficiency': efficiency * 100,
            'temperature': self.temperature,
            'status': self.status,
            'fault_status': self.fault_status
        }

# Breaker Panel Simulation Component
class BreakerPanelSimulation:
    def __init__(self):
        self.voltage_l1 = 120
        self.voltage_l2 = 120
        self.frequency = 60
        self.main_current = 0
        self.power_factor = 0.95
        self.thd = 1.5
        self.ground_fault_status = False
        
        # Circuit breaker status (1=closed, 0=open)
        self.breaker_status = [1] * 24  # 24 circuit breakers
        self.circuit_powers = [0.0] * 24  # Power per circuit in kW
        
        # Define typical home circuits with base loads
        self.circuit_names = [
            "Main Bedroom", "Kitchen Outlets", "Living Room", "HVAC Unit",
            "Water Heater", "Washer/Dryer", "Garage", "Outdoor Lighting",
            "Basement", "Guest Bedroom", "Office", "Kitchen Appliances",
            "Bathroom 1", "Bathroom 2", "Dining Room", "EV Charger",
            "Solar Inverter", "Battery Inverter", "Pool Pump", "Workshop",
            "Spare 1", "Spare 2", "Spare 3", "Spare 4"
        ]
        
    def simulate_load_distribution(self, total_load_kw, time_hour):
        """Distribute total load across individual circuits based on time of day"""
        
        # Time-of-day load profiles for different circuit types
        profiles = {
            'hvac': self._get_hvac_profile(time_hour),
            'kitchen': self._get_kitchen_profile(time_hour),
            'bedroom': self._get_bedroom_profile(time_hour),
            'lighting': self._get_lighting_profile(time_hour),
            'appliance': self._get_appliance_profile(time_hour),
            'ev': self._get_ev_profile(time_hour)
        }
        
        # Base load distribution percentages
        circuit_profiles = [
            ('bedroom', 0.08),      # Main Bedroom
            ('kitchen', 0.15),      # Kitchen Outlets  
            ('lighting', 0.12),     # Living Room
            ('hvac', 0.35),         # HVAC Unit
            ('appliance', 0.08),    # Water Heater
            ('appliance', 0.06),    # Washer/Dryer
            ('lighting', 0.03),     # Garage
            ('lighting', 0.02),     # Outdoor Lighting
            ('lighting', 0.04),     # Basement
            ('bedroom', 0.05),      # Guest Bedroom
            ('lighting', 0.03),     # Office
            ('kitchen', 0.12),      # Kitchen Appliances
            ('lighting', 0.02),     # Bathroom 1
            ('lighting', 0.02),     # Bathroom 2
            ('lighting', 0.04),     # Dining Room
            ('ev', 0.0),            # EV Charger (separate control)
            ('appliance', 0.0),     # Solar Inverter (generation)
            ('appliance', 0.0),     # Battery Inverter (storage)
            ('appliance', 0.03),    # Pool Pump
            ('appliance', 0.02),    # Workshop
            ('lighting', 0.0),      # Spare circuits
            ('lighting', 0.0),
            ('lighting', 0.0), 
            ('lighting', 0.0)
        ]
        
        # Calculate individual circuit loads
        for i, (profile_type, base_percentage) in enumerate(circuit_profiles):
            if self.breaker_status[i]:  # Only if breaker is closed
                profile_factor = profiles[profile_type]
                base_load = total_load_kw * base_percentage
                self.circuit_powers[i] = base_load * profile_factor * random.uniform(0.8, 1.2)
            else:
                self.circuit_powers[i] = 0
        
        # Calculate electrical parameters
        total_current = sum(self.circuit_powers) * 1000 / 240  # Assume 240V distribution
        self.main_current = total_current
        
        # Voltage variations
        voltage_drop = total_current * 0.01  # Simple voltage drop model
        self.voltage_l1 = 120 - voltage_drop/2 + random.uniform(-0.5, 0.5)
        self.voltage_l2 = 120 - voltage_drop/2 + random.uniform(-0.5, 0.5)
        
        # Power quality
        self.frequency = 60 + random.uniform(-0.02, 0.02)
        self.power_factor = 0.95 - (total_current / 200) * 0.1  # PF degrades with load
        self.thd = 1.5 + (total_current / 200) * 2  # THD increases with load
        
        # Ground fault simulation (very rare)
        self.ground_fault_status = random.random() < 0.0001
        
        return {
            'voltage_l1': self.voltage_l1,
            'voltage_l2': self.voltage_l2,
            'main_current': self.main_current,
            'total_power': sum(self.circuit_powers),
            'frequency': self.frequency,
            'power_factor': self.power_factor,
            'thd': self.thd,
            'ground_fault': self.ground_fault_status,
            'breaker_status': self.breaker_status,
            'circuit_powers': self.circuit_powers
        }
    
    def _get_hvac_profile(self, hour):
        """HVAC load profile - higher during temperature extremes"""
        base_profile = [0.6, 0.5, 0.4, 0.4, 0.5, 0.7, 0.8, 0.9, 
                       1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,
                       1.0, 1.0, 0.9, 0.8, 0.7, 0.7, 0.6, 0.6]
        return base_profile[int(hour) % 24]
    
    def _get_kitchen_profile(self, hour):
        """Kitchen load profile - peaks during meal times"""
        base_profile = [0.1, 0.1, 0.1, 0.1, 0.2, 0.4, 0.8, 1.0,
                       0.6, 0.4, 0.3, 0.5, 0.8, 0.6, 0.4, 0.3,
                       0.4, 0.8, 1.0, 0.8, 0.5, 0.3, 0.2, 0.1]
        return base_profile[int(hour) % 24]
    
    def _get_bedroom_profile(self, hour):
        """Bedroom load profile - higher at night"""
        base_profile = [0.8, 0.9, 1.0, 1.0, 0.9, 0.7, 0.5, 0.3,
                       0.2, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1,
                       0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.8]
        return base_profile[int(hour) % 24]
    
    def _get_lighting_profile(self, hour):
        """Lighting load profile - peaks in evening"""
        base_profile = [0.2, 0.1, 0.1, 0.1, 0.1, 0.3, 0.6, 0.8,
                       0.5, 0.3, 0.2, 0.2, 0.2, 0.2, 0.3, 0.4,
                       0.6, 0.8, 1.0, 1.0, 0.9, 0.7, 0.5, 0.3]
        return base_profile[int(hour) % 24]
    
    def _get_appliance_profile(self, hour):
        """General appliance profile - moderate variation"""
        base_profile = [0.5, 0.4, 0.4, 0.4, 0.5, 0.6, 0.7, 0.8,
                       0.8, 0.7, 0.6, 0.7, 0.8, 0.8, 0.7, 0.7,
                       0.8, 0.9, 1.0, 1.0, 0.9, 0.8, 0.7, 0.6]
        return base_profile[int(hour) % 24]
    
    def _get_ev_profile(self, hour):
        """EV charging profile - typically evening/night"""
        base_profile = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                       0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                       0.0, 0.0, 0.5, 1.0, 1.0, 1.0, 0.5, 0.0]
        return base_profile[int(hour) % 24]

print("Power Router and Breaker Panel simulations created!")
print("Continuing with VPP Controller simulation...")