"""
Visualize OpenDSS to EnergyPlus Class Structure

This script creates visual diagrams showing:
1. Class hierarchy and relationships
2. Data flow from OpenDSS to EnergyPlus
3. JSON export structure
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import json
from pathlib import Path


def create_class_diagram():
    """Create UML-style class diagram."""
    fig, ax = plt.subplots(figsize=(16, 12))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 12)
    ax.axis('off')
    
    # Title
    ax.text(8, 11.5, 'OpenDSS to EnergyPlus Interface - Class Structure', 
            ha='center', fontsize=16, fontweight='bold')
    
    # Color scheme
    color_main = "#22b305"
    color_data = "#fffee6"
    color_export = "#a65083"
    color_energyplus = "#30cdc0"
    
    # Main Interface Class (top)
    main_box = FancyBboxPatch((5, 9.5), 6, 1.2, boxstyle="round,pad=0.1", 
                               edgecolor="#4a647e", facecolor=color_main, linewidth=2)
    ax.add_patch(main_box)
    ax.text(8, 10.5, 'OpenDSSToEnergyPlusInterface', ha='center', fontsize=11, fontweight='bold')
    ax.text(8, 10.2, '─' * 50, ha='center', fontsize=6)
    ax.text(8, 10.0, '+ load_from_csv_results()', ha='center', fontsize=9, family='monospace')
    ax.text(8, 9.8, '+ export_to_json(output_dir)', ha='center', fontsize=9, family='monospace')
    ax.text(8, 9.6, '+ get_building_by_id(id)', ha='center', fontsize=9, family='monospace')
    
    # Data Classes (middle row)
    
    # BuildingElectricalData
    building_box = FancyBboxPatch((0.5, 6), 3.5, 2.8, boxstyle="round,pad=0.1",
                                   edgecolor='#f57c00', facecolor=color_data, linewidth=2)
    ax.add_patch(building_box)
    ax.text(2.25, 8.6, 'BuildingElectricalData', ha='center', fontsize=10, fontweight='bold')
    ax.text(2.25, 8.3, '─' * 35, ha='center', fontsize=6)
    
    building_attrs = [
        'building_id: str',
        'building_type: str',
        'service_voltage: float',
        'service_phases: int',
        'rated_power_kw: float',
        'power_factor: float',
        'nominal_voltage_pu: float',
        'transformer_id: str'
    ]
    y_pos = 8.1
    for attr in building_attrs:
        ax.text(2.25, y_pos, attr, ha='center', fontsize=7, family='monospace')
        y_pos -= 0.2
    
    ax.text(2.25, 6.5, '─' * 35, ha='center', fontsize=6)
    ax.text(2.25, 6.3, '+ to_energyplus_format()', ha='center', fontsize=8, family='monospace')
    ax.text(2.25, 6.1, '+ to_dict()', ha='center', fontsize=8, family='monospace')
    
    # TransformerData
    transformer_box = FancyBboxPatch((4.5, 6), 3.5, 2.8, boxstyle="round,pad=0.1",
                                      edgecolor='#388e3c', facecolor=color_data, linewidth=2)
    ax.add_patch(transformer_box)
    ax.text(6.25, 8.6, 'TransformerData', ha='center', fontsize=10, fontweight='bold')
    ax.text(6.25, 8.3, '─' * 35, ha='center', fontsize=6)
    
    transformer_attrs = [
        'transformer_id: str',
        'rated_kva: float',
        'loading_percent: float',
        'efficiency_percent: float',
        'total_loss_kw: float',
        'num_buildings_served: int',
        'building_ids: List[str]',
        'impedance_percent: float'
    ]
    y_pos = 8.1
    for attr in transformer_attrs:
        ax.text(6.25, y_pos, attr, ha='center', fontsize=7, family='monospace')
        y_pos -= 0.2
    
    ax.text(6.25, 6.5, '─' * 35, ha='center', fontsize=6)
    ax.text(6.25, 6.3, '+ get_loss_fraction()', ha='center', fontsize=8, family='monospace')
    ax.text(6.25, 6.1, '+ to_dict()', ha='center', fontsize=8, family='monospace')
    
    # FeederData
    feeder_box = FancyBboxPatch((8.5, 6), 3.5, 2.8, boxstyle="round,pad=0.1",
                                 edgecolor='#7b1fa2', facecolor=color_data, linewidth=2)
    ax.add_patch(feeder_box)
    ax.text(10.25, 8.6, 'FeederData', ha='center', fontsize=10, fontweight='bold')
    ax.text(10.25, 8.3, '─' * 35, ha='center', fontsize=6)
    
    feeder_attrs = [
        'line_id: str',
        'line_type: str',
        'from_bus: str',
        'to_bus: str',
        'loading_percent: float',
        'loss_kw: float',
        'conductor_type: str',
        'resistance_ohm_per_km: float'
    ]
    y_pos = 8.1
    for attr in feeder_attrs:
        ax.text(10.25, y_pos, attr, ha='center', fontsize=7, family='monospace')
        y_pos -= 0.2
    
    ax.text(10.25, 6.5, '─' * 35, ha='center', fontsize=6)
    ax.text(10.25, 6.3, '+ to_dict()', ha='center', fontsize=8, family='monospace')
    
    # SystemSummary
    summary_box = FancyBboxPatch((12.5, 6), 3.5, 2.8, boxstyle="round,pad=0.1",
                                  edgecolor='#c62828', facecolor=color_data, linewidth=2)
    ax.add_patch(summary_box)
    ax.text(14.25, 8.6, 'SystemSummary', ha='center', fontsize=10, fontweight='bold')
    ax.text(14.25, 8.3, '─' * 35, ha='center', fontsize=6)
    
    summary_attrs = [
        'total_buildings: int',
        'total_load_kw: float',
        'total_losses_kw: float',
        'loss_percentage: float',
        'min_voltage_pu: float',
        'max_voltage_pu: float',
        'substation_name: str',
        'solution_converged: bool'
    ]
    y_pos = 8.1
    for attr in summary_attrs:
        ax.text(14.25, y_pos, attr, ha='center', fontsize=7, family='monospace')
        y_pos -= 0.2
    
    ax.text(14.25, 6.5, '─' * 35, ha='center', fontsize=6)
    ax.text(14.25, 6.3, '+ to_dict()', ha='center', fontsize=8, family='monospace')
    
    # JSON Export Files (bottom)
    json_y = 3.5
    
    # Buildings JSON
    json1_box = FancyBboxPatch((0.5, json_y), 2.8, 1.2, boxstyle="round,pad=0.05",
                                edgecolor='#f57c00', facecolor=color_export, linewidth=1.5)
    ax.add_patch(json1_box)
    ax.text(1.9, json_y+0.9, 'buildings_electrical_data.json', ha='center', fontsize=8, fontweight='bold')
    ax.text(1.9, json_y+0.6, '1004 buildings', ha='center', fontsize=7, style='italic')
    ax.text(1.9, json_y+0.3, 'Array[BuildingElectricalData]', ha='center', fontsize=7, family='monospace')
    
    # Transformers JSON
    json2_box = FancyBboxPatch((3.6, json_y), 2.8, 1.2, boxstyle="round,pad=0.05",
                                edgecolor='#388e3c', facecolor=color_export, linewidth=1.5)
    ax.add_patch(json2_box)
    ax.text(5.0, json_y+0.9, 'transformers_data.json', ha='center', fontsize=8, fontweight='bold')
    ax.text(5.0, json_y+0.6, '3 transformers', ha='center', fontsize=7, style='italic')
    ax.text(5.0, json_y+0.3, 'Array[TransformerData]', ha='center', fontsize=7, family='monospace')
    
    # Feeders JSON
    json3_box = FancyBboxPatch((6.7, json_y), 2.8, 1.2, boxstyle="round,pad=0.05",
                                edgecolor='#7b1fa2', facecolor=color_export, linewidth=1.5)
    ax.add_patch(json3_box)
    ax.text(8.1, json_y+0.9, 'feeders_data.json', ha='center', fontsize=8, fontweight='bold')
    ax.text(8.1, json_y+0.6, '1718 lines', ha='center', fontsize=7, style='italic')
    ax.text(8.1, json_y+0.3, 'Array[FeederData]', ha='center', fontsize=7, family='monospace')
    
    # System Summary JSON
    json4_box = FancyBboxPatch((9.8, json_y), 2.8, 1.2, boxstyle="round,pad=0.05",
                                edgecolor='#c62828', facecolor=color_export, linewidth=1.5)
    ax.add_patch(json4_box)
    ax.text(11.2, json_y+0.9, 'system_summary.json', ha='center', fontsize=8, fontweight='bold')
    ax.text(11.2, json_y+0.6, 'System stats', ha='center', fontsize=7, style='italic')
    ax.text(11.2, json_y+0.3, 'SystemSummary', ha='center', fontsize=7, family='monospace')
    
    # EnergyPlus JSON (special)
    ep_json_box = FancyBboxPatch((12.9, json_y-0.3), 3.0, 1.8, boxstyle="round,pad=0.05",
                                  edgecolor='#1976d2', facecolor=color_energyplus, linewidth=2.5)
    ax.add_patch(ep_json_box)
    ax.text(14.4, json_y+1.2, '⭐ EnergyPlus Ready', ha='center', fontsize=9, fontweight='bold')
    ax.text(14.4, json_y+0.9, 'energyplus_electrical_loads.json', ha='center', fontsize=8, fontweight='bold')
    ax.text(14.4, json_y+0.5, 'Complete dataset formatted', ha='center', fontsize=7, style='italic')
    ax.text(14.4, json_y+0.2, 'for ElectricLoadCenter:', ha='center', fontsize=7, style='italic')
    ax.text(14.4, json_y-0.05, 'Distribution objects', ha='center', fontsize=7, style='italic')
    
    # EnergyPlus Platform (bottom)
    ep_box = FancyBboxPatch((3, 0.5), 10, 1.5, boxstyle="round,pad=0.1",
                             edgecolor='#0d47a1', facecolor=color_energyplus, linewidth=3)
    ax.add_patch(ep_box)
    ax.text(8, 1.7, '🏢 Your EnergyPlus Python Platform', ha='center', fontsize=12, fontweight='bold')
    ax.text(8, 1.35, 'Consumes JSON data for building energy simulations', ha='center', fontsize=9)
    ax.text(8, 1.05, 'Uses: Building loads • Service voltages • Transformer constraints', ha='center', fontsize=8)
    ax.text(8, 0.75, 'Creates: IDF objects • Energy models • Co-simulation interfaces', ha='center', fontsize=8)
    
    # Arrows - Main interface to data classes
    arrow1 = FancyArrowPatch((8, 9.5), (2.25, 8.8), arrowstyle='->', lw=2, color='#1976d2',
                              connectionstyle="arc3,rad=0.3")
    ax.add_patch(arrow1)
    
    arrow2 = FancyArrowPatch((8, 9.5), (6.25, 8.8), arrowstyle='->', lw=2, color='#1976d2')
    ax.add_patch(arrow2)
    
    arrow3 = FancyArrowPatch((8, 9.5), (10.25, 8.8), arrowstyle='->', lw=2, color='#1976d2',
                              connectionstyle="arc3,rad=-0.3")
    ax.add_patch(arrow3)
    
    arrow4 = FancyArrowPatch((8, 9.5), (14.25, 8.8), arrowstyle='->', lw=2, color='#1976d2',
                              connectionstyle="arc3,rad=-0.5")
    ax.add_patch(arrow4)
    
    # Arrows - Data classes to JSON
    arrow5 = FancyArrowPatch((2.25, 6), (1.9, 4.7), arrowstyle='->', lw=1.5, color='#f57c00')
    ax.add_patch(arrow5)
    
    arrow6 = FancyArrowPatch((6.25, 6), (5.0, 4.7), arrowstyle='->', lw=1.5, color='#388e3c')
    ax.add_patch(arrow6)
    
    arrow7 = FancyArrowPatch((10.25, 6), (8.1, 4.7), arrowstyle='->', lw=1.5, color='#7b1fa2')
    ax.add_patch(arrow7)
    
    arrow8 = FancyArrowPatch((14.25, 6), (11.2, 4.7), arrowstyle='->', lw=1.5, color='#c62828')
    ax.add_patch(arrow8)
    
    # Arrow - All JSON to EnergyPlus JSON
    arrow9 = FancyArrowPatch((8, 3.5), (14.4, 3.5), arrowstyle='->', lw=2.5, color='#1976d2',
                              connectionstyle="arc3,rad=0.5")
    ax.add_patch(arrow9)
    ax.text(11, 3.8, 'Combines all data', ha='center', fontsize=7, color='#1976d2', fontweight='bold')
    
    # Arrow - EnergyPlus JSON to Platform
    arrow10 = FancyArrowPatch((14.4, 3.2), (8, 2), arrowstyle='->', lw=3, color='#0d47a1')
    ax.add_patch(arrow10)
    ax.text(11.5, 2.7, 'Load into platform', ha='center', fontsize=8, color='#0d47a1', fontweight='bold')
    
    # Data counts annotation
    ax.text(0.3, 5.3, 'Data Counts:', fontsize=9, fontweight='bold')
    ax.text(0.3, 5.0, '• 1,004 buildings', fontsize=8)
    ax.text(0.3, 4.7, '• 3 transformers', fontsize=8)
    ax.text(0.3, 4.4, '• 1,718 lines', fontsize=8)
    ax.text(0.3, 4.1, '• 7,072.5 kW load', fontsize=8)
    ax.text(0.3, 3.8, '• 0.60% losses', fontsize=8, color='green')
    
    plt.tight_layout()
    plt.savefig('energyplus_interface/class_structure_diagram.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: class_structure_diagram.png")
    return fig


def create_data_flow_diagram():
    """Create data flow diagram from OpenDSS to EnergyPlus."""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Title
    ax.text(7, 9.5, 'Data Flow: OpenDSS → EnergyPlus', 
            ha='center', fontsize=16, fontweight='bold')
    
    # Colors
    color_input = '#e3f2fd'
    color_process = '#fff9c4'
    color_class = '#f3e5f5'
    color_output = '#e8f5e9'
    
    # Step 1: OpenDSS Results (top)
    step1_box = FancyBboxPatch((1, 7.5), 3, 1.5, boxstyle="round,pad=0.1",
                                edgecolor='#1565c0', facecolor=color_input, linewidth=2)
    ax.add_patch(step1_box)
    ax.text(2.5, 8.7, '1️⃣ OpenDSS Results', ha='center', fontsize=11, fontweight='bold')
    ax.text(2.5, 8.4, 'CSV Files:', ha='center', fontsize=9)
    ax.text(2.5, 8.15, '• load_details.csv', ha='center', fontsize=8, family='monospace')
    ax.text(2.5, 7.95, '• voltage_analysis.csv', ha='center', fontsize=8, family='monospace')
    ax.text(2.5, 7.75, '• line_loading.csv', ha='center', fontsize=8, family='monospace')
    
    # Step 2: Interface Processing
    step2_box = FancyBboxPatch((5, 7.5), 4, 1.5, boxstyle="round,pad=0.1",
                                edgecolor='#f57f17', facecolor=color_process, linewidth=2)
    ax.add_patch(step2_box)
    ax.text(7, 8.7, '2️⃣ Interface Processing', ha='center', fontsize=11, fontweight='bold')
    ax.text(7, 8.35, 'OpenDSSToEnergyPlusInterface', ha='center', fontsize=9, family='monospace')
    ax.text(7, 8.05, 'load_from_csv_results()', ha='center', fontsize=9, family='monospace')
    ax.text(7.7, 7.8, '⟶ Parse CSV', ha='left', fontsize=8)
    
    # Step 3: Python Classes
    step3_box = FancyBboxPatch((10, 7.5), 3.5, 1.5, boxstyle="round,pad=0.1",
                                edgecolor='#6a1b9a', facecolor=color_class, linewidth=2)
    ax.add_patch(step3_box)
    ax.text(11.75, 8.7, '3️⃣ Python Classes', ha='center', fontsize=11, fontweight='bold')
    ax.text(11.75, 8.35, 'BuildingElectricalData', ha='center', fontsize=8, family='monospace')
    ax.text(11.75, 8.1, 'TransformerData', ha='center', fontsize=8, family='monospace')
    ax.text(11.75, 7.85, 'FeederData', ha='center', fontsize=8, family='monospace')
    ax.text(11.75, 7.6, 'SystemSummary', ha='center', fontsize=8, family='monospace')
    
    # Arrows between steps 1-2-3
    arrow1 = FancyArrowPatch((4, 8.25), (5, 8.25), arrowstyle='->', lw=2.5, color='#1565c0')
    ax.add_patch(arrow1)
    
    arrow2 = FancyArrowPatch((9, 8.25), (10, 8.25), arrowstyle='->', lw=2.5, color='#f57f17')
    ax.add_patch(arrow2)
    
    # Middle section: Data transformation examples
    ax.text(7, 6.7, 'Data Transformation Examples:', ha='center', fontsize=10, fontweight='bold')
    
    # Example 1: Building
    ex1_box = FancyBboxPatch((0.5, 4.8), 4, 1.5, boxstyle="round,pad=0.05",
                              edgecolor='#e65100', facecolor='#fff3e0', linewidth=1)
    ax.add_patch(ex1_box)
    ax.text(2.5, 6.1, 'Example: Building Data', ha='center', fontsize=9, fontweight='bold')
    ax.text(0.7, 5.8, 'CSV Input:', ha='left', fontsize=8, fontweight='bold')
    ax.text(0.7, 5.55, 'load,bus,kw,kvar,pf', ha='left', fontsize=7, family='monospace')
    ax.text(0.7, 5.35, 'load_47175588,bldg_47175588,8.0,2.63,0.95', ha='left', fontsize=7, family='monospace')
    ax.text(0.7, 5.0, '⬇️', ha='left', fontsize=10)
    ax.text(0.7, 4.85, 'building.building_id = "47175588"', ha='left', fontsize=7, family='monospace')
    
    # Example 2: Voltage
    ex2_box = FancyBboxPatch((5, 4.8), 4, 1.5, boxstyle="round,pad=0.05",
                              edgecolor='#2e7d32', facecolor='#f1f8e9', linewidth=1)
    ax.add_patch(ex2_box)
    ax.text(7, 6.1, 'Example: Voltage Quality', ha='center', fontsize=9, fontweight='bold')
    ax.text(5.2, 5.8, 'CSV Input:', ha='left', fontsize=8, fontweight='bold')
    ax.text(5.2, 5.55, 'bus,voltage_pu', ha='left', fontsize=7, family='monospace')
    ax.text(5.2, 5.35, 'bldg_47175588,1.0493', ha='left', fontsize=7, family='monospace')
    ax.text(5.2, 5.0, '⬇️', ha='left', fontsize=10)
    ax.text(5.2, 4.85, 'building.nominal_voltage_pu = 1.0493', ha='left', fontsize=7, family='monospace')
    
    # Example 3: Transformer
    ex3_box = FancyBboxPatch((9.5, 4.8), 4, 1.5, boxstyle="round,pad=0.05",
                              edgecolor='#283593', facecolor='#e8eaf6', linewidth=1)
    ax.add_patch(ex3_box)
    ax.text(11.5, 6.1, 'Example: Transformer', ha='center', fontsize=9, fontweight='bold')
    ax.text(9.7, 5.8, 'Calculated from loads:', ha='left', fontsize=8, fontweight='bold')
    ax.text(9.7, 5.55, 'total_kw = 6584.0', ha='left', fontsize=7, family='monospace')
    ax.text(9.7, 5.35, 'buildings = 963', ha='left', fontsize=7, family='monospace')
    ax.text(9.7, 5.0, '⬇️', ha='left', fontsize=10)
    ax.text(9.7, 4.85, 'xfm.loading_percent = 277.2', ha='left', fontsize=7, family='monospace')
    
    # Step 4: JSON Export
    step4_box = FancyBboxPatch((3, 3), 8, 1.3, boxstyle="round,pad=0.1",
                                edgecolor='#2e7d32', facecolor=color_output, linewidth=2)
    ax.add_patch(step4_box)
    ax.text(7, 3.9, '4️⃣ JSON Export', ha='center', fontsize=11, fontweight='bold')
    ax.text(7, 3.55, 'export_to_json()', ha='center', fontsize=9, family='monospace')
    ax.text(7, 3.25, '→ 5 JSON files created in energyplus_interface/', ha='center', fontsize=8)
    
    # Arrow to JSON
    arrow3 = FancyArrowPatch((7, 4.8), (7, 4.3), arrowstyle='->', lw=2.5, color='#2e7d32')
    ax.add_patch(arrow3)
    
    # Step 5: EnergyPlus Integration
    step5_box = FancyBboxPatch((2, 0.8), 10, 1.6, boxstyle="round,pad=0.1",
                                edgecolor='#0d47a1', facecolor='#e3f2fd', linewidth=3)
    ax.add_patch(step5_box)
    ax.text(7, 2.1, '5️⃣ EnergyPlus Integration', ha='center', fontsize=12, fontweight='bold')
    ax.text(7, 1.75, 'Load JSON in your Python platform:', ha='center', fontsize=9)
    ax.text(3, 1.5, '• Create IDF objects', ha='left', fontsize=8)
    ax.text(3, 1.3, '• Apply electrical constraints', ha='left', fontsize=8)
    ax.text(3, 1.1, '• Set up co-simulation', ha='left', fontsize=8)
    ax.text(8, 1.5, '• Map building IDs', ha='left', fontsize=8)
    ax.text(8, 1.3, '• Configure loads', ha='left', fontsize=8)
    ax.text(8, 1.1, '• Monitor voltage quality', ha='left', fontsize=8)
    
    # Arrow to EnergyPlus
    arrow4 = FancyArrowPatch((7, 3), (7, 2.4), arrowstyle='->', lw=3, color='#0d47a1')
    ax.add_patch(arrow4)
    
    # Side annotation
    ax.text(0.3, 3.5, 'Data Preservation:', fontsize=8, fontweight='bold')
    ax.text(0.3, 3.2, '✓ All building IDs preserved', fontsize=7)
    ax.text(0.3, 2.95, '✓ Voltage profiles maintained', fontsize=7)
    ax.text(0.3, 2.7, '✓ Transformer connections', fontsize=7)
    ax.text(0.3, 2.45, '✓ Power flow results', fontsize=7)
    ax.text(0.3, 2.2, '✓ System statistics', fontsize=7)
    
    plt.tight_layout()
    plt.savefig('energyplus_interface/data_flow_diagram.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: data_flow_diagram.png")
    return fig


def create_json_structure_diagram():
    """Create diagram showing JSON file structure."""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Title
    ax.text(7, 9.5, 'JSON Export Structure', 
            ha='center', fontsize=16, fontweight='bold')
    
    # Load actual JSON to show structure
    try:
        with open('energyplus_interface/energyplus_electrical_loads.json', 'r') as f:
            ep_data = json.load(f)
        
        # Main structure
        main_box = FancyBboxPatch((1, 6.5), 12, 2.5, boxstyle="round,pad=0.1",
                                   edgecolor='#1565c0', facecolor='#e3f2fd', linewidth=2)
        ax.add_patch(main_box)
        ax.text(7, 8.7, 'energyplus_electrical_loads.json', ha='center', fontsize=12, fontweight='bold')
        ax.text(7, 8.4, '(Main EnergyPlus integration file)', ha='center', fontsize=9, style='italic')
        
        # Metadata section
        meta_box = FancyBboxPatch((1.5, 7), 5, 0.8, boxstyle="round,pad=0.05",
                                   edgecolor='#f57f17', facecolor='#fff9c4', linewidth=1)
        ax.add_patch(meta_box)
        ax.text(4, 7.65, '"metadata": {', ha='center', fontsize=9, family='monospace', fontweight='bold')
        ax.text(4, 7.4, f'  "total_buildings": {ep_data["metadata"]["total_buildings"]},', ha='center', fontsize=8, family='monospace')
        ax.text(4, 7.15, '  "system_summary": {...}', ha='center', fontsize=8, family='monospace')
        
        # Building data section
        bldg_box = FancyBboxPatch((7, 7), 5.5, 0.8, boxstyle="round,pad=0.05",
                                   edgecolor='#388e3c', facecolor='#e8f5e9', linewidth=1)
        ax.add_patch(bldg_box)
        ax.text(9.75, 7.65, '"building_electrical_data": [', ha='center', fontsize=9, family='monospace', fontweight='bold')
        ax.text(9.75, 7.4, f'  {len(ep_data["building_electrical_data"])} buildings with electrical data', ha='center', fontsize=8)
        ax.text(9.75, 7.15, '  {...}, {...}, {...}, ...', ha='center', fontsize=8, family='monospace')
        
        # Sample building structure (expanded)
        sample_box = FancyBboxPatch((0.5, 3.5), 6, 2.8, boxstyle="round,pad=0.1",
                                     edgecolor='#f57c00', facecolor='#fff3e0', linewidth=2)
        ax.add_patch(sample_box)
        ax.text(3.5, 6.1, 'Sample Building Object', ha='center', fontsize=10, fontweight='bold')
        
        sample = ep_data["building_electrical_data"][0]
        sample_fields = [
            f'"Name": "{sample["Name"]}",',
            '"Generator_Operation_Scheme_Type": "Baseload",',
            f'"Demand_Limit...": {sample["Demand_Limit_Scheme_Purchased_Electric_Demand_Limit"]},',
            f'"Track_Meter_...": "{sample["Track_Meter_Scheme_Meter_Name"]}",',
            '"Electrical_Buss_Type": "AlternatingCurrent",',
            '"_metadata": {',
            f'  "building_type": "{sample["_metadata"]["building_type"]}",',
            f'  "service_voltage": {sample["_metadata"]["service_voltage"]},',
            f'  "transformer": "{sample["_metadata"]["transformer"]}",',
            f'  "power_factor": {sample["_metadata"]["power_factor"]:.3f}',
            '}'
        ]
        
        y_pos = 5.8
        for field in sample_fields:
            ax.text(3.5, y_pos, field, ha='center', fontsize=7, family='monospace')
            y_pos -= 0.2
        
        # Other JSON files (right side)
        other_y = 5.5
        
        # Buildings JSON
        json1 = FancyBboxPatch((7.5, other_y), 2.8, 0.8, boxstyle="round,pad=0.05",
                                edgecolor='#f57c00', facecolor='#fff3e0', linewidth=1)
        ax.add_patch(json1)
        ax.text(8.9, other_y+0.55, 'buildings_electrical_data.json', ha='center', fontsize=8, fontweight='bold')
        ax.text(8.9, other_y+0.3, 'Raw building data', ha='center', fontsize=7)
        ax.text(8.9, other_y+0.05, 'Array of 1004 objects', ha='center', fontsize=7, style='italic')
        
        # Transformers JSON
        json2 = FancyBboxPatch((10.6, other_y), 2.8, 0.8, boxstyle="round,pad=0.05",
                                edgecolor='#388e3c', facecolor='#e8f5e9', linewidth=1)
        ax.add_patch(json2)
        ax.text(12.0, other_y+0.55, 'transformers_data.json', ha='center', fontsize=8, fontweight='bold')
        ax.text(12.0, other_y+0.3, 'Transformer performance', ha='center', fontsize=7)
        ax.text(12.0, other_y+0.05, 'Array of 3 objects', ha='center', fontsize=7, style='italic')
        
        # Feeders JSON
        json3 = FancyBboxPatch((7.5, other_y-1.2), 2.8, 0.8, boxstyle="round,pad=0.05",
                                edgecolor='#7b1fa2', facecolor='#f3e5f5', linewidth=1)
        ax.add_patch(json3)
        ax.text(8.9, other_y-0.65, 'feeders_data.json', ha='center', fontsize=8, fontweight='bold')
        ax.text(8.9, other_y-0.9, 'Line loading & losses', ha='center', fontsize=7)
        ax.text(8.9, other_y-1.15, 'Array of 1718 objects', ha='center', fontsize=7, style='italic')
        
        # System Summary JSON
        json4 = FancyBboxPatch((10.6, other_y-1.2), 2.8, 0.8, boxstyle="round,pad=0.05",
                                edgecolor='#c62828', facecolor='#ffebee', linewidth=1)
        ax.add_patch(json4)
        ax.text(12.0, other_y-0.65, 'system_summary.json', ha='center', fontsize=8, fontweight='bold')
        ax.text(12.0, other_y-0.9, 'System-wide stats', ha='center', fontsize=7)
        ax.text(12.0, other_y-1.15, 'Single object', ha='center', fontsize=7, style='italic')
        
        # Key features box
        features_box = FancyBboxPatch((0.5, 0.5), 6, 2.5, boxstyle="round,pad=0.1",
                                       edgecolor='#1976d2', facecolor='#e3f2fd', linewidth=2)
        ax.add_patch(features_box)
        ax.text(3.5, 2.8, 'Key JSON Features', ha='center', fontsize=10, fontweight='bold')
        
        features = [
            '✓ Human-readable format',
            '✓ Complete electrical data per building',
            '✓ EnergyPlus-compatible naming',
            '✓ Metadata for context',
            '✓ All IDs preserved from OpenDSS',
            '✓ Ready for direct Python import',
            '✓ Compatible with IDF generation',
            '✓ Suitable for co-simulation'
        ]
        
        y_pos = 2.5
        for feature in features:
            ax.text(3.5, y_pos, feature, ha='center', fontsize=8)
            y_pos -= 0.23
        
        # Usage example
        usage_box = FancyBboxPatch((7, 0.5), 6.5, 2.5, boxstyle="round,pad=0.1",
                                    edgecolor='#388e3c', facecolor='#e8f5e9', linewidth=2)
        ax.add_patch(usage_box)
        ax.text(10.25, 2.8, 'Python Usage Example', ha='center', fontsize=10, fontweight='bold')
        
        usage_code = [
            'import json',
            '',
            'with open("energyplus_electrical_loads.json") as f:',
            '    data = json.load(f)',
            '',
            '# Access buildings',
            'for building in data["building_electrical_data"]:',
            '    name = building["Name"]',
            '    demand = building["Demand_Limit..."]',
            '    metadata = building["_metadata"]',
            '    ',
            '    # Use in your EnergyPlus platform',
            '    create_idf_object(name, demand, metadata)'
        ]
        
        y_pos = 2.5
        for line in usage_code:
            ax.text(7.3, y_pos, line, ha='left', fontsize=7, family='monospace')
            y_pos -= 0.16
        
    except FileNotFoundError:
        ax.text(7, 5, 'Run OpenDSS workflow first to generate JSON files', 
                ha='center', fontsize=12, color='red')
    
    plt.tight_layout()
    plt.savefig('energyplus_interface/json_structure_diagram.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: json_structure_diagram.png")
    return fig


def main():
    """Generate all visualizations."""
    print("\n" + "="*70)
    print("GENERATING CLASS STRUCTURE VISUALIZATIONS")
    print("="*70 + "\n")
    
    # Create output directory
    Path("energyplus_interface").mkdir(exist_ok=True)
    
    # Generate diagrams
    print("Creating class structure diagram...")
    fig1 = create_class_diagram()
    plt.close(fig1)
    
    print("\nCreating data flow diagram...")
    fig2 = create_data_flow_diagram()
    plt.close(fig2)
    
    print("\nCreating JSON structure diagram...")
    fig3 = create_json_structure_diagram()
    plt.close(fig3)
    
    print("\n" + "="*70)
    print("✓ All visualizations created successfully!")
    print("="*70)
    print("\nGenerated files:")
    print("  1. energyplus_interface/class_structure_diagram.png")
    print("  2. energyplus_interface/data_flow_diagram.png")
    print("  3. energyplus_interface/json_structure_diagram.png")
    print("\nOpen these files to view the class structure and data flow.")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
