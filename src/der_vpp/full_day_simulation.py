# Create and run a comprehensive 24-hour simulation
def run_full_day_simulation():
    """Run a complete 24-hour simulation of the EPICS DER VPP system"""
    
    # Initialize the integrated system
    epics_system = EPICSSystemSimulation()
    
    # Simulation parameters
    hours = list(range(24))
    weather_conditions = ["clear"] * 8 + ["partly_cloudy"] * 4 + ["clear"] * 8 + ["partly_cloudy"] * 4
    weather_factors = {"clear": 1.0, "partly_cloudy": 0.8, "cloudy": 0.4, "overcast": 0.2}
    
    # Storage for results
    simulation_results = []
    pv_history = []
    
    print("Starting 24-Hour EPICS DER VPP Simulation")
    print("=" * 50)
    
    for hour in hours:
        weather = weather_conditions[hour]
        weather_factor = weather_factors[weather]
        ambient_temp = 25 + 10 * math.sin(math.radians((hour - 6) * 15)) + random.uniform(-2, 2)
        
        # Run simulation timestep
        current_pvs = epics_system.simulate_timestep(hour, weather_factor, ambient_temp)
        
        # Store results
        simulation_results.append({
            'hour': hour,
            'weather': weather,
            'ambient_temp': ambient_temp,
            'solar_power': current_pvs["SA:TOTAL_POWER"],
            'load_power': current_pvs["PR:LOAD:POWER"],
            'battery_power': current_pvs["PR:BATTERY:POWER"],
            'battery_soc': current_pvs["BS:SOC"],
            'grid_power': current_pvs["PR:GRID:POWER"],
            'efficiency': current_pvs["PR:EFFICIENCY"],
            'price': current_pvs["VPP:PRICE_SIGNAL"],
            'revenue': current_pvs["VPP:REVENUE"],
            'carbon_offset': current_pvs["VPP:CARBON_OFFSET"]
        })
        
        # Store key PVs for detailed analysis
        pv_snapshot = {
            'hour': hour,
            **{k: v for k, v in current_pvs.items() if not isinstance(v, list)}
        }
        pv_history.append(pv_snapshot)
        
        # Print hourly summary
        print(f"Hour {hour:2d}: Solar={current_pvs['SA:TOTAL_POWER']:5.1f}kW, "
              f"Load={current_pvs['PR:LOAD:POWER']:5.1f}kW, "
              f"Batt={current_pvs['BS:SOC']:5.1f}%, "
              f"Grid={current_pvs['PR:GRID:POWER']:+6.1f}kW, "
              f"Price=${current_pvs['VPP:PRICE_SIGNAL']:5.3f}/kWh")
    
    # Convert to DataFrames
    results_df = pd.DataFrame(simulation_results)
    pv_df = pd.DataFrame(pv_history)
    
    # Save results
    results_df.to_csv("epics_der_vpp_24h_simulation.csv", index=False)
    pv_df.to_csv("epics_pv_database_24h.csv", index=False)
    
    print("\n" + "=" * 50)
    print("Simulation Complete!")
    print(f"Total Energy Generated: {results_df['solar_power'].sum():.1f} kWh")
    print(f"Total Energy Consumed: {results_df['load_power'].sum():.1f} kWh")
    print(f"Net Grid Energy: {results_df['grid_power'].sum():+.1f} kWh")
    print(f"Final Battery SOC: {results_df['battery_soc'].iloc[-1]:.1f}%")
    print(f"Total Revenue: ${results_df['revenue'].iloc[-1]:.2f}")
    print(f"Carbon Offset: {results_df['carbon_offset'].iloc[-1]:.1f} kg CO2")
    
    return results_df, pv_df, epics_system

# Run the simulation
results_df, pv_df, system = run_full_day_simulation()

# Display sample of key EPICS PVs at different times
print("\n" + "=" * 60)
print("EPICS Process Variables at Key Times of Day")
print("=" * 60)

key_times = [0, 6, 12, 18, 23]  # Midnight, dawn, noon, evening, night
key_pvs = [
    "SA:TOTAL_POWER", "SA:IRRADIANCE", "SA:TEMP",
    "BS:SOC", "BS:POWER", "BS:TEMP", 
    "PR:GRID:POWER", "PR:EFFICIENCY",
    "BP:MAIN:VOLTAGE_L1", "BP:MAIN:CURRENT",
    "VPP:PRICE_SIGNAL", "VPP:REVENUE"
]

for time_hour in key_times:
    print(f"\nHour {time_hour:2d}:00 - EPICS PV Snapshot:")
    print("-" * 40)
    pv_data = pv_df[pv_df['hour'] == time_hour].iloc[0]
    for pv in key_pvs:
        value = pv_data[pv]
        if isinstance(value, float):
            if "PRICE" in pv or "REVENUE" in pv:
                print(f"  {pv:20s}: ${value:8.3f}")
            elif "TEMP" in pv:
                print(f"  {pv:20s}: {value:8.1f}°C")
            elif "VOLTAGE" in pv:
                print(f"  {pv:20s}: {value:8.1f}V")
            elif "CURRENT" in pv:
                print(f"  {pv:20s}: {value:8.1f}A")
            elif "POWER" in pv:
                print(f"  {pv:20s}: {value:8.1f}kW")
            elif "SOC" in pv or "EFFICIENCY" in pv:
                print(f"  {pv:20s}: {value:8.1f}%")
            else:
                print(f"  {pv:20s}: {value:8.1f}")

print("\nFiles generated:")
print("- epics_der_vpp_24h_simulation.csv")
print("- epics_pv_database_24h.csv")