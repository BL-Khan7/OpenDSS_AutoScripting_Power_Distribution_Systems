"""
Example: Using OpenDSS Results with EnergyPlus Python Interface

This script demonstrates how to load OpenDSS distribution system analysis
results and integrate them with an EnergyPlus simulation platform.
"""

import json
from pathlib import Path
from typing import Dict, List


class EnergyPlusBuildingElectrical:
    """
    Example class for integrating OpenDSS electrical data with EnergyPlus buildings.
    This would be part of your EnergyPlus Python interface platform.
    """
    
    def __init__(self, building_id: str, electrical_data: Dict):
        """
        Initialize building electrical characteristics from OpenDSS data.
        
        Args:
            building_id: Unique building identifier
            electrical_data: Dictionary from OpenDSS interface
        """
        self.building_id = building_id
        
        # Extract electrical characteristics
        self.service_voltage = electrical_data.get('service_voltage', 120.0)
        self.service_phases = electrical_data.get('service_phases', 1)
        self.rated_power_kw = electrical_data.get('rated_power_kw', 0.0)
        self.power_factor = electrical_data.get('power_factor', 0.95)
        
        # Voltage profile
        self.nominal_voltage_pu = electrical_data.get('nominal_voltage_pu', 1.0)
        self.voltage_quality = self._assess_voltage_quality()
        
        # Distribution system connection
        self.transformer_id = electrical_data.get('transformer_id', 'unknown')
        self.building_type = electrical_data.get('building_type', 'residential')
        
    def _assess_voltage_quality(self) -> str:
        """Assess voltage quality based on ANSI C84.1 standards."""
        if 0.95 <= self.nominal_voltage_pu <= 1.05:
            return 'Excellent'
        elif 0.90 <= self.nominal_voltage_pu < 0.95 or 1.05 < self.nominal_voltage_pu <= 1.10:
            return 'Acceptable'
        else:
            return 'Poor'
    
    def get_electrical_demand_watts(self) -> float:
        """Get electrical demand in Watts for EnergyPlus."""
        return self.rated_power_kw * 1000.0
    
    def get_reactive_power_var(self) -> float:
        """Calculate reactive power in VAR."""
        if self.power_factor >= 1.0:
            return 0.0
        real_power = self.rated_power_kw * 1000.0
        reactive_power = real_power * (1.0 / self.power_factor - 1.0) ** 0.5
        return reactive_power
    
    def to_energyplus_object(self) -> Dict:
        """
        Convert to EnergyPlus object format.
        This would be used to create IDF objects in your platform.
        """
        return {
            'object_type': 'ElectricEquipment',
            'name': f'ElecEquip_{self.building_id}',
            'zone_name': f'Zone_{self.building_id}',
            'design_level_watts': self.get_electrical_demand_watts(),
            'fraction_latent': 0.0,
            'fraction_radiant': 0.3,
            'fraction_lost': 0.0,
            # Additional metadata
            'metadata': {
                'source': 'OpenDSS_Distribution_Analysis',
                'service_voltage': self.service_voltage,
                'voltage_quality': self.voltage_quality,
                'power_factor': self.power_factor,
                'transformer': self.transformer_id
            }
        }
    
    def __repr__(self):
        return (f"EnergyPlusBuildingElectrical(id={self.building_id}, "
                f"power={self.rated_power_kw:.2f}kW, voltage={self.nominal_voltage_pu:.4f}pu)")


class DistributionSystemInterface:
    """
    Interface between OpenDSS distribution system and EnergyPlus platform.
    """
    
    def __init__(self, opendss_export_dir: Path):
        """
        Initialize interface with OpenDSS export directory.
        
        Args:
            opendss_export_dir: Path to energyplus_interface directory
        """
        self.export_dir = Path(opendss_export_dir)
        self.buildings: Dict[str, EnergyPlusBuildingElectrical] = {}
        self.transformers: Dict[str, Dict] = {}
        self.system_summary: Dict = {}
        
        # Load data
        self._load_data()
    
    def _load_data(self):
        """Load OpenDSS exported data."""
        # Load buildings
        buildings_file = self.export_dir / 'buildings_electrical_data.json'
        if buildings_file.exists():
            with open(buildings_file, 'r') as f:
                buildings_data = json.load(f)
            
            for bldg_data in buildings_data:
                bldg_id = bldg_data['building_id']
                self.buildings[bldg_id] = EnergyPlusBuildingElectrical(bldg_id, bldg_data)
            
            print(f"✓ Loaded {len(self.buildings)} buildings")
        
        # Load transformers
        transformers_file = self.export_dir / 'transformers_data.json'
        if transformers_file.exists():
            with open(transformers_file, 'r') as f:
                transformers_data = json.load(f)
            
            for xfm_data in transformers_data:
                xfm_id = xfm_data['transformer_id']
                self.transformers[xfm_id] = xfm_data
            
            print(f"✓ Loaded {len(self.transformers)} transformers")
        
        # Load system summary
        summary_file = self.export_dir / 'system_summary.json'
        if summary_file.exists():
            with open(summary_file, 'r') as f:
                self.system_summary = json.load(f)
            
            print(f"✓ Loaded system summary")
    
    def get_building(self, building_id: str) -> EnergyPlusBuildingElectrical:
        """Get building electrical data."""
        return self.buildings.get(building_id)
    
    def get_buildings_by_type(self, building_type: str) -> List[EnergyPlusBuildingElectrical]:
        """Get all buildings of a specific type."""
        return [b for b in self.buildings.values() if b.building_type == building_type]
    
    def get_transformer_loading(self, transformer_id: str) -> Dict:
        """Get transformer loading information."""
        if transformer_id not in self.transformers:
            return {}
        
        xfm = self.transformers[transformer_id]
        return {
            'transformer_id': transformer_id,
            'rated_kva': xfm['rated_kva'],
            'current_load_kw': xfm['current_load_kw'],
            'loading_percent': xfm['loading_percent'],
            'efficiency_percent': xfm['efficiency_percent'],
            'num_buildings': xfm['num_buildings_served']
        }
    
    def generate_energyplus_objects(self) -> List[Dict]:
        """
        Generate EnergyPlus objects for all buildings.
        Returns list of IDF object dictionaries.
        """
        ep_objects = []
        
        for building in self.buildings.values():
            ep_obj = building.to_energyplus_object()
            ep_objects.append(ep_obj)
        
        return ep_objects
    
    def export_for_cosimulation(self, output_file: Path):
        """
        Export data in format suitable for co-simulation.
        
        Args:
            output_file: Path to output JSON file
        """
        cosim_data = {
            'simulation_info': {
                'tool': 'OpenDSS-EnergyPlus Interface',
                'timestamp': self.system_summary.get('timestamp', ''),
                'total_buildings': len(self.buildings)
            },
            'system_summary': self.system_summary,
            'buildings': {}
        }
        
        # Add building data
        for bldg_id, building in self.buildings.items():
            cosim_data['buildings'][bldg_id] = {
                'electrical_demand_w': building.get_electrical_demand_watts(),
                'service_voltage_v': building.service_voltage,
                'power_factor': building.power_factor,
                'voltage_pu': building.nominal_voltage_pu,
                'voltage_quality': building.voltage_quality,
                'transformer_id': building.transformer_id,
                'building_type': building.building_type
            }
        
        # Write to file
        with open(output_file, 'w') as f:
            json.dump(cosim_data, f, indent=2)
        
        print(f"✓ Co-simulation data exported to {output_file}")
    
    def print_summary(self):
        """Print interface summary."""
        print("\n" + "="*70)
        print("DISTRIBUTION SYSTEM INTERFACE - SUMMARY")
        print("="*70)
        
        # System info
        if self.system_summary:
            print(f"\nSimulation: {self.system_summary.get('simulation_name', 'N/A')}")
            print(f"Total Load: {self.system_summary.get('total_load_kw', 0):.2f} kW")
            print(f"System Losses: {self.system_summary.get('loss_percentage', 0):.2f}%")
            print(f"Substation: {self.system_summary.get('substation_name', 'N/A')}")
            print(f"Capacity: {self.system_summary.get('substation_capacity_mva', 0):.1f} MVA")
        
        # Building statistics
        print(f"\nBuildings: {len(self.buildings)}")
        
        residential = len(self.get_buildings_by_type('residential'))
        commercial = len(self.get_buildings_by_type('commercial'))
        industrial = len(self.get_buildings_by_type('industrial'))
        
        print(f"  Residential: {residential}")
        print(f"  Commercial: {commercial}")
        print(f"  Industrial: {industrial}")
        
        # Power distribution
        total_power = sum(b.rated_power_kw for b in self.buildings.values())
        avg_power = total_power / len(self.buildings) if self.buildings else 0
        
        print(f"\nTotal Building Power: {total_power:.2f} kW")
        print(f"Average per Building: {avg_power:.2f} kW")
        
        # Voltage quality
        excellent = sum(1 for b in self.buildings.values() if b.voltage_quality == 'Excellent')
        acceptable = sum(1 for b in self.buildings.values() if b.voltage_quality == 'Acceptable')
        poor = sum(1 for b in self.buildings.values() if b.voltage_quality == 'Poor')
        
        print(f"\nVoltage Quality:")
        print(f"  Excellent: {excellent} ({excellent/len(self.buildings)*100:.1f}%)")
        print(f"  Acceptable: {acceptable} ({acceptable/len(self.buildings)*100:.1f}%)")
        print(f"  Poor: {poor} ({poor/len(self.buildings)*100:.1f}%)")
        
        print("\n" + "="*70 + "\n")


def main():
    """Example usage of the interface."""
    
    print("\n" + "="*70)
    print("EXAMPLE: OpenDSS to EnergyPlus Integration")
    print("="*70 + "\n")
    
    # Initialize interface
    export_dir = Path("energyplus_interface")
    
    if not export_dir.exists():
        print(f"✗ Error: Export directory not found: {export_dir}")
        print("  Run the OpenDSS workflow first to generate data.")
        return
    
    # Create distribution system interface
    print("Initializing distribution system interface...")
    interface = DistributionSystemInterface(export_dir)
    
    # Print summary
    interface.print_summary()
    
    # Example 1: Get specific building
    print("="*70)
    print("EXAMPLE 1: Access Individual Building Data")
    print("="*70 + "\n")
    
    if interface.buildings:
        sample_id = list(interface.buildings.keys())[0]
        building = interface.get_building(sample_id)
        
        print(f"Building: {building.building_id}")
        print(f"  Type: {building.building_type}")
        print(f"  Service Voltage: {building.service_voltage} V")
        print(f"  Rated Power: {building.rated_power_kw:.2f} kW")
        print(f"  Electrical Demand: {building.get_electrical_demand_watts():.0f} W")
        print(f"  Power Factor: {building.power_factor:.3f}")
        print(f"  Voltage (pu): {building.nominal_voltage_pu:.4f}")
        print(f"  Voltage Quality: {building.voltage_quality}")
        print(f"  Transformer: {building.transformer_id}")
    
    # Example 2: Generate EnergyPlus objects
    print("\n" + "="*70)
    print("EXAMPLE 2: Generate EnergyPlus Objects")
    print("="*70 + "\n")
    
    ep_objects = interface.generate_energyplus_objects()
    print(f"Generated {len(ep_objects)} EnergyPlus objects")
    
    if ep_objects:
        sample_obj = ep_objects[0]
        print(f"\nSample EnergyPlus Object:")
        print(f"  Type: {sample_obj['object_type']}")
        print(f"  Name: {sample_obj['name']}")
        print(f"  Zone: {sample_obj['zone_name']}")
        print(f"  Design Level: {sample_obj['design_level_watts']:.0f} W")
        print(f"  Metadata: {sample_obj['metadata']}")
    
    # Example 3: Transformer analysis
    print("\n" + "="*70)
    print("EXAMPLE 3: Transformer Loading Analysis")
    print("="*70 + "\n")
    
    for xfm_id, xfm_data in list(interface.transformers.items())[:3]:
        loading_info = interface.get_transformer_loading(xfm_id)
        
        print(f"Transformer: {xfm_id}")
        print(f"  Rating: {loading_info['rated_kva']:.0f} kVA")
        print(f"  Current Load: {loading_info['current_load_kw']:.2f} kW")
        print(f"  Loading: {loading_info['loading_percent']:.1f}%")
        print(f"  Efficiency: {loading_info['efficiency_percent']:.2f}%")
        print(f"  Buildings Served: {loading_info['num_buildings']}")
        
        # Assess loading
        loading_pct = loading_info['loading_percent']
        if loading_pct < 50:
            status = "UNDERLOADED"
        elif loading_pct < 80:
            status = "OPTIMAL"
        elif loading_pct < 100:
            status = "HEAVY"
        else:
            status = "OVERLOADED"
        print(f"  Status: {status}")
        print()
    
    # Example 4: Export for co-simulation
    print("="*70)
    print("EXAMPLE 4: Export for Co-Simulation")
    print("="*70 + "\n")
    
    cosim_file = export_dir / 'energyplus_cosimulation_data.json'
    interface.export_for_cosimulation(cosim_file)
    
    # Example 5: Filter buildings by voltage quality
    print("\n" + "="*70)
    print("EXAMPLE 5: Identify Buildings with Poor Voltage")
    print("="*70 + "\n")
    
    poor_voltage = [b for b in interface.buildings.values() if b.voltage_quality == 'Poor']
    
    print(f"Buildings with poor voltage quality: {len(poor_voltage)}")
    
    if poor_voltage:
        print("\nSample buildings with voltage issues:")
        for building in poor_voltage[:5]:
            print(f"  {building.building_id}: {building.nominal_voltage_pu:.4f} pu "
                  f"(Transformer: {building.transformer_id})")
    
    print("\n" + "="*70)
    print("✓ Examples completed successfully!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
