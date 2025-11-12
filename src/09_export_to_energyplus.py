"""
To extract distribution system data from OpenDSS and create
Python class instances compatible with EnergyPlus integration.
"""

import sys
from pathlib import Path
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from opendss_energyplus_interface import (
    OpenDSSToEnergyPlusInterface,
    BuildingElectricalData,
    TransformerData,
    FeederData,
    SystemSummary
)


def export_energyplus_interface():
    """Main function to export OpenDSS data for EnergyPlus."""
    
    print("\n" + "="*70)
    print("STEP 9: Export to EnergyPlus Interface")
    print("="*70 + "\n")
    
    # Set paths
    base_dir = Path(__file__).parent.parent
    results_dir = base_dir / 'dss' / 'results'
    master_file = base_dir / 'dss' / 'Master.dss'
    output_dir = base_dir / 'energyplus_interface'
    
    # Check if results exist
    if not results_dir.exists():
        print("✗ Error: Results directory not found. Run OpenDSS analysis first.")
        return False
    
    try:
        # Create interface
        print("Creating OpenDSS to EnergyPlus interface...")
        interface = OpenDSSToEnergyPlusInterface(results_dir, master_file)
        
        # Load data from CSV results
        interface.load_from_csv_results()
        
        # Print summary report
        print("\n" + interface.generate_summary_report())
        
        # Export to JSON files
        print("Exporting data to JSON format...")
        interface.export_to_json(output_dir)
        
        # Print sample data
        print("\n" + "-"*70)
        print("SAMPLE DATA STRUCTURES")
        print("-"*70 + "\n")
        
        if interface.buildings:
            print("Sample Building (EnergyPlus Format):")
            sample = interface.buildings[0]
            ep_format = sample.to_energyplus_format()
            print(json.dumps(ep_format, indent=2))
        
        if interface.transformers:
            print("\nSample Transformer:")
            print(f"  ID: {interface.transformers[0].transformer_id}")
            print(f"  Rating: {interface.transformers[0].rated_kva} kVA")
            print(f"  Loading: {interface.transformers[0].loading_percent:.1f}%")
            print(f"  Efficiency: {interface.transformers[0].efficiency_percent:.2f}%")
            print(f"  Buildings Served: {interface.transformers[0].num_buildings_served}")
        
        # Create summary statistics
        print("\n" + "-"*70)
        print("DATA EXPORT STATISTICS")
        print("-"*70)
        
        # Building type distribution
        residential = sum(1 for b in interface.buildings if b.building_type == 'residential')
        commercial = sum(1 for b in interface.buildings if b.building_type == 'commercial')
        industrial = sum(1 for b in interface.buildings if b.building_type == 'industrial')
        
        print(f"\nBuilding Types:")
        print(f"  Residential: {residential}")
        print(f"  Commercial: {commercial}")
        print(f"  Industrial: {industrial}")
        
        # Power distribution
        total_kw = sum(b.rated_power_kw for b in interface.buildings)
        avg_kw = total_kw / len(interface.buildings) if interface.buildings else 0
        max_kw = max((b.rated_power_kw for b in interface.buildings), default=0)
        min_kw = min((b.rated_power_kw for b in interface.buildings), default=0)
        
        print(f"\nPower Distribution:")
        print(f"  Total: {total_kw:.2f} kW")
        print(f"  Average: {avg_kw:.2f} kW")
        print(f"  Min: {min_kw:.2f} kW")
        print(f"  Max: {max_kw:.2f} kW")
        
        # Voltage quality
        good_voltage = sum(1 for b in interface.buildings if 0.95 <= b.nominal_voltage_pu <= 1.05)
        voltage_quality_pct = (good_voltage / len(interface.buildings) * 100) if interface.buildings else 0
        
        print(f"\nVoltage Quality:")
        print(f"  Good Voltage (0.95-1.05 pu): {good_voltage} ({voltage_quality_pct:.1f}%)")
        
        # Transformer loading
        if interface.transformers:
            avg_loading = sum(t.loading_percent for t in interface.transformers) / len(interface.transformers)
            max_loading = max(t.loading_percent for t in interface.transformers)
            overloaded = sum(1 for t in interface.transformers if t.loading_percent > 100)
            
            print(f"\nTransformer Loading:")
            print(f"  Average: {avg_loading:.1f}%")
            print(f"  Maximum: {max_loading:.1f}%")
            print(f"  Overloaded: {overloaded}")
        
        print("\n" + "="*70)
        print("✓ EnergyPlus interface export completed successfully!")
        print(f"✓ Data files written to: {output_dir}")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error during export: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = export_energyplus_interface()
    sys.exit(0 if success else 1)
