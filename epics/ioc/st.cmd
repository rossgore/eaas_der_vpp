#!/usr/bin/env epics-base/bin/linux-x86_64/softIoc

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
