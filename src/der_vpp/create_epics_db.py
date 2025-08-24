# Create EPICS Database and Integration Framework
import os

def create_epics_database_files():
    """Create EPICS database (.db) files for all IOCs"""
    
    # Power Router IOC Database
    power_router_db = """
# Power Router IOC Database File
# DG Matrix Power Router for DER VPP at 103 Beach Rd, Yorktown, VA

record(ai, "$(P)PR:SOLAR:POWER") {
    field(DESC, "Solar DC Input Power")
    field(EGU, "kW")
    field(PREC, "1")
    field(HIHI, "30")
    field(HIGH, "25")
    field(LOW, "0")
    field(LOLO, "0")
    field(HHSV, "MAJOR")
    field(HSV, "MINOR")
    field(LSV, "NO_ALARM")
    field(LLSV, "NO_ALARM")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_SOLAR_POWER")
}

record(ai, "$(P)PR:GRID:POWER") {
    field(DESC, "Grid AC Power Import/Export")
    field(EGU, "kW")
    field(PREC, "1")
    field(HIHI, "50")
    field(HIGH, "40")
    field(LOW, "-40")
    field(LOLO, "-50")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_GRID_POWER")
}

record(ai, "$(P)PR:BATTERY:SOC") {
    field(DESC, "Battery State of Charge")
    field(EGU, "%")
    field(PREC, "1")
    field(HIHI, "100")
    field(HIGH, "95")
    field(LOW, "20")
    field(LOLO, "10")
    field(HHSV, "NO_ALARM")
    field(HSV, "MINOR")
    field(LSV, "MINOR")
    field(LLSV, "MAJOR")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_BATTERY_SOC")
}

record(ai, "$(P)PR:BATTERY:POWER") {
    field(DESC, "Battery Charge/Discharge Power")
    field(EGU, "kW")
    field(PREC, "1")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_BATTERY_POWER")
}

record(ai, "$(P)PR:LOAD:POWER") {
    field(DESC, "Building Load Power")
    field(EGU, "kW")
    field(PREC, "1")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_LOAD_POWER")
}

record(ai, "$(P)PR:EFFICIENCY") {
    field(DESC, "Power Router Efficiency")
    field(EGU, "%")
    field(PREC, "1")
    field(LOW, "90")
    field(LOLO, "85")
    field(LSV, "MINOR")
    field(LLSV, "MAJOR")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_EFFICIENCY")
}

record(mbbi, "$(P)PR:STATUS") {
    field(DESC, "Operating Mode Status")
    field(ZRVL, "0")
    field(ONVL, "1")
    field(TWVL, "2")
    field(ZRST, "Grid-Tied")
    field(ONST, "Islanded")
    field(TWST, "Backup")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_STATUS")
}

record(ai, "$(P)PR:TEMP") {
    field(DESC, "Internal Temperature")
    field(EGU, "°C")
    field(PREC, "1")
    field(HIGH, "60")
    field(HIHI, "70")
    field(HSV, "MINOR")
    field(HHSV, "MAJOR")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)PR_TEMP")
}
"""

    # Solar Array IOC Database
    solar_array_db = """
# Solar Array IOC Database File  
# 60x 410W Bifacial Solar Panels on Ground Mount

record(ai, "$(P)SA:TOTAL_POWER") {
    field(DESC, "Total Array Power Output")
    field(EGU, "kW")
    field(PREC, "1")
    field(HIHI, "30")
    field(HIGH, "25")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)SA_TOTAL_POWER")
}

record(ai, "$(P)SA:IRRADIANCE") {
    field(DESC, "Solar Irradiance")
    field(EGU, "W/m²")
    field(PREC, "0")
    field(HIHI, "1200")
    field(HIGH, "1000")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)SA_IRRADIANCE")
}

record(ai, "$(P)SA:TEMP") {
    field(DESC, "Panel Temperature")
    field(EGU, "°C")
    field(PREC, "1")
    field(HIGH, "70")
    field(HIHI, "80")
    field(HSV, "MINOR")
    field(HHSV, "MAJOR")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)SA_TEMP")
}

record(ai, "$(P)SA:MPPT1:VOLTAGE") {
    field(DESC, "MPPT1 DC Voltage")
    field(EGU, "V")
    field(PREC, "1")
    field(LOW, "300")
    field(HIGH, "500")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)SA_MPPT1_VOLTAGE")
}

record(ai, "$(P)SA:MPPT1:CURRENT") {
    field(DESC, "MPPT1 DC Current")
    field(EGU, "A")
    field(PREC, "1")
    field(HIGH, "30")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)SA_MPPT1_CURRENT")
}

record(ai, "$(P)SA:EFFICIENCY") {
    field(DESC, "Array Efficiency")
    field(EGU, "%")
    field(PREC, "1")
    field(LOW, "15")
    field(LOLO, "10")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)SA_EFFICIENCY")
}

record(ai, "$(P)SA:BIFACIAL_GAIN") {
    field(DESC, "Bifacial Gain Percentage")
    field(EGU, "%")
    field(PREC, "1")
    field(SCAN, "5 second")
    field(INP, "@asyn($(PORT),0,1)SA_BIFACIAL_GAIN")
}
"""

    # Battery Storage IOC Database
    battery_storage_db = """
# Battery Storage IOC Database File
# 3x FranklinWH aPower X Units (40.8 kWh total)

record(ai, "$(P)BS:SOC") {
    field(DESC, "State of Charge")
    field(EGU, "%")
    field(PREC, "1")
    field(HIHI, "100")
    field(HIGH, "95")
    field(LOW, "20")
    field(LOLO, "10")
    field(HHSV, "NO_ALARM")
    field(HSV, "MINOR")
    field(LSV, "MINOR")
    field(LLSV, "MAJOR")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)BS_SOC")
}

record(ai, "$(P)BS:VOLTAGE") {
    field(DESC, "Battery Voltage")
    field(EGU, "V")
    field(PREC, "1")
    field(LOW, "45")
    field(HIGH, "58")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)BS_VOLTAGE")
}

record(ai, "$(P)BS:CURRENT") {
    field(DESC, "Battery Current")
    field(EGU, "A")
    field(PREC, "1")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)BS_CURRENT")
}

record(ai, "$(P)BS:POWER") {
    field(DESC, "Charge/Discharge Power")
    field(EGU, "kW")
    field(PREC, "1")
    field(HIHI, "20")
    field(HIGH, "15")
    field(LOW, "-15")
    field(LOLO, "-20")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)BS_POWER")
}

record(ai, "$(P)BS:TEMP") {
    field(DESC, "Battery Temperature")
    field(EGU, "°C")
    field(PREC, "1")
    field(HIGH, "45")
    field(HIHI, "50")
    field(LOW, "5")
    field(LOLO, "0")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)BS_TEMP")
}

record(ai, "$(P)BS:HEALTH") {
    field(DESC, "Battery Health")
    field(EGU, "%")
    field(PREC, "1")
    field(LOW, "80")
    field(LOLO, "70")
    field(LSV, "MINOR")
    field(LLSV, "MAJOR")
    field(SCAN, "10 second")
    field(INP, "@asyn($(PORT),0,1)BS_HEALTH")
}

record(ai, "$(P)BS:CYCLES") {
    field(DESC, "Charge Cycle Count")
    field(PREC, "0")
    field(SCAN, "10 second")
    field(INP, "@asyn($(PORT),0,1)BS_CYCLES")
}
"""

    # VPP Controller IOC Database  
    vpp_controller_db = """
# VPP Controller IOC Database File
# Virtual Power Plant Control and Optimization

record(ai, "$(P)VPP:PRICE_SIGNAL") {
    field(DESC, "Real-time Energy Price")
    field(EGU, "$/kWh")
    field(PREC, "3")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)VPP_PRICE_SIGNAL")
}

record(ai, "$(P)VPP:DISPATCH_SIGNAL") {
    field(DESC, "Grid Dispatch Command")
    field(EGU, "kW")
    field(PREC, "1")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)VPP_DISPATCH_SIGNAL")
}

record(ai, "$(P)VPP:FORECAST_LOAD") {
    field(DESC, "Load Forecast")
    field(EGU, "kW")
    field(PREC, "1")
    field(SCAN, "5 second")
    field(INP, "@asyn($(PORT),0,1)VPP_FORECAST_LOAD")
}

record(ai, "$(P)VPP:FORECAST_SOLAR") {
    field(DESC, "Solar Forecast")
    field(EGU, "kW")
    field(PREC, "1")
    field(SCAN, "5 second")
    field(INP, "@asyn($(PORT),0,1)VPP_FORECAST_SOLAR")
}

record(ai, "$(P)VPP:REVENUE") {
    field(DESC, "Revenue Accumulator")
    field(EGU, "$")
    field(PREC, "2")
    field(SCAN, "10 second")
    field(INP, "@asyn($(PORT),0,1)VPP_REVENUE")
}

record(ai, "$(P)VPP:CARBON_OFFSET") {
    field(DESC, "CO2 Offset")
    field(EGU, "kg")
    field(PREC, "1")
    field(SCAN, "10 second")
    field(INP, "@asyn($(PORT),0,1)VPP_CARBON_OFFSET")
}

record(bo, "$(P)VPP:GRID_SERVICES") {
    field(DESC, "Grid Services Active")
    field(ZNAM, "Disabled")
    field(ONAM, "Enabled")
    field(SCAN, "1 second")
    field(OUT, "@asyn($(PORT),0,1)VPP_GRID_SERVICES")
}

record(bi, "$(P)VPP:DEMAND_RESPONSE") {
    field(DESC, "Demand Response Mode")
    field(ZNAM, "Normal")
    field(ONAM, "DR Active")
    field(SCAN, "1 second")
    field(INP, "@asyn($(PORT),0,1)VPP_DEMAND_RESPONSE")
}
"""

    # Save all database files
    with open("power_router.db", "w") as f:
        f.write(power_router_db)
    
    with open("solar_array.db", "w") as f:
        f.write(solar_array_db)
        
    with open("battery_storage.db", "w") as f:
        f.write(battery_storage_db)
        
    with open("vpp_controller.db", "w") as f:
        f.write(vpp_controller_db)

    print("EPICS Database files created:")
    print("- power_router.db")
    print("- solar_array.db") 
    print("- battery_storage.db")
    print("- vpp_controller.db")

# Create EPICS IOC startup script
def create_ioc_startup_script():
    """Create EPICS IOC startup script (st.cmd)"""
    
    startup_script = """#!/usr/bin/env epics-base/bin/linux-x86_64/softIoc

# EPICS IOC Startup Script for DER VPP System
# 103 Beach Rd, Yorktown, VA 23692

# Set environment variables
epicsEnvSet("IOC", "DER_VPP")
epicsEnvSet("TOP", "/opt/epics/der_vpp")
epicsEnvSet("EPICS_CA_SERVER_PORT", "5064")
epicsEnvSet("EPICS_CA_REPEATER_PORT", "5065")

# Database definitions
cd "${TOP}"

# Load database files with macro substitutions
dbLoadRecords("db/power_router.db", "P=DER:,PORT=L0")
dbLoadRecords("db/solar_array.db", "P=DER:,PORT=L1") 
dbLoadRecords("db/battery_storage.db", "P=DER:,PORT=L2")
dbLoadRecords("db/vpp_controller.db", "P=DER:,PORT=L3")

# Configure asyn drivers for communication
drvAsynIPPortConfigure("L0", "192.168.1.100:502", 0, 0, 0)  # Power Router
drvAsynIPPortConfigure("L1", "192.168.1.101:502", 0, 0, 0)  # Solar Array
drvAsynIPPortConfigure("L2", "192.168.1.102:502", 0, 0, 0)  # Battery Storage  
drvAsynIPPortConfigure("L3", "192.168.1.103:502", 0, 0, 0)  # VPP Controller

# Modbus configuration for smart breaker panels
modbusInterposeConfig("BP_INTERPOSE", 0, 5000, 0)
drvModbusAsynConfigure("BP_AI_1", "L4", 0, 4, 0, 20, dataType=asynInt16, 100, "Schneider")
drvModbusAsynConfigure("BP_BI_1", "L4", 0, 1, 0, 24, dataType=asynUInt32Digital, 100, "Schneider")

# RS485 Modbus for breaker panel
drvAsynSerialPortConfigure("L4", "/dev/ttyUSB0", 0, 0, 0)
asynSetOption("L4", 0, "baud", "9600")
asynSetOption("L4", 0, "bits", "8") 
asynSetOption("L4", 0, "parity", "none")
asynSetOption("L4", 0, "stop", "1")
asynSetOption("L4", 0, "clocal", "Y")
asynSetOption("L4", 0, "crtscts", "N")

# Load Python simulation driver
system("python3 ${TOP}/scripts/simulation_driver.py &")

# Initialize IOC
iocInit()

# Start Channel Access server
caRepeater &

# Autosave configuration
set_requestfile_path("${TOP}/autosave")
set_savefile_path("${TOP}/autosave/save")
save_restoreSet_status_prefix("DER:")
save_restoreSet_IncompleteSetsOk(1)
save_restoreSet_DatedBackupFiles(1)

create_monitor_set("auto_positions.req", 5, "P=DER:")
create_monitor_set("auto_settings.req", 30, "P=DER:")

# Status and monitoring
epicsThreadSleep(2)
dbl > "${TOP}/pv_list.txt"

# Print startup message
echo ""
echo "=========================================="
echo "EPICS DER VPP IOC Started Successfully"
echo "Location: 103 Beach Rd, Yorktown, VA"
echo "System: 24.6kW Solar + 40.8kWh Battery"
echo "PV Prefix: DER:"
echo "CA Server Port: 5064"
echo "=========================================="
echo ""

# Keep IOC running
iocsh()
"""

    with open("st.cmd", "w") as f:
        f.write(startup_script)
    
    print("IOC startup script created: st.cmd")

# Create Python simulation driver that interfaces with EPICS
def create_simulation_driver():
    """Create Python driver that connects simulations to EPICS"""
    
    driver_code = '''#!/usr/bin/env python3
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
'''

    with open("simulation_driver.py", "w") as f:
        f.write(driver_code)
        
    print("Python simulation driver created: simulation_driver.py")

# Execute all functions to create EPICS framework
create_epics_database_files()
print()
create_ioc_startup_script()
print()
create_simulation_driver()

print("\n" + "="*60)
print("EPICS Integration Framework Created Successfully!")
print("="*60)
print("\nFiles generated:")
print("1. Database files (.db):")
print("   - power_router.db")
print("   - solar_array.db")
print("   - battery_storage.db")
print("   - vpp_controller.db")
print("\n2. IOC startup script:")
print("   - st.cmd")
print("\n3. Python simulation driver:")
print("   - simulation_driver.py")

print("\nDeployment Instructions:")
print("1. Copy files to EPICS IOC directory (/opt/epics/der_vpp)")
print("2. Configure network interfaces and device addresses")
print("3. Install required Python packages (epics, numpy, pandas)")
print("4. Run: chmod +x st.cmd && ./st.cmd")
print("5. Monitor PVs with: caget DER:PR:SOLAR:POWER")
print("6. Use CSS/BOY or Phoebus for operator interfaces")

print("\nEPICS Channel Access Commands:")
print("- caget DER:SA:TOTAL_POWER    # Read solar power")
print("- camonitor DER:BS:SOC        # Monitor battery SOC")
print("- caput DER:VPP:GRID_SERVICES 1  # Enable grid services")
print("- caget DER:VPP:REVENUE       # Check revenue")