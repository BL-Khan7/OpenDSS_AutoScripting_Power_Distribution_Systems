import opendssdirect as dss

dss.run_command('Redirect Master.dss')
dss.run_command('Solve')

print(f'Converged: {dss.Solution.Converged()}')
print(f'Total Power: {dss.Circuit.TotalPower()}')
print()

# Check voltage bases
print('Checking sample buses:')
for bus_name in ['N_12103656609', 'TX_0', 'Bldg_47175588']:
    dss.Circuit.SetActiveBus(bus_name)
    kv_base = dss.Bus.kVBase()
    pu_volts = dss.Bus.puVmagAngle()
    actual_kv = dss.Bus.kVmagAngle()[0] if dss.Bus.kVmagAngle() else 0
    print(f'{bus_name}:')
    print(f'  kVBase = {kv_base:.4f} kV')
    print(f'  Actual V = {actual_kv:.4f} kV')
    print(f'  Per-unit = {pu_volts[0]:.4f} pu')
    print()
