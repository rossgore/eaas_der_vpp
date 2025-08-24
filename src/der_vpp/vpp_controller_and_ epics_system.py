# VPP Controller Simulation Component
class VPPControllerSimulation:
    def __init__(self):
        self.price_signal = 0.12  # $/kWh
        self.dispatch_signal = 0  # kW (positive = export, negative = import)
        self.demand_response_active = False
        self.grid_services_active = True
        self.revenue_accumulator = 0
        self.carbon_offset_kg = 0
        self.optimization_mode = "economic"  # "economic", "environmental", "resilience"
        
    def get_market_price(self, hour, day_type="weekday"):
        """Simulate time-of-use electricity pricing"""
        # Virginia typical TOU rates (cents/kWh)
        if day_type == "weekday":
            if 6 <= hour < 10 or 17 <= hour < 20:  # Peak hours
                base_price = 22
            elif 10 <= hour < 17:  # Mid-peak hours  
                base_price = 16
            else:  # Off-peak hours
                base_price = 8
        else:  # Weekend
            if 12 <= hour < 20:  # Weekend peak
                base_price = 14
            else:  # Weekend off-peak
                base_price = 9
        
        # Add market volatility
        volatility = random.uniform(0.9, 1.15)
        market_price = base_price * volatility / 100  # Convert to $/kWh
        
        return market_price
    
    def forecast_load(self, hour, season="summer"):
        """Generate load forecast based on historical patterns"""
        # Base load profile for summer
        summer_profile = [3.2, 2.8, 2.5, 2.3, 2.1, 2.8, 4.5, 6.8,
                         8.2, 9.5, 8.8, 9.2, 10.5, 11.8, 12.2, 13.5,
                         15.2, 16.8, 14.5, 11.2, 8.7, 6.5, 4.8, 3.8]
        
        winter_profile = [4.5, 4.0, 3.8, 3.5, 3.8, 4.5, 6.2, 8.5,
                         9.8, 10.5, 9.8, 10.2, 11.8, 13.2, 14.8, 16.2,
                         18.5, 20.2, 17.8, 14.5, 11.2, 8.8, 6.5, 5.2]
        
        profile = summer_profile if season == "summer" else winter_profile
        base_load = profile[int(hour) % 24]
        
        # Add forecast uncertainty
        uncertainty = random.uniform(0.95, 1.05)
        return base_load * uncertainty
    
    def forecast_solar(self, hour, weather="clear"):
        """Generate solar forecast based on weather and time"""
        # Clear sky solar profile
        clear_profile = [0, 0, 0, 0, 0, 1.2, 3.8, 7.2, 11.5, 15.8,
                        19.2, 21.5, 22.8, 21.2, 18.6, 14.3, 9.7, 4.8,
                        1.5, 0, 0, 0, 0, 0]
        
        weather_factors = {
            "clear": 1.0,
            "partly_cloudy": 0.8,
            "cloudy": 0.4,
            "overcast": 0.2,
            "rainy": 0.1
        }
        
        base_solar = clear_profile[int(hour) % 24]
        weather_factor = weather_factors.get(weather, 0.6)
        
        # Add forecast uncertainty
        uncertainty = random.uniform(0.9, 1.1)
        return base_solar * weather_factor * uncertainty
    
    def optimize_dispatch(self, solar_forecast, load_forecast, battery_soc, 
                         current_price, next_hour_price):
        """Optimize energy dispatch for economic benefit"""
        
        # Calculate expected net load
        net_load = load_forecast - solar_forecast
        
        # Battery dispatch optimization
        battery_dispatch = 0
        
        if self.optimization_mode == "economic":
            # Price arbitrage logic
            if current_price > next_hour_price * 1.1 and battery_soc > 30:
                # High price - discharge battery
                battery_dispatch = min(15, net_load * 0.5)  # Up to 50% of net load
            elif current_price < next_hour_price * 0.9 and battery_soc < 90:
                # Low price - charge battery from grid if needed
                if net_load < 0:  # Excess solar
                    battery_dispatch = -min(15, -net_load * 0.8)
                else:
                    battery_dispatch = -min(5, battery_soc < 50 and 5 or 0)
        
        elif self.optimization_mode == "resilience":
            # Keep battery charged for backup power
            if battery_soc < 80 and net_load < 0:
                battery_dispatch = -min(15, -net_load)
            elif battery_soc > 95:
                battery_dispatch = min(10, net_load * 0.3)
        
        # Grid services participation
        grid_services_revenue = 0
        if self.grid_services_active and random.random() < 0.1:
            # Occasional grid services call
            services_payment = random.uniform(0.05, 0.15)  # $/kWh
            grid_services_revenue = services_payment * abs(battery_dispatch)
        
        # Demand response
        dr_signal = 0
        if current_price > 0.20 and random.random() < 0.2:
            self.demand_response_active = True
            dr_signal = -2  # Reduce load by 2 kW
        else:
            self.demand_response_active = False
        
        return {
            'battery_dispatch': battery_dispatch,
            'dr_signal': dr_signal,
            'grid_services_revenue': grid_services_revenue
        }
    
    def update_economics(self, grid_power, price, dt_hours=1):
        """Update revenue and cost calculations"""
        energy_cost = grid_power * price * dt_hours
        
        if grid_power > 0:  # Importing
            self.revenue_accumulator -= energy_cost  # Cost
        else:  # Exporting
            self.revenue_accumulator += energy_cost * 0.8  # Revenue (reduced sell-back rate)
        
        # Carbon offset calculation (approximate)
        if grid_power < 0:  # Exporting clean energy
            carbon_avoided = abs(grid_power) * dt_hours * 0.4  # kg CO2 per kWh
            self.carbon_offset_kg += carbon_avoided

# Integrated EPICS System Simulation
class EPICSSystemSimulation:
    def __init__(self):
        # Initialize all component simulations
        self.solar_array = SolarArraySimulation()
        self.battery_storage = BatteryStorageSimulation()
        self.power_router = PowerRouterSimulation()
        self.breaker_panel = BreakerPanelSimulation()
        self.vpp_controller = VPPControllerSimulation()
        
        # EPICS Process Variables (PVs)
        self.pvs = {}
        self.initialize_pvs()
        
        # Simulation state
        self.current_time = datetime.now()
        self.simulation_running = True
        
    def initialize_pvs(self):
        """Initialize all EPICS Process Variables"""
        
        # Power Router IOC PVs
        pr_pvs = {
            "PR:SOLAR:POWER": 0.0,
            "PR:GRID:POWER": 0.0,
            "PR:BATTERY:SOC": 80.0,
            "PR:BATTERY:POWER": 0.0,
            "PR:LOAD:POWER": 0.0,
            "PR:EV:POWER": 0.0,
            "PR:GEN:POWER": 0.0,
            "PR:EFFICIENCY": 98.0,
            "PR:STATUS": 0,
            "PR:FAULT": 0,
            "PR:TEMP": 35.0
        }
        
        # Solar Array IOC PVs
        sa_pvs = {
            "SA:TOTAL_POWER": 0.0,
            "SA:PANEL_COUNT": 60,
            "SA:IRRADIANCE": 0.0,
            "SA:TEMP": 25.0,
            "SA:MPPT1:VOLTAGE": 0.0,
            "SA:MPPT1:CURRENT": 0.0,
            "SA:MPPT2:VOLTAGE": 0.0,
            "SA:MPPT2:CURRENT": 0.0,
            "SA:EFFICIENCY": 0.0,
            "SA:BIFACIAL_GAIN": 30.0
        }
        
        # Battery Storage IOC PVs
        bs_pvs = {
            "BS:SOC": 80.0,
            "BS:VOLTAGE": 51.2,
            "BS:CURRENT": 0.0,
            "BS:POWER": 0.0,
            "BS:TEMP": 25.0,
            "BS:CYCLES": 0.0,
            "BS:HEALTH": 100.0,
            "BS:CAPACITY": 40.8,
            "BS:TIME_REMAINING": 0.0,
            "BS:FAULT": 0
        }
        
        # Breaker Panel IOC PVs
        bp_pvs = {
            "BP:MAIN:VOLTAGE_L1": 120.0,
            "BP:MAIN:VOLTAGE_L2": 120.0,
            "BP:MAIN:CURRENT": 0.0,
            "BP:MAIN:POWER": 0.0,
            "BP:BREAKER:STATUS": [1] * 24,
            "BP:LOAD:POWER": [0.0] * 24,
            "BP:FREQUENCY": 60.0,
            "BP:PF": 0.95,
            "BP:THD": 1.5,
            "BP:GROUND_FAULT": 0
        }
        
        # VPP Controller IOC PVs
        vpp_pvs = {
            "VPP:DISPATCH_SIGNAL": 0.0,
            "VPP:PRICE_SIGNAL": 0.12,
            "VPP:FORECAST_LOAD": 0.0,
            "VPP:FORECAST_SOLAR": 0.0,
            "VPP:OPTIMIZATION": "economic",
            "VPP:REVENUE": 0.0,
            "VPP:CARBON_OFFSET": 0.0,
            "VPP:GRID_SERVICES": 1,
            "VPP:DEMAND_RESPONSE": 0,
            "VPP:ISLANDING": 0
        }
        
        # Combine all PVs
        self.pvs.update(pr_pvs)
        self.pvs.update(sa_pvs)
        self.pvs.update(bs_pvs)
        self.pvs.update(bp_pvs)
        self.pvs.update(vpp_pvs)
        
    def simulate_timestep(self, hour, weather_factor=1.0, ambient_temp=25):
        """Run one simulation timestep and update all PVs"""
        
        # 1. Solar Array Simulation
        irradiance = self.solar_array.simulate_irradiance(hour, weather_factor)
        panel_temp = self.solar_array.simulate_temperature(hour, ambient_temp, irradiance)
        
        solar_power, mppt1_v, mppt1_i, mppt2_v, mppt2_i, efficiency = \
            self.solar_array.calculate_power_output(irradiance, panel_temp)
        
        # 2. VPP Controller - Get forecasts and optimization
        price = self.vpp_controller.get_market_price(hour)
        load_forecast = self.vpp_controller.forecast_load(hour)
        solar_forecast = self.vpp_controller.forecast_solar(hour)
        
        next_hour_price = self.vpp_controller.get_market_price((hour + 1) % 24)
        optimization = self.vpp_controller.optimize_dispatch(
            solar_forecast, load_forecast, self.battery_storage.soc, 
            price, next_hour_price
        )
        
        # 3. Battery Storage Simulation
        battery_power_cmd = optimization['battery_dispatch']
        actual_battery_power, battery_voltage, battery_current = \
            self.battery_storage.simulate_charge_discharge(battery_power_cmd, 1.0)
        
        # 4. Load Simulation (from breaker panel)
        total_load = load_forecast + optimization['dr_signal']  # Apply DR
        breaker_data = self.breaker_panel.simulate_load_distribution(total_load, hour)
        
        # 5. Power Router - Route all power flows
        routing = self.power_router.route_power(
            solar_power, actual_battery_power, total_load
        )
        
        # 6. Update VPP economics
        self.vpp_controller.update_economics(routing['grid_power'], price, 1.0)
        
        # 7. Update all EPICS PVs
        self._update_all_pvs(
            solar_power, irradiance, panel_temp, mppt1_v, mppt1_i, mppt2_v, mppt2_i, efficiency,
            actual_battery_power, battery_voltage, battery_current,
            routing, breaker_data, price, optimization
        )
        
        return self.pvs.copy()  # Return current PV values
    
    def _update_all_pvs(self, solar_power, irradiance, panel_temp, mppt1_v, mppt1_i, 
                       mppt2_v, mppt2_i, efficiency, battery_power, battery_voltage, 
                       battery_current, routing, breaker_data, price, optimization):
        """Update all EPICS Process Variables with current values"""
        
        # Power Router PVs
        self.pvs["PR:SOLAR:POWER"] = solar_power
        self.pvs["PR:GRID:POWER"] = routing['grid_power']
        self.pvs["PR:BATTERY:SOC"] = self.battery_storage.soc
        self.pvs["PR:BATTERY:POWER"] = battery_power
        self.pvs["PR:LOAD:POWER"] = routing['load_power']
        self.pvs["PR:EFFICIENCY"] = routing['efficiency']
        self.pvs["PR:TEMP"] = routing['temperature']
        self.pvs["PR:STATUS"] = routing['status']
        
        # Solar Array PVs
        self.pvs["SA:TOTAL_POWER"] = solar_power
        self.pvs["SA:IRRADIANCE"] = irradiance
        self.pvs["SA:TEMP"] = panel_temp
        self.pvs["SA:MPPT1:VOLTAGE"] = mppt1_v
        self.pvs["SA:MPPT1:CURRENT"] = mppt1_i
        self.pvs["SA:MPPT2:VOLTAGE"] = mppt2_v
        self.pvs["SA:MPPT2:CURRENT"] = mppt2_i
        self.pvs["SA:EFFICIENCY"] = efficiency
        
        # Battery Storage PVs
        self.pvs["BS:SOC"] = self.battery_storage.soc
        self.pvs["BS:VOLTAGE"] = battery_voltage
        self.pvs["BS:CURRENT"] = battery_current
        self.pvs["BS:POWER"] = battery_power
        self.pvs["BS:TEMP"] = self.battery_storage.temperature
        self.pvs["BS:CYCLES"] = self.battery_storage.cycles
        self.pvs["BS:HEALTH"] = self.battery_storage.health
        
        # Breaker Panel PVs
        self.pvs["BP:MAIN:VOLTAGE_L1"] = breaker_data['voltage_l1']
        self.pvs["BP:MAIN:VOLTAGE_L2"] = breaker_data['voltage_l2']
        self.pvs["BP:MAIN:CURRENT"] = breaker_data['main_current']
        self.pvs["BP:MAIN:POWER"] = breaker_data['total_power']
        self.pvs["BP:FREQUENCY"] = breaker_data['frequency']
        self.pvs["BP:PF"] = breaker_data['power_factor']
        self.pvs["BP:THD"] = breaker_data['thd']
        self.pvs["BP:GROUND_FAULT"] = int(breaker_data['ground_fault'])
        
        # VPP Controller PVs
        self.pvs["VPP:PRICE_SIGNAL"] = price
        self.pvs["VPP:REVENUE"] = self.vpp_controller.revenue_accumulator
        self.pvs["VPP:CARBON_OFFSET"] = self.vpp_controller.carbon_offset_kg
        self.pvs["VPP:DEMAND_RESPONSE"] = int(self.vpp_controller.demand_response_active)

print("VPP Controller and Integrated EPICS System created!")
print("All component simulations are now ready for integration.")