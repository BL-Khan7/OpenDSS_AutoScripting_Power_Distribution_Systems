import opendssdirect as dss
import os

# Change to dss directory
os.chdir(r'C:\Users\b_khan\OneDrive - Concordia University - Canada\Auto_DSS\OpenDSS_Automated_Workflow\dss')

print("Running Clear...")
dss.run_command("Clear")

print("Running Redirect Master.dss...")
result = dss.run_command("Redirect Master.dss")
print(f"Result: {result}")

print("Checking for circuit...")
try:
    name = dss.Circuit.Name()
    print(f"Circuit name: {name}")
    print(f"Number of buses: {len(dss.Circuit.AllBusNames())}")
except Exception as e:
    print(f"Error: {e}")
    print("\nTrying direct commands...")
    dss.run_command("New Circuit.OSM2DSS bus1=N_9841564854 phases=1 pu=1.0 basekv=12.47")
    print(f"After New Circuit: {dss.Circuit.Name()}")
