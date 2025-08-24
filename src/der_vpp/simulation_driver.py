#!/usr/bin/env python3
"""
EPICS DER VPP Simulation Driver
Connects Python component simulations to EPICS IOCs via Channel Access
"""

import time
import threading
from epics import PV, caput, caget
import numpy as np
from datetime import datetime, timedelta
import logging

# Import our simulation classes (would be in separate modules in real deployment)
from der_vpp_simulations import EPICSSystemSimulation

class EPICSSimulationDriver:
    """Driver that connects Python simulations to EPICS PVs"""

    def __init__(self, pv_prefix="DER:", update_interval=1.0):
        self.pv_prefix = pv_prefix
        self.update_interval = update_interval
        self.running = True

        # Initialize simulation system
        self.simulation = EPICSSystemSimulation()

        # Setup logging
        logging.basicConfig(level=logging.INFO, 
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)

        # EPICS PV connections
        self.pv_connections = {}
        self.setup_pv_connections()

        # Simulation state
        self.current_hour = datetime.now().hour
        self.weather_factor = 1.0
        self.ambient_temp = 25.0

    def setup_pv_connections(self):
        """Establish connections to all EPICS PVs"""

        pv_names = [
            # Power Router PVs
            "PR:SOLAR:POWER", "PR:GRID:POWER", "PR:BATTERY:SOC", 
            "PR:BATTERY:POWER", "PR:LOAD:POWER", "PR:EFFICIENCY", 
            "PR:STATUS", "PR:TEMP",

            # Solar Array PVs  
            "SA:TOTAL_POWER", "SA:IRRADIANCE", "SA:TEMP",
            "SA:MPPT1:VOLTAGE", "SA:MPPT1:CURRENT", 
            "SA:MPPT2:VOLTAGE", "SA:MPPT2:CURRENT", "SA:EFFICIENCY",

            # Battery Storage PVs
            "BS:SOC", "BS:VOLTAGE", "BS:CURRENT", "BS:POWER",
            "BS:TEMP", "BS:CYCLES", "BS:HEALTH",

            # VPP Controller PVs
            "VPP:PRICE_SIGNAL", "VPP:DISPATCH_SIGNAL", "VPP:FORECAST_LOAD",
            "VPP:FORECAST_SOLAR", "VPP:REVENUE", "VPP:CARBON_OFFSET",
            "VPP:GRID_SERVICES", "VPP:DEMAND_RESPONSE"
        ]

        for pv_name in pv_names:
            full_pv_name = self.pv_prefix + pv_name
            try:
                pv = PV(full_pv_name, auto_monitor=False)
                pv.wait_for_connection(timeout=5.0)
                if pv.connected:
                    self.pv_connections[pv_name] = pv
                    self.logger.info(f"Connected to {full_pv_name}")
                else:
                    self.logger.warning(f"Failed to connect to {full_pv_name}")
            except Exception as e:
                self.logger.error(f"Error connecting to {full_pv_name}: {e}")

    def update_pv(self, pv_name, value):
        """Update a single EPICS PV with new value"""
        if pv_name in self.pv_connections:
            try:
                self.pv_connections[pv_name].put(value, wait=False)
            except Exception as e:
                self.logger.error(f"Error updating {pv_name}: {e}")

    def run_simulation_loop(self):
        """Main simulation loop that updates EPICS PVs"""

        self.logger.info("Starting EPICS simulation loop...")

        while self.running:
            try:
                # Update simulation time
                current_time = datetime.now()
                self.current_hour = current_time.hour + current_time.minute / 60.0

                # Run simulation timestep
                pv_values = self.simulation.simulate_timestep(
                    self.current_hour, self.weather_factor, self.ambient_temp
                )

                # Update all EPICS PVs
                for pv_name, value in pv_values.items():
                    if not isinstance(value, list):  # Skip array PVs for now
                        self.update_pv(pv_name, value)

                # Log status every minute
                if current_time.second == 0:
                    self.logger.info(
                        f"Simulation update: Solar={pv_values['SA:TOTAL_POWER']:.1f}kW, "
                        f"Load={pv_values['PR:LOAD:POWER']:.1f}kW, "
                        f"Battery={pv_values['BS:SOC']:.1f}%, "
                        f"Grid={pv_values['PR:GRID:POWER']:+.1f}kW"
                    )

                # Sleep until next update
                time.sleep(self.update_interval)

            except KeyboardInterrupt:
                self.logger.info("Simulation stopped by user")
                self.running = False
                break
            except Exception as e:
                self.logger.error(f"Simulation error: {e}")
                time.sleep(5.0)  # Wait before retry

    def set_weather_conditions(self, weather_factor, ambient_temp):
        """Update weather conditions for simulation"""
        self.weather_factor = weather_factor
        self.ambient_temp = ambient_temp
        self.logger.info(f"Weather updated: factor={weather_factor}, temp={ambient_temp}°C")

    def shutdown(self):
        """Gracefully shutdown the simulation driver"""
        self.running = False
        self.logger.info("Simulation driver shutting down...")

# Main execution
if __name__ == "__main__":
    # Create and start simulation driver
    driver = EPICSSimulationDriver(pv_prefix="DER:", update_interval=1.0)

    try:
        # Start simulation in separate thread
        sim_thread = threading.Thread(target=driver.run_simulation_loop)
        sim_thread.daemon = True
        sim_thread.start()

        # Keep main thread alive and handle commands
        while True:
            try:
                time.sleep(1)
            except KeyboardInterrupt:
                driver.shutdown()
                break

    except Exception as e:
        print(f"Driver error: {e}")
        driver.shutdown()
