"""
OpenDSS to EnergyPlus Interface Module

To extracts distribution system data from OpenDSS simulation results
and structures it into Python classes.

"""

import json
import csv
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import sys

# Try to import OpenDSS
try:
    import opendssdirect as dss
    HAS_OPENDSS = True
except (ImportError, AttributeError) as e:
    HAS_OPENDSS = False
    # This is fine - we'll use CSV results instead
    # print(f"Note: opendssdirect not fully available ({e}). Using CSV results only.")


@dataclass
class BuildingElectricalData:
    """
    Electrical service data for a single building.
    """
    building_id: str
    building_type: str  # residential, commercial, industrial
    
    # Service connection
    service_voltage: float  # Volts (e.g., 120, 208, 240, 480)
    service_phases: int  # 1 or 3
    transformer_id: str
    
    # Load characteristics
    rated_power_kw: float
    rated_reactive_kvar: float
    power_factor: float
    
    # Voltage profile
    nominal_voltage_pu: float  # per-unit (should be ~1.0)
    min_voltage_pu: float
    max_voltage_pu: float
    voltage_violations: int  # Count of out-of-range violations
    
    # Geographic location
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    # Timestamped data
    timestamp: str = ""
    
    def to_energyplus_format(self) -> Dict:
        """
        Convert to EnergyPlus-compatible format.
        Returns dictionary suitable for ElectricLoadCenter:Distribution.
        """
        return {
            'Name': f'ElecLoad_{self.building_id}',
            'Generator_List_Name': f'GenList_{self.building_id}',
            'Generator_Operation_Scheme_Type': 'Baseload',
            'Demand_Limit_Scheme_Purchased_Electric_Demand_Limit': self.rated_power_kw * 1000,  # Watts
            'Track_Schedule_Name_Scheme_Schedule_Name': '',
            'Track_Meter_Scheme_Meter_Name': f'Electricity:Building:{self.building_id}',
            'Electrical_Buss_Type': 'AlternatingCurrent',
            'Inverter_Name': f'Inverter_{self.building_id}' if self.service_phases == 1 else '',
            # Metadata
            '_metadata': {
                'building_type': self.building_type,
                'service_voltage': self.service_voltage,
                'transformer': self.transformer_id,
                'power_factor': self.power_factor,
                'voltage_quality': 'Good' if 0.95 <= self.nominal_voltage_pu <= 1.05 else 'Poor'
            }
        }
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class TransformerData:
    """
    Distribution transformer data for EnergyPlus integration.
    Can be mapped to EnergyPlus transformer or substation objects.
    """
    transformer_id: str
    transformer_type: str  # pole_mounted, pad_mounted, substation
    
    # Ratings
    rated_kva: float
    primary_voltage_kv: float
    secondary_voltage_kv: float
    phases: int
    
    # Loading
    current_load_kw: float
    current_load_kvar: float
    loading_percent: float
    
    # Efficiency
    no_load_loss_kw: float
    load_loss_kw: float
    total_loss_kw: float
    efficiency_percent: float
    
    # Connected buildings
    num_buildings_served: int
    building_ids: List[str]
    
    # Impedance
    impedance_percent: float
    
    # Location
    primary_bus: str
    secondary_bus: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)
    
    def get_loss_fraction(self) -> float:
        """Get losses as fraction of load (for EnergyPlus transformer model)."""
        if self.current_load_kw > 0:
            return self.total_loss_kw / self.current_load_kw
        return 0.0


@dataclass
class FeederData:
    """
    Distribution feeder/line data.
    Can be used for voltage drop calculations in EnergyPlus.
    """
    line_id: str
    line_type: str  # primary, secondary
    
    # Electrical parameters
    from_bus: str
    to_bus: str
    phases: int
    length_km: float
    
    # Current loading
    current_amps: float
    rated_amps: float
    loading_percent: float
    
    # Losses
    loss_kw: float
    loss_kvar: float
    
    # Conductor
    conductor_type: str
    resistance_ohm_per_km: float
    reactance_ohm_per_km: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class SystemSummary:
    """
    Overall distribution system summary.
    """
    simulation_name: str
    timestamp: str
    
    # System totals
    total_buildings: int
    total_transformers: int
    total_lines: int
    
    # Power flow
    total_load_kw: float
    total_load_kvar: float
    total_losses_kw: float
    loss_percentage: float
    
    # Voltage statistics
    min_voltage_pu: float
    max_voltage_pu: float
    avg_voltage_pu: float
    voltage_violations: int
    
    # Substation
    substation_name: str
    substation_capacity_mva: float
    substation_load_factor_percent: float
    
    # Convergence
    solution_converged: bool
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


class OpenDSSToEnergyPlusInterface:
    """
    Main interface class to extract OpenDSS results and create EnergyPlus-compatible objects.
    """
    
    def __init__(self, dss_results_dir: Path, dss_master_file: Optional[Path] = None):
        """
        Initialize interface.
        
        Args:
            dss_results_dir: Path to OpenDSS results directory (with CSVs)
            dss_master_file: Optional path to Master.dss for live extraction
        """
        self.results_dir = Path(dss_results_dir)
        self.master_file = Path(dss_master_file) if dss_master_file else None
        
        # Data containers
        self.buildings: List[BuildingElectricalData] = []
        self.transformers: List[TransformerData] = []
        self.feeders: List[FeederData] = []
        self.system_summary: Optional[SystemSummary] = None
        
        # Check for required files
        self._validate_results()
    
    def _validate_results(self):
        """Check that required result files exist."""
        required_files = [
            'load_details.csv',
            'voltage_analysis.csv',
            'line_loading.csv',
            'analysis_summary.json'
        ]
        
        missing = []
        for fname in required_files:
            if not (self.results_dir / fname).exists():
                missing.append(fname)
        
        if missing:
            raise FileNotFoundError(f"Missing required result files: {missing}")
    
    def load_from_csv_results(self):
        """
        Load data from CSV result files.
        This is the primary method for extracting data.
        """
        print("Loading OpenDSS results from CSV files...")
        
        # Load system summary
        self._load_system_summary()
        
        # Load building data
        self._load_building_data()
        
        # Load transformer data (from analyzing loads and system)
        self._load_transformer_data()
        
        # Load feeder data
        self._load_feeder_data()
        
        print(f"✓ Loaded {len(self.buildings)} buildings")
        print(f"✓ Loaded {len(self.transformers)} transformers")
        print(f"✓ Loaded {len(self.feeders)} feeders")
    
    def _load_system_summary(self):
        """Load system-level summary data."""
        summary_file = self.results_dir / 'analysis_summary.json'
        
        with open(summary_file, 'r') as f:
            data = json.load(f)
        
        # Extract substation info from Master.dss if available
        substation_name = "Unknown"
        substation_mva = 0.0
        
        if self.master_file and self.master_file.exists():
            with open(self.master_file, 'r') as f:
                for line in f:
                    if 'Substation:' in line:
                        substation_name = line.split(':')[1].strip()
                    elif 'Capacity:' in line and 'MVA' in line:
                        substation_mva = float(line.split(':')[1].strip().split()[0])
        
        self.system_summary = SystemSummary(
            simulation_name=data.get('circuit_name', 'osm2dss'),
            timestamp=datetime.now().isoformat(),
            total_buildings=data.get('num_loads', 0),
            total_transformers=5,  # From clustering
            total_lines=data.get('num_lines', 0),
            total_load_kw=data.get('total_load_kw', 0),
            total_load_kvar=data.get('total_load_kvar', 0),
            total_losses_kw=data.get('line_losses_kw', 0),
            loss_percentage=data.get('loss_percentage', 0),
            min_voltage_pu=data.get('min_voltage_pu', 0),
            max_voltage_pu=data.get('max_voltage_pu', 0),
            avg_voltage_pu=data.get('avg_voltage_pu', 0),
            voltage_violations=data.get('num_voltage_violations', 0),
            substation_name=substation_name,
            substation_capacity_mva=substation_mva,
            substation_load_factor_percent=0.0,
            solution_converged=True
        )
        
        # Calculate load factor
        if substation_mva > 0:
            self.system_summary.substation_load_factor_percent = (
                self.system_summary.total_load_kw / 1000 / substation_mva * 100
            )
    
    def _load_building_data(self):
        """Load individual building electrical data."""
        # Load loads
        loads_file = self.results_dir / 'load_details.csv'
        voltages_file = self.results_dir / 'voltage_analysis.csv'
        
        # Create voltage lookup
        voltage_map = {}
        with open(voltages_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                bus = row['bus'].lower()
                voltage_map[bus] = {
                    'voltage_pu': float(row['voltage_pu']),
                    'voltage_kv': float(row['voltage_kv'])
                }
        
        # Load building data
        with open(loads_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                load_name = row['load']
                building_id = load_name.replace('load_', '')
                bus_name = row['bus'].lower()
                
                # Get voltage data
                voltage_data = voltage_map.get(bus_name, {'voltage_pu': 1.0, 'voltage_kv': 0.12})
                
                # Determine transformer from bus name (e.g., bldg_123 connected to tx_0)
                transformer_id = "unknown"
                if 'bldg_' in bus_name:
                    # Parse from line loading to find which transformer serves this building
                    transformer_id = self._find_transformer_for_building(building_id)
                
                # Guess building type from load size
                kw = float(row['kw'])
                if kw <= 10:
                    building_type = 'residential'
                elif kw <= 100:
                    building_type = 'commercial'
                else:
                    building_type = 'industrial'
                
                building = BuildingElectricalData(
                    building_id=building_id,
                    building_type=building_type,
                    service_voltage=120.0,  # From our system design
                    service_phases=1,
                    transformer_id=transformer_id,
                    rated_power_kw=kw,
                    rated_reactive_kvar=float(row['kvar']),
                    power_factor=float(row['pf']),
                    nominal_voltage_pu=voltage_data['voltage_pu'],
                    min_voltage_pu=voltage_data['voltage_pu'],  # Snapshot
                    max_voltage_pu=voltage_data['voltage_pu'],
                    voltage_violations=1 if voltage_data['voltage_pu'] < 0.95 or voltage_data['voltage_pu'] > 1.05 else 0,
                    timestamp=datetime.now().isoformat()
                )
                
                self.buildings.append(building)
    
    def _find_transformer_for_building(self, building_id: str) -> str:
        """Find which transformer serves a building by analyzing line connections."""
        lines_file = self.results_dir / 'line_loading.csv'
        
        try:
            with open(lines_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    line_name = row['line']
                    # Secondary lines are named sec_X_buildingid
                    if f'sec_' in line_name and building_id in line_name:
                        # Extract transformer ID from line name
                        parts = line_name.split('_')
                        if len(parts) >= 2:
                            xfm_id = parts[1]
                            return f'Xfm_{xfm_id}'
        except Exception as e:
            print(f"Warning: Could not determine transformer for building {building_id}: {e}")
        
        return "unknown"
    
    def _load_transformer_data(self):
        """Load transformer data by analyzing loads per transformer."""
        # Group buildings by transformer
        transformer_buildings: Dict[str, List[BuildingElectricalData]] = {}
        
        for building in self.buildings:
            xfm_id = building.transformer_id
            if xfm_id not in transformer_buildings:
                transformer_buildings[xfm_id] = []
            transformer_buildings[xfm_id].append(building)
        
        # Create transformer objects
        for xfm_id, buildings in transformer_buildings.items():
            if xfm_id == "unknown":
                continue
            
            # Calculate total load
            total_kw = sum(b.rated_power_kw for b in buildings)
            total_kvar = sum(b.rated_reactive_kvar for b in buildings)
            
            # Estimate transformer size (with diversity factor)
            diversity = 0.4  # Residential
            peak_kw = total_kw * diversity
            required_kva = peak_kw / 0.95 * 1.25  # With margin
            
            # Round to standard size
            standard_sizes = [15, 25, 37.5, 50, 75, 100, 150, 225, 300, 500, 750, 1000, 1500, 2000, 2500]
            rated_kva = min([s for s in standard_sizes if s >= required_kva], default=2500)
            
            # Estimate losses (1.5% at full load, split 30% no-load, 70% load)
            loading_pct = (total_kw / 0.95) / rated_kva * 100
            no_load_loss = rated_kva * 0.015 * 0.3
            load_loss = rated_kva * 0.015 * 0.7 * (loading_pct / 100) ** 2
            total_loss = no_load_loss + load_loss
            
            efficiency = (total_kw / (total_kw + total_loss)) * 100 if total_kw > 0 else 98.0
            
            transformer = TransformerData(
                transformer_id=xfm_id,
                transformer_type='pole_mounted' if rated_kva <= 100 else 'pad_mounted',
                rated_kva=rated_kva,
                primary_voltage_kv=7.2,
                secondary_voltage_kv=0.12,
                phases=1,
                current_load_kw=total_kw,
                current_load_kvar=total_kvar,
                loading_percent=loading_pct,
                no_load_loss_kw=no_load_loss,
                load_loss_kw=load_loss,
                total_loss_kw=total_loss,
                efficiency_percent=efficiency,
                num_buildings_served=len(buildings),
                building_ids=[b.building_id for b in buildings],
                impedance_percent=2.5 if rated_kva <= 50 else 3.5,
                primary_bus=f'N_primary_{xfm_id}',
                secondary_bus=f'TX_{xfm_id}'
            )
            
            self.transformers.append(transformer)
    
    def _load_feeder_data(self):
        """Load distribution line/feeder data."""
        lines_file = self.results_dir / 'line_loading.csv'
        
        with open(lines_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                line_name = row['line']
                
                # Determine line type
                if line_name.startswith('sec_'):
                    line_type = 'secondary'
                    conductor = 'Triplex'
                    r_per_km = 0.628
                    x_per_km = 0.075
                    rated_amps = 175
                else:
                    line_type = 'primary'
                    conductor = '4/0 ACSR'
                    r_per_km = 0.395
                    x_per_km = 0.438
                    rated_amps = 340
                
                feeder = FeederData(
                    line_id=line_name,
                    line_type=line_type,
                    from_bus=row['bus1'],
                    to_bus=row['bus2'],
                    phases=1 if line_type == 'secondary' else 3,
                    length_km=0.1,  # Estimated
                    current_amps=float(row['current_A']),
                    rated_amps=rated_amps,
                    loading_percent=float(row['loading_pct']),
                    loss_kw=float(row['loss_kw']),
                    loss_kvar=float(row['loss_kvar']),
                    conductor_type=conductor,
                    resistance_ohm_per_km=r_per_km,
                    reactance_ohm_per_km=x_per_km
                )
                
                self.feeders.append(feeder)
    
    def export_to_json(self, output_dir: Path):
        """
        Export all data to JSON files for EnergyPlus integration.
        
        Args:
            output_dir: Directory to write JSON files
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Export buildings
        buildings_file = output_dir / 'buildings_electrical_data.json'
        with open(buildings_file, 'w') as f:
            json.dump([b.to_dict() for b in self.buildings], f, indent=2)
        print(f"✓ Exported buildings to {buildings_file}")
        
        # Export transformers
        transformers_file = output_dir / 'transformers_data.json'
        with open(transformers_file, 'w') as f:
            json.dump([t.to_dict() for t in self.transformers], f, indent=2)
        print(f"✓ Exported transformers to {transformers_file}")
        
        # Export feeders
        feeders_file = output_dir / 'feeders_data.json'
        with open(feeders_file, 'w') as f:
            json.dump([f.to_dict() for f in self.feeders], f, indent=2)
        print(f"✓ Exported feeders to {feeders_file}")
        
        # Export system summary
        if self.system_summary:
            summary_file = output_dir / 'system_summary.json'
            with open(summary_file, 'w') as f:
                json.dump(self.system_summary.to_dict(), f, indent=2)
            print(f"✓ Exported system summary to {summary_file}")
        
        # Export EnergyPlus-compatible format
        ep_file = output_dir / 'energyplus_electrical_loads.json'
        ep_data = {
            'metadata': {
                'source': 'OpenDSS Distribution System Analysis',
                'timestamp': datetime.now().isoformat(),
                'total_buildings': len(self.buildings),
                'system_summary': self.system_summary.to_dict() if self.system_summary else {}
            },
            'building_electrical_data': [b.to_energyplus_format() for b in self.buildings]
        }
        with open(ep_file, 'w') as f:
            json.dump(ep_data, f, indent=2)
        print(f"✓ Exported EnergyPlus format to {ep_file}")
    
    def get_building_by_id(self, building_id: str) -> Optional[BuildingElectricalData]:
        """Get electrical data for a specific building."""
        for building in self.buildings:
            if building.building_id == building_id:
                return building
        return None
    
    def get_transformer_by_id(self, transformer_id: str) -> Optional[TransformerData]:
        """Get data for a specific transformer."""
        for xfm in self.transformers:
            if xfm.transformer_id == transformer_id:
                return xfm
        return None
    
    def get_buildings_by_transformer(self, transformer_id: str) -> List[BuildingElectricalData]:
        """Get all buildings served by a specific transformer."""
        return [b for b in self.buildings if b.transformer_id == transformer_id]
    
    def generate_summary_report(self) -> str:
        """Generate a text summary report."""
        if not self.system_summary:
            return "No system summary available"
        
        report = []
        report.append("=" * 70)
        report.append("OPENDSS TO ENERGYPLUS INTERFACE - SYSTEM SUMMARY")
        report.append("=" * 70)
        report.append(f"\nSimulation: {self.system_summary.simulation_name}")
        report.append(f"Timestamp: {self.system_summary.timestamp}")
        report.append(f"\n{'-' * 70}")
        report.append("SYSTEM OVERVIEW")
        report.append(f"{'-' * 70}")
        report.append(f"Total Buildings: {self.system_summary.total_buildings}")
        report.append(f"Total Transformers: {self.system_summary.total_transformers}")
        report.append(f"Total Feeders: {self.system_summary.total_lines}")
        report.append(f"\n{'-' * 70}")
        report.append("POWER FLOW")
        report.append(f"{'-' * 70}")
        report.append(f"Total Load: {self.system_summary.total_load_kw:.2f} kW")
        report.append(f"Total Losses: {self.system_summary.total_losses_kw:.2f} kW")
        report.append(f"Loss Percentage: {self.system_summary.loss_percentage:.2f}%")
        report.append(f"\n{'-' * 70}")
        report.append("VOLTAGE PROFILE")
        report.append(f"{'-' * 70}")
        report.append(f"Minimum: {self.system_summary.min_voltage_pu:.4f} pu")
        report.append(f"Maximum: {self.system_summary.max_voltage_pu:.4f} pu")
        report.append(f"Average: {self.system_summary.avg_voltage_pu:.4f} pu")
        report.append(f"Violations: {self.system_summary.voltage_violations}")
        report.append(f"\n{'-' * 70}")
        report.append("SUBSTATION")
        report.append(f"{'-' * 70}")
        report.append(f"Name: {self.system_summary.substation_name}")
        report.append(f"Capacity: {self.system_summary.substation_capacity_mva:.1f} MVA")
        report.append(f"Load Factor: {self.system_summary.substation_load_factor_percent:.1f}%")
        report.append(f"\n{'=' * 70}\n")
        
        return '\n'.join(report)


def main():
    """Example usage."""
    # Set up paths
    results_dir = Path("dss/results")
    master_file = Path("dss/Master.dss")
    output_dir = Path("energyplus_interface")
    
    try:
        # Create interface
        print("Creating OpenDSS to EnergyPlus interface...")
        interface = OpenDSSToEnergyPlusInterface(results_dir, master_file)
        
        # Load data
        interface.load_from_csv_results()
        
        # Print summary
        print("\n" + interface.generate_summary_report())
        
        # Export to JSON
        interface.export_to_json(output_dir)
        
        # Example: Get specific building
        if interface.buildings:
            sample_building = interface.buildings[0]
            print(f"\nSample Building Data:")
            print(f"  ID: {sample_building.building_id}")
            print(f"  Type: {sample_building.building_type}")
            print(f"  Power: {sample_building.rated_power_kw:.2f} kW")
            print(f"  Voltage: {sample_building.nominal_voltage_pu:.4f} pu")
            print(f"  Transformer: {sample_building.transformer_id}")
        
        print("\n✓ Interface created successfully!")
        print(f"✓ Data exported to {output_dir}/")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
