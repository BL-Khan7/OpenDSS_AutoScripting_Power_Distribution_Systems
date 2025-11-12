# OpenDSS_AutoScripting_Power_Distribution_Systems
This repo try to automates the workflow for creating distribution systems feeders for the areas of Montreal-based on the electrical catalogue data available publicly by HQ.

#  Automated OpenDSS Workflow!

Main Script: `run_complete_workflow.py`

This is the **master script** that automates the entire workflow

```bash
# Single command to run!
python run_complete_workflow.py --location "Area Name"
```

### Step-by-Step:
```
1.  OSM Data Download
    Downloads street network and buildings from OpenStreetMap
   
2.  Graph Building (01_graph_build.py)
    Creates networkx graph from OSM data
   
3. Grid Synthesis (02_synthesize_grid.py)
    Generates distribution feeder (radial tree)
    Assigns loads to buildings
    Calculates line parameters
   
4.  OpenDSS Export (03_export_opendss.py)
    Creates Master.dss, Lines.dss, Loads.dss, LineCodes.dss
   
5. Powerflow Simulation (04_run_opendss.py)
    Runs OpenDSS solver (Python 3.10 conda env)
    Exports voltages.csv
   
6. Advanced Analysis (06_advanced_analysis.py)
    Line loading analysis
    Power loss calculations
    Voltage profile statistics
    Exports: line_loading.csv, voltage_analysis.csv, load_details.csv
   
7.  Visualization Generation
    05_visualize_results.py → Voltage map
    07_visualize_advanced.py → Line loading map
    08_generate_html_report.py → Comprehensive report
```
System Overview:
   579 buses analyzed
   578 distribution lines
   814 loads (8,244 kW total)
   Base voltage: 12.47 kV

Performance Metrics:
  Voltage range: 0.9966 - 0.9977 pu (EXCELLENT)
  Average line loading: 7.4% (lightly loaded)
  Max line loading: 128.6% (9 lines overloaded)
  Total losses: 2.38 kW (0.03% - very low!)

Status: NEEDS ATTENTION
   9 overloaded lines require conductor upgrades
```

Interactive Features
Voltage Results Map:
- Green nodes = healthy voltage
- Red nodes = voltage violations
- Click nodes to see exact voltage

Line Loading Map:
- Green lines = lightly loaded (<40%)
- Yellow/Orange = moderate/heavy (40-80%)
- Red lines = overloaded (>100%)
- Click lines to see current, capacity, power flow

Comprehensive Report:
- System overview with key metrics
- Voltage profile analysis
- Line loading distribution charts
- Top 10 most loaded lines
- Top 10 lossy lines
- Top 15 largest loads
- Direct links to interactive maps

Manual Execution (Optional)

If you want to run steps individually for debugging:

```bash
# Step 1: Download OSM (if needed)
python src/00_osm_download.py --location "Montreal, Canada"

# Step 2: Build graph
python src/01_graph_build.py

# Step 3: Synthesize grid
python src/02_synthesize_grid.py

# Step 4: Export OpenDSS
python src/03_export_opendss.py

# Step 5: Run OpenDSS (needs Python 3.10 conda env)
conda activate osm2dss
python src/04_run_opendss.py

# Step 6: Visualizations
python src/05_visualize_results.py

```

Command Line Options

```bash
--location "Place Name"       # Location to download
--bbox "N,W,S,E"             # Bounding box coordinates
--open-report True           # Auto-open browser (default)
```


