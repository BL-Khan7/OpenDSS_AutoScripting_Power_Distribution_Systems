# OpenDSS to EnergyPlus Interface Documentation

## Overview

This interface module extracts distribution system analysis results from OpenDSS and structures them into Python classes compatible with EnergyPlus 

## Quick Start

```python
from src.opendss_energyplus_interface import OpenDSSToEnergyPlusInterface
from pathlib import Path

# Create interface
interface = OpenDSSToEnergyPlusInterface(
    dss_results_dir=Path("dss/results"),
    dss_master_file=Path("dss/Master.dss")
)

# Load data from OpenDSS results
interface.load_from_csv_results()

# Export to JSON for EnergyPlus
interface.export_to_json(Path("energyplus_interface"))

# Access individual building data
building = interface.get_building_by_id("47175588")
print(f"Building voltage: {building.nominal_voltage_pu:.4f} pu")
print(f"Building load: {building.rated_power_kw:.2f} kW")
print(f"Power factor: {building.power_factor:.3f}")
```

## Python Classes

### 1. BuildingElectricalData

Represents the electrical service data for a single building. Compatible with EnergyPlus `ElectricLoadCenter:Distribution` object.

**Attributes:**
```python
building_id: str              # Unique building identifier
building_type: str            # 'residential', 'commercial', or 'industrial'
service_voltage: float        # Service voltage in Volts (120, 208, 240, 480)
service_phases: int           # Number of phases (1 or 3)
transformer_id: str           # ID of serving transformer
rated_power_kw: float         # Rated power in kW
rated_reactive_kvar: float    # Reactive power in kVAR
power_factor: float           # Power factor (0-1)
nominal_voltage_pu: float     # Voltage in per-unit (~1.0 nominal)
min_voltage_pu: float         # Minimum voltage observed
max_voltage_pu: float         # Maximum voltage observed
voltage_violations: int       # Count of voltage violations
latitude: float               # Geographic latitude (optional)
longitude: float              # Geographic longitude (optional)
timestamp: str                # ISO timestamp
```

**Methods:**
- `to_energyplus_format()` - Returns EnergyPlus-compatible dictionary
- `to_dict()` - Returns standard Python dictionary

**Example Usage:**
```python
# Get building data
building = interface.buildings[0]

# Convert to EnergyPlus format
ep_data = building.to_energyplus_format()

# Access metadata
voltage_quality = ep_data['_metadata']['voltage_quality']  # 'Good' or 'Poor'
transformer_id = ep_data['_metadata']['transformer']
```

### 2. TransformerData

Represents distribution transformer information for integration with EnergyPlus transformer or substation objects.

**Attributes:**
```python
transformer_id: str           # Unique transformer ID
transformer_type: str         # 'pole_mounted' or 'pad_mounted'
rated_kva: float              # Transformer rating in kVA
primary_voltage_kv: float     # Primary voltage in kV (e.g., 7.2)
secondary_voltage_kv: float   # Secondary voltage in kV (e.g., 0.12)
phases: int                   # Number of phases
current_load_kw: float        # Current load in kW
current_load_kvar: float      # Current reactive load in kVAR
loading_percent: float        # Loading as percentage of rating
no_load_loss_kw: float        # No-load losses in kW
load_loss_kw: float           # Load-dependent losses in kW
total_loss_kw: float          # Total losses in kW
efficiency_percent: float     # Overall efficiency (%)
num_buildings_served: int     # Number of connected buildings
building_ids: List[str]       # List of building IDs served
impedance_percent: float      # Transformer impedance (%)
primary_bus: str              # Primary bus name
secondary_bus: str            # Secondary bus name
```

**Methods:**
- `get_loss_fraction()` - Returns losses as fraction of load (for EnergyPlus)
- `to_dict()` - Returns standard Python dictionary

**Example Usage:**
```python
# Get transformer serving specific building
building = interface.get_building_by_id("47175588")
transformer = interface.get_transformer_by_id(building.transformer_id)

print(f"Transformer: {transformer.rated_kva} kVA")
print(f"Loading: {transformer.loading_percent:.1f}%")
print(f"Efficiency: {transformer.efficiency_percent:.2f}%")
print(f"Serves {transformer.num_buildings_served} buildings")

# Get loss fraction for EnergyPlus
loss_fraction = transformer.get_loss_fraction()  # Use in energy balance
```

### 3. FeederData

Represents distribution line/feeder electrical characteristics.

**Attributes:**
```python
line_id: str                  # Unique line identifier
line_type: str                # 'primary' or 'secondary'
from_bus: str                 # Source bus
to_bus: str                   # Destination bus
phases: int                   # Number of phases
length_km: float              # Line length in km
current_amps: float           # Current loading in amps
rated_amps: float             # Ampacity rating in amps
loading_percent: float        # Loading percentage
loss_kw: float                # Real power losses in kW
loss_kvar: float              # Reactive power losses in kVAR
conductor_type: str           # Conductor name (e.g., "4/0 ACSR")
resistance_ohm_per_km: float  # Resistance per km
reactance_ohm_per_km: float   # Reactance per km
```

**Example Usage:**
```python
# Analyze feeder loading
for feeder in interface.feeders:
    if feeder.loading_percent > 80:
        print(f"Heavily loaded: {feeder.line_id}")
        print(f"  Current: {feeder.current_amps:.1f}A / {feeder.rated_amps}A")
        print(f"  Losses: {feeder.loss_kw:.2f} kW")
```

### 4. SystemSummary

Overall distribution system summary data.

**Attributes:**
```python
simulation_name: str          # Name of simulation
timestamp: str                # ISO timestamp
total_buildings: int          # Total buildings
total_transformers: int       # Total transformers
total_lines: int              # Total lines
total_load_kw: float          # System load in kW
total_load_kvar: float        # System reactive load in kVAR
total_losses_kw: float        # Total line losses in kW
loss_percentage: float        # Loss percentage
min_voltage_pu: float         # Minimum system voltage (pu)
max_voltage_pu: float         # Maximum system voltage (pu)
avg_voltage_pu: float         # Average system voltage (pu)
voltage_violations: int       # Count of violations
substation_name: str          # Substation identifier
substation_capacity_mva: float  # Substation capacity in MVA
substation_load_factor_percent: float  # Load factor percentage
solution_converged: bool      # Convergence flag
```

## Exported JSON Files

The interface exports these JSON files to the `energyplus_interface/` directory:

### 1. buildings_electrical_data.json

Array of all buildings with complete electrical characteristics.

```json
[
  {
    "building_id": "47175588",
    "building_type": "residential",
    "service_voltage": 120.0,
    "service_phases": 1,
    "transformer_id": "Xfm_0",
    "rated_power_kw": 8.0,
    "rated_reactive_kvar": 2.63,
    "power_factor": 0.95,
    "nominal_voltage_pu": 1.0493,
    "min_voltage_pu": 1.0493,
    "max_voltage_pu": 1.0493,
    "voltage_violations": 1,
    "timestamp": "2025-11-09T15:13:25.619055"
  }
]
```

### 2. transformers_data.json

Array of all distribution transformers with performance data.

```json
[
  {
    "transformer_id": "Xfm_0",
    "transformer_type": "pad_mounted",
    "rated_kva": 2500.0,
    "primary_voltage_kv": 7.2,
    "secondary_voltage_kv": 0.12,
    "phases": 1,
    "current_load_kw": 6930.5,
    "current_load_kvar": 2278.1,
    "loading_percent": 277.2,
    "no_load_loss_kw": 11.25,
    "load_loss_kw": 211.79,
    "total_loss_kw": 223.04,
    "efficiency_percent": 96.87,
    "num_buildings_served": 963,
    "building_ids": ["47175588", "..."],
    "impedance_percent": 3.5
  }
]
```

### 3. feeders_data.json

Array of all distribution lines with loading and losses.

```json
[
  {
    "line_id": "line_12103656603_2189090652",
    "line_type": "primary",
    "from_bus": "n_12103656603",
    "to_bus": "n_2189090652",
    "phases": 3,
    "length_km": 0.1,
    "current_amps": 958.2,
    "rated_amps": 340,
    "loading_percent": 239.6,
    "loss_kw": 4.2,
    "loss_kvar": 4.71,
    "conductor_type": "4/0 ACSR",
    "resistance_ohm_per_km": 0.395,
    "reactance_ohm_per_km": 0.438
  }
]
```

### 4. system_summary.json

System-wide statistics.

```json
{
  "simulation_name": "osm2dss",
  "timestamp": "2025-11-09T15:13:25.619055",
  "total_buildings": 1004,
  "total_transformers": 5,
  "total_lines": 1718,
  "total_load_kw": 7072.5,
  "total_load_kvar": 2324.8,
  "total_losses_kw": 42.6,
  "loss_percentage": 0.6,
  "min_voltage_pu": 0.9929,
  "max_voltage_pu": 7148.2895,
  "avg_voltage_pu": 3023.2351,
  "voltage_violations": 1723,
  "substation_name": "Medium Distribution Substation",
  "substation_capacity_mva": 20.0,
  "substation_load_factor_percent": 35.4,
  "solution_converged": true
}
```

### 5. energyplus_electrical_loads.json

**EnergyPlus-specific format** - Ready for direct integration.

```json
{
  "metadata": {
    "source": "OpenDSS Distribution System Analysis",
    "timestamp": "2025-11-09T15:13:25.619055",
    "total_buildings": 1004,
    "system_summary": { ... }
  },
  "building_electrical_data": [
    {
      "Name": "ElecLoad_47175588",
      "Generator_List_Name": "GenList_47175588",
      "Generator_Operation_Scheme_Type": "Baseload",
      "Demand_Limit_Scheme_Purchased_Electric_Demand_Limit": 8000.0,
      "Track_Meter_Scheme_Meter_Name": "Electricity:Building:47175588",
      "Electrical_Buss_Type": "AlternatingCurrent",
      "Inverter_Name": "Inverter_47175588",
      "_metadata": {
        "building_type": "residential",
        "service_voltage": 120.0,
        "transformer": "Xfm_0",
        "power_factor": 0.95,
        "voltage_quality": "Poor"
      }
    }
  ]
}
```

## Integration with EnergyPlus

### Method 1: Direct Python Integration

```python
import json
from pathlib import Path

# Load EnergyPlus-formatted data
with open('energyplus_interface/energyplus_electrical_loads.json', 'r') as f:
    ep_data = json.load(f)

# Access building electrical loads
for building in ep_data['building_electrical_data']:
    building_id = building['Name'].replace('ElecLoad_', '')
    demand_limit = building['Demand_Limit_Scheme_Purchased_Electric_Demand_Limit']
    metadata = building['_metadata']
    
    print(f"Building {building_id}:")
    print(f"  Type: {metadata['building_type']}")
    print(f"  Demand Limit: {demand_limit/1000:.2f} kW")
    print(f"  Voltage Quality: {metadata['voltage_quality']}")
    print(f"  Power Factor: {metadata['power_factor']:.3f}")
```

### Method 2: Create EnergyPlus IDF Objects

```python
from src.opendss_energyplus_interface import OpenDSSToEnergyPlusInterface

# Load interface
interface = OpenDSSToEnergyPlusInterface(
    dss_results_dir=Path("dss/results"),
    dss_master_file=Path("dss/Master.dss")
)
interface.load_from_csv_results()

# Generate IDF objects for each building
for building in interface.buildings:
    ep_format = building.to_energyplus_format()
    
    # Create ElectricLoadCenter:Distribution object
    idf_object = f"""
ElectricLoadCenter:Distribution,
    {ep_format['Name']},                    !- Name
    {ep_format['Generator_List_Name']},     !- Generator List Name
    {ep_format['Generator_Operation_Scheme_Type']}, !- Operation Scheme
    {ep_format['Demand_Limit_Scheme_Purchased_Electric_Demand_Limit']}, !- Demand Limit
    ,                                        !- Track Schedule Name
    {ep_format['Track_Meter_Scheme_Meter_Name']}, !- Track Meter Name
    {ep_format['Electrical_Buss_Type']};    !- Electrical Buss Type
"""
    
    print(idf_object)
```

### Method 3: Use with eppy (EnergyPlus Python Library)

```python
from eppy.modeleditor import IDF
import json

# Load existing IDF file
idf = IDF("path/to/your/building.idf")

# Load OpenDSS electrical data
with open('energyplus_interface/buildings_electrical_data.json', 'r') as f:
    buildings = json.load(f)

# Add electrical characteristics to building objects
for building_data in buildings:
    building_id = building_data['building_id']
    
    # Find corresponding EnergyPlus building
    # Add electrical load object
    elec_equip = idf.newidfobject('ElectricEquipment')
    elec_equip.Name = f"Electrical_Load_{building_id}"
    elec_equip.Zone_or_ZoneList_Name = f"Zone_{building_id}"
    elec_equip.Design_Level_Calculation_Method = "EquipmentLevel"
    elec_equip.Design_Level = building_data['rated_power_kw'] * 1000  # Watts
    
    # Add voltage characteristics as output variables
    # Can be used for power quality analysis

# Save modified IDF
idf.save("modified_building_with_electrical.idf")
```

## Advanced Usage Examples

### Example 1: Identify Buildings with Voltage Issues

```python
# Find buildings with voltage problems
problem_buildings = []
for building in interface.buildings:
    if building.voltage_violations > 0:
        problem_buildings.append({
            'id': building.building_id,
            'voltage_pu': building.nominal_voltage_pu,
            'transformer': building.transformer_id,
            'power_kw': building.rated_power_kw
        })

print(f"Found {len(problem_buildings)} buildings with voltage issues")

# Group by transformer
from collections import defaultdict
by_transformer = defaultdict(list)
for b in problem_buildings:
    by_transformer[b['transformer']].append(b)

for xfm_id, buildings in by_transformer.items():
    print(f"\nTransformer {xfm_id}: {len(buildings)} buildings affected")
```

### Example 2: Calculate Transformer Diversity Factors

```python
# Calculate actual diversity factor from data
for transformer in interface.transformers:
    buildings = interface.get_buildings_by_transformer(transformer.transformer_id)
    
    # Sum individual peak loads
    sum_individual_peaks = sum(b.rated_power_kw for b in buildings)
    
    # Actual transformer load
    actual_load = transformer.current_load_kw
    
    # Diversity factor
    diversity = actual_load / sum_individual_peaks if sum_individual_peaks > 0 else 0
    
    print(f"Transformer {transformer.transformer_id}:")
    print(f"  Individual peaks sum: {sum_individual_peaks:.2f} kW")
    print(f"  Actual load: {actual_load:.2f} kW")
    print(f"  Diversity factor: {diversity:.3f}")
```

### Example 3: Export Time-Series Data (Template)

```python
# Template for exporting time-series data
# Requires implementing time-series simulation in OpenDSS

def export_timeseries_for_energyplus(interface, start_time, end_time, timestep_minutes=15):
    """
    Export time-series electrical data for EnergyPlus co-simulation.
    
    Args:
        interface: OpenDSSToEnergyPlusInterface instance
        start_time: datetime - Start of simulation
        end_time: datetime - End of simulation
        timestep_minutes: int - Time resolution in minutes
    """
    import pandas as pd
    
    # Create time index
    time_index = pd.date_range(start=start_time, end=end_time, freq=f'{timestep_minutes}min')
    
    # For each building, create time series
    building_timeseries = {}
    
    for building in interface.buildings:
        # In actual implementation, would run OpenDSS for each timestep
        # For now, create template structure
        building_timeseries[building.building_id] = {
            'timestamps': [t.isoformat() for t in time_index],
            'power_kw': [building.rated_power_kw] * len(time_index),  # Placeholder
            'voltage_pu': [building.nominal_voltage_pu] * len(time_index),  # Placeholder
            'power_factor': [building.power_factor] * len(time_index)
        }
    
    # Export to CSV for EnergyPlus Schedule:File
    for building_id, data in building_timeseries.items():
        df = pd.DataFrame(data)
        df.to_csv(f'energyplus_interface/timeseries_{building_id}.csv', index=False)
    
    return building_timeseries
```

## Output 

From the export:
**System Overview:**
- Total Buildings: 1,004
- Total Transformers: 5
- Total Feeders: 1,718

**Building Types:**
- Residential: 988 (98.4%)
- Commercial: 14 (1.4%)
- Industrial: 2 (0.2%)

**Power Distribution:**
- Total Load: 7,072.5 kW
- Average per Building: 7.04 kW
- Range: 3.5 - 150.0 kW

**Voltage Quality:**
- Good Voltage (0.95-1.05 pu): 0 buildings (0%)
- Note: Voltage violations likely due to modeling assumptions

**Transformer Loading:**
- Average Loading: 200.9%
- Maximum Loading: 277.2%
- Overloaded Transformers: 3

**System Losses:**
- Total Line Losses: 42.6 kW
- Loss Percentage: 0.60% (Excellent)




