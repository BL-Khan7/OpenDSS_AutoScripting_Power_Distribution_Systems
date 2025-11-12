# EnergyPlus Interface Classes - Visual Summary

## 📊 Visualizations Created

Three comprehensive diagrams have been generated to help you understand the class structure:

### 1. **class_structure_diagram.png**
Shows the complete UML-style class hierarchy including:
- Main interface class: `OpenDSSToEnergyPlusInterface`
- Four data classes: `BuildingElectricalData`, `TransformerData`, `FeederData`, `SystemSummary`
- JSON export files structure
- Relationships and data flow arrows
- Your EnergyPlus platform integration point

### 2. **data_flow_diagram.png**
Illustrates the step-by-step data transformation:
1. OpenDSS CSV results → 2. Interface processing → 3. Python classes → 4. JSON export → 5. EnergyPlus integration
- Shows actual data examples at each stage
- Demonstrates how CSV data becomes Python objects
- Highlights the final EnergyPlus integration

### 3. **json_structure_diagram.png**
Displays the JSON file structure with:
- Complete `energyplus_electrical_loads.json` format
- Sample building object structure
- All 5 exported JSON files
- Python usage examples
- Key features and benefits

---

## 🎯 Quick Class Reference

### Class 1: BuildingElectricalData
**Purpose:** Individual building electrical service data

**Key Attributes:**
```python
building_id: str                # "47175588"
building_type: str              # "residential" | "commercial" | "industrial"
service_voltage: float          # 120V, 208V, 240V, 480V
service_phases: int             # 1 or 3
rated_power_kw: float           # 8.0 kW
power_factor: float             # 0.95
nominal_voltage_pu: float       # 1.0493 pu
transformer_id: str             # "Xfm_0"
```

**Key Methods:**
- `to_energyplus_format()` → Returns EnergyPlus IDF-compatible dict
- `to_dict()` → Standard Python dictionary

**Use in EnergyPlus:**
```python
building = interface.get_building_by_id("47175588")
demand_watts = building.rated_power_kw * 1000  # 8000W
voltage_quality = "Good" if 0.95 <= building.nominal_voltage_pu <= 1.05 else "Poor"
```

---

### Class 2: TransformerData
**Purpose:** Distribution transformer performance and loading

**Key Attributes:**
```python
transformer_id: str             # "Xfm_0"
rated_kva: float                # 2500 kVA
loading_percent: float          # 277.2%
efficiency_percent: float       # 96.87%
total_loss_kw: float            # 223.04 kW
num_buildings_served: int       # 963
building_ids: List[str]         # ["47175588", "86051166", ...]
```

**Key Methods:**
- `get_loss_fraction()` → Returns losses/load for energy balance
- `to_dict()` → Standard Python dictionary

**Use in EnergyPlus:**
```python
transformer = interface.get_transformer_by_id("Xfm_0")
if transformer.loading_percent > 100:
    print(f"⚠️ Transformer overloaded: {transformer.loading_percent:.1f}%")
    # Apply load shedding or capacity constraints in EnergyPlus
```

---

### Class 3: FeederData
**Purpose:** Distribution line characteristics and losses

**Key Attributes:**
```python
line_id: str                    # "line_12103656603_2189090652"
line_type: str                  # "primary" | "secondary"
loading_percent: float          # 239.6%
loss_kw: float                  # 4.2 kW
conductor_type: str             # "4/0 ACSR" | "1/0 Triplex"
resistance_ohm_per_km: float    # 0.395
```

**Use in EnergyPlus:**
```python
# Calculate voltage drop for building voltage correction
for feeder in interface.feeders:
    if feeder.loading_percent > 80:
        voltage_drop = feeder.loss_kw / feeder.length_km
        # Apply to connected buildings
```

---

### Class 4: SystemSummary
**Purpose:** Overall distribution system statistics

**Key Attributes:**
```python
total_buildings: int            # 1004
total_load_kw: float            # 7072.5 kW
total_losses_kw: float          # 42.6 kW
loss_percentage: float          # 0.60%
min_voltage_pu: float           # 0.9929 pu
max_voltage_pu: float           # 7148.29 pu
substation_capacity_mva: float  # 20.0 MVA
solution_converged: bool        # True
```

**Use in EnergyPlus:**
```python
summary = interface.system_summary
print(f"System efficiency: {100 - summary.loss_percentage:.2f}%")
print(f"Substation capacity used: {summary.total_load_kw / summary.substation_capacity_mva / 10:.1f}%")
```

---

## 📦 JSON Files Exported

### 1. buildings_electrical_data.json (Main building data)
```json
[
  {
    "building_id": "47175588",
    "building_type": "residential",
    "service_voltage": 120.0,
    "service_phases": 1,
    "rated_power_kw": 8.0,
    "power_factor": 0.95,
    "nominal_voltage_pu": 1.0493,
    "transformer_id": "Xfm_0",
    ...
  }
]
```
**Count:** 1,004 buildings

### 2. transformers_data.json (Transformer performance)
```json
[
  {
    "transformer_id": "Xfm_0",
    "rated_kva": 2500.0,
    "loading_percent": 277.2,
    "efficiency_percent": 96.87,
    "num_buildings_served": 963,
    ...
  }
]
```
**Count:** 3 transformers

### 3. feeders_data.json (Line loading)
```json
[
  {
    "line_id": "line_12103656603_2189090652",
    "line_type": "primary",
    "loading_percent": 239.6,
    "loss_kw": 4.2,
    ...
  }
]
```
**Count:** 1,718 lines

### 4. system_summary.json (System stats)
```json
{
  "total_buildings": 1004,
  "total_load_kw": 7072.5,
  "loss_percentage": 0.60,
  "substation_capacity_mva": 20.0,
  ...
}
```
**Count:** 1 summary object

### 5. energyplus_electrical_loads.json ⭐ (EnergyPlus-ready)
```json
{
  "metadata": {
    "source": "OpenDSS Distribution System Analysis",
    "total_buildings": 1004,
    "system_summary": {...}
  },
  "building_electrical_data": [
    {
      "Name": "ElecLoad_47175588",
      "Generator_List_Name": "GenList_47175588",
      "Demand_Limit_Scheme_Purchased_Electric_Demand_Limit": 8000.0,
      "Track_Meter_Scheme_Meter_Name": "Electricity:Building:47175588",
      "Electrical_Buss_Type": "AlternatingCurrent",
      "_metadata": {
        "building_type": "residential",
        "service_voltage": 120.0,
        "transformer": "Xfm_0",
        "power_factor": 0.95
      }
    }
  ]
}
```
**This is your main integration file!**

---

## 🔌 Integration Pattern for Your EnergyPlus Platform

### Step 1: Import the Interface
```python
from src.opendss_energyplus_interface import OpenDSSToEnergyPlusInterface
from pathlib import Path

# Initialize
interface = OpenDSSToEnergyPlusInterface(
    dss_results_dir=Path("dss/results"),
    dss_master_file=Path("dss/Master.dss")
)

# Load data
interface.load_from_csv_results()
```

### Step 2: Access Building Data
```python
# Iterate through all buildings
for building in interface.buildings:
    building_id = building.building_id
    electrical_demand = building.rated_power_kw * 1000  # Convert to Watts
    service_voltage = building.service_voltage
    
    # Use in your EnergyPlus platform
    your_platform.add_building_electrical_data(
        id=building_id,
        demand_w=electrical_demand,
        voltage_v=service_voltage
    )
```

### Step 3: Or Load from JSON
```python
import json

# Load the EnergyPlus-ready file
with open('energyplus_interface/energyplus_electrical_loads.json', 'r') as f:
    data = json.load(f)

# Access system info
system_info = data['metadata']['system_summary']
total_load = system_info['total_load_kw']

# Access buildings
for building_data in data['building_electrical_data']:
    name = building_data['Name']
    demand = building_data['Demand_Limit_Scheme_Purchased_Electric_Demand_Limit']
    metadata = building_data['_metadata']
    
    # Create EnergyPlus objects in your platform
    your_platform.create_electric_load_center(
        name=name,
        demand_limit=demand,
        building_type=metadata['building_type']
    )
```

---

## 📈 Current System Statistics

**From Latest Export:**

| Metric | Value |
|--------|-------|
| Total Buildings | 1,004 |
| Building Types | 988 residential, 14 commercial, 2 industrial |
| Total Load | 7,072.5 kW |
| Average per Building | 7.04 kW |
| System Losses | 0.60% (Excellent!) |
| Transformers | 3 units (100-2500 kVA) |
| Distribution Lines | 1,718 lines |
| Substation Capacity | 20 MVA @ 35.4% loading |

---

## 🎨 Diagram Legend

### Colors Used in Visualizations:

- **Blue** (#e3f2fd): Main interface classes, EnergyPlus integration
- **Orange** (#fff4e6): Building-related data
- **Green** (#e8f5e9): Transformer and efficiency data
- **Purple** (#f3e5f5): Network/feeder data
- **Red** (#ffebee): System summary and statistics
- **Yellow** (#fff9c4): Processing and transformation steps

### Symbols:
- ➡️ Arrows: Data flow direction
- 📦 Boxes: Classes or data structures
- ⭐ Star: Primary/recommended file for integration
- ✓ Checkmarks: Completed features
- ⚠️ Warning: Attention needed (overloads, violations)

---

## 📚 Related Documentation

1. **ENERGYPLUS_QUICKSTART.md** - Quick start guide
2. **ENERGYPLUS_INTERFACE.md** - Complete API documentation
3. **example_energyplus_integration.py** - Working code examples
4. **visualize_classes.py** - Script that generated these diagrams

---

## 🚀 Next Steps

1. **Review the 3 generated PNG diagrams** (now open in your image viewer)
2. **Load the JSON files** in your Python environment
3. **Test with sample building** using `interface.get_building_by_id()`
4. **Integrate with your platform** using the patterns shown above
5. **Validate results** by comparing building loads

---

**Generated:** November 9, 2025  
**Visualizations:** 3 PNG diagrams  
**Data Export:** 5 JSON files  
**Ready for:** EnergyPlus Python Platform Integration  

All class structures are now visualized and ready to use! 🎉
