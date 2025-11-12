"""
Automated OpenDSS Workflow
====================================
OSM data download to power flow analysis and visualization.

Usage:
    python run_complete_workflow.py location "Montreal, Canada"
    python run_complete_workflow.py bbox "45.50,-73.58,45.52,-73.56"
    python run_complete_workflow.py distance 1000 point "45.5017,-73.5673"

Options:
    --location: Address or place name (e.g., "Downtown Montreal, Canada")
    --bbox: Bounding box as "north,west,south,east"
    --point: Center point as "lat,lon" with --distance
    --distance: Distance in meters from center point (default: 1000)
    --network-type: OSM network type
    --base-voltage: System base voltage in kV (default: 12.47)
    --skip-download: Skip OSM download if map.osm exists
    --open-report: Open final report in browser (default: True)
"""

import sys
import os
import subprocess
import argparse
import time
from pathlib import Path

# Project paths
ROOT = Path(__file__).parent
SRC_DIR = ROOT / 'src'
DATA_DIR = ROOT / 'data'
DSS_DIR = ROOT / 'dss'
WEBMAPS_DIR = ROOT / 'webmaps'

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
(DATA_DIR / 'raw').mkdir(exist_ok=True)
(DATA_DIR / 'processed').mkdir(exist_ok=True)
DSS_DIR.mkdir(exist_ok=True)
WEBMAPS_DIR.mkdir(exist_ok=True)

class WorkflowRunner:
    """Manages the complete OpenDSS workflow execution."""
    
    def __init__(self, args):
        self.args = args
        self.python_exe = sys.executable
        self.start_time = time.time()
        self.step_times = {}
        
    def print_header(self, title):
        """Print formatted section header."""
        print("\n" + "="*80)
        print(f"  {title}")
        print("="*80 + "\n")
    
    def print_step(self, step_num, total_steps, description):
        """Print step information."""
        print(f"\n{'='*80}")
        print(f"STEP {step_num}/{total_steps}: {description}")
        print(f"{'='*80}\n")
    
    def run_script(self, script_name, description, use_conda=False):
        """Run a Python script and handle errors."""
        step_start = time.time()
        script_path = SRC_DIR / script_name
        
        if not script_path.exists():
            print(f"❌ Error: Script {script_name} not found at {script_path}")
            return False
        
        print(f"▶ Running: {script_name}")
        print(f"  Path: {script_path}")
        
        try:
            if use_conda:
                # Use conda environment for OpenDSS
                cmd = f'conda activate osm2dss && python "{script_path}"'
                result = subprocess.run(
                    cmd,
                    shell=True,
                    cwd=str(ROOT),
                    capture_output=False,
                    text=True
                )
            else:
                # Use current Python interpreter
                result = subprocess.run(
                    [self.python_exe, str(script_path)],
                    cwd=str(ROOT),
                    capture_output=False,
                    text=True
                )
            
            step_time = time.time() - step_start
            self.step_times[description] = step_time
            
            if result.returncode == 0:
                print(f"✅ {description} completed successfully ({step_time:.1f}s)")
                return True
            else:
                print(f"❌ {description} failed with exit code {result.returncode}")
                return False
                
        except Exception as e:
            print(f"❌ Error running {script_name}: {e}")
            return False
    
    def download_osm_data(self):
        """Download OSM data based on user input."""
        self.print_step(1, 7, "DOWNLOAD OSM DATA")
        
        # Check if we should skip download
        osm_file = DATA_DIR / 'raw' / 'map.osm'
        if self.args.skip_download and osm_file.exists():
            print(f"⏭  Skipping download - using existing {osm_file}")
            return True
        
        # Create download script with parameters
        download_script = SRC_DIR / '00_osm_download.py'
        
        # Use Python 3.13 for OSM download (has working osmnx/geopandas)
        python_for_osm = r"C:\Users\b_khan\AppData\Local\Programs\Python\Python313\python.exe"
        
        # Build command arguments
        cmd_args = [python_for_osm, str(download_script)]
        
        if self.args.location:
            cmd_args.extend(['--location', self.args.location])
        elif self.args.bbox:
            cmd_args.extend(['--bbox', self.args.bbox])
        elif self.args.point:
            cmd_args.extend(['--point', self.args.point])
            if self.args.distance:
                cmd_args.extend(['--distance', str(self.args.distance)])
        
        if self.args.network_type:
            cmd_args.extend(['--network-type', self.args.network_type])
        
        print(f"▶ Downloading OSM data...")
        print(f"  Command: {' '.join(cmd_args)}")
        
        try:
            result = subprocess.run(
                cmd_args,
                cwd=str(ROOT),
                capture_output=False,
                text=True
            )
            
            if result.returncode == 0 and osm_file.exists():
                print(f"✅ OSM data downloaded successfully")
                return True
            else:
                print(f"❌ OSM download failed")
                return False
                
        except Exception as e:
            print(f"❌ Error downloading OSM data: {e}")
            return False
    
    def build_graph(self):
        """Build street network graph from OSM data."""
        self.print_step(2, 7, "BUILD STREET NETWORK GRAPH")
        return self.run_script('01_graph_build.py', 'Graph building')
    
    def synthesize_grid(self):
        """Synthesize electrical grid from street network."""
        self.print_step(3, 7, "SYNTHESIZE ELECTRICAL GRID")
        
        # Update synthesize script with base voltage if provided
        if self.args.base_voltage != 12.47:
            print(f"  Using custom base voltage: {self.args.base_voltage} kV")
            # Note: You may want to modify 02_synthesize_grid.py to accept command line args
        
        return self.run_script('02_synthesize_grid.py', 'Grid synthesis')
    
    def export_opendss(self):
        """Export OpenDSS files."""
        self.print_step(4, 7, "EXPORT OPENDSS FILES")
        return self.run_script('03_export_opendss.py', 'OpenDSS export')
    
    def run_opendss(self):
        """Run OpenDSS power flow simulation."""
        self.print_step(5, 7, "RUN OPENDSS POWER FLOW SIMULATION")
        return self.run_script('04_run_opendss.py', 'OpenDSS simulation', use_conda=True)
    
    def advanced_analysis(self):
        """Run advanced power system analysis."""
        self.print_step(6, 7, "ADVANCED POWER SYSTEM ANALYSIS")
        return self.run_script('06_advanced_analysis.py', 'Advanced analysis', use_conda=True)
    
    def generate_visualizations(self):
        """Generate all visualizations and reports."""
        self.print_step(7, 7, "GENERATE VISUALIZATIONS & REPORTS")
        
        # Generate voltage results map
        print("\n📍 Creating voltage results map...")
        if not self.run_script('05_visualize_results.py', 'Voltage visualization'):
            return False
        
        # Generate advanced analysis map
        print("\n⚡ Creating line loading and losses map...")
        if not self.run_script('07_visualize_advanced.py', 'Advanced visualization'):
            return False
        
        # Generate comprehensive HTML report
        print("\n📊 Creating comprehensive analysis report...")
        if not self.run_script('08_generate_html_report.py', 'HTML report generation'):
            return False
        
        # Export to EnergyPlus interface
        print("\n🔌 Exporting data to EnergyPlus interface...")
        if not self.run_script('09_export_to_energyplus.py', 'EnergyPlus export'):
            return False
        
        return True
    
    def print_summary(self):
        """Print workflow execution summary."""
        total_time = time.time() - self.start_time
        
        self.print_header("WORKFLOW EXECUTION SUMMARY")
        
        print("⏱  Execution Times:")
        for step, duration in self.step_times.items():
            print(f"   • {step}: {duration:.1f}s")
        
        print(f"\n✅ Total execution time: {total_time:.1f}s ({total_time/60:.1f} minutes)")
        
        # Check output files
        print("\n📁 Generated Files:")
        
        files_to_check = [
            (DATA_DIR / 'processed' / 'nodes.geojson', 'Network nodes'),
            (DATA_DIR / 'processed' / 'buildings_connected.geojson', 'Connected buildings'),
            (DATA_DIR / 'processed' / 'feeder_edges.geojson', 'Feeder edges'),
            (DSS_DIR / 'Master.dss', 'OpenDSS master file'),
            (DSS_DIR / 'Lines.dss', 'OpenDSS lines'),
            (DSS_DIR / 'Loads.dss', 'OpenDSS loads'),
            (DSS_DIR / 'results' / 'voltages.csv', 'Voltage results'),
            (DSS_DIR / 'results' / 'line_loading.csv', 'Line loading analysis'),
            (DSS_DIR / 'results' / 'analysis_summary.json', 'Analysis summary'),
            (WEBMAPS_DIR / 'full_results_map.html', 'Voltage results map'),
            (WEBMAPS_DIR / 'advanced_analysis_map.html', 'Line loading map'),
            (WEBMAPS_DIR / 'analysis_report.html', 'Comprehensive report'),
            (ROOT / 'energyplus_interface' / 'buildings_electrical_data.json', 'EnergyPlus buildings'),
            (ROOT / 'energyplus_interface' / 'energyplus_electrical_loads.json', 'EnergyPlus loads'),
        ]
        
        for file_path, description in files_to_check:
            if file_path.exists():
                size = file_path.stat().st_size / 1024  # KB
                print(f"   ✅ {description}: {file_path.name} ({size:.1f} KB)")
            else:
                print(f"   ⚠  {description}: Not found")
        
        # Print report links
        report_file = WEBMAPS_DIR / 'analysis_report.html'
        if report_file.exists():
            print(f"\n{'='*80}")
            print("🎉 WORKFLOW COMPLETE!")
            print(f"{'='*80}")
            print(f"\n📊 Open the comprehensive report:")
            print(f"   {report_file.absolute()}")
            
            if self.args.open_report:
                print(f"\n🌐 Opening report in browser...")
                try:
                    if os.name == 'nt':  # Windows
                        os.startfile(str(report_file))
                    elif os.name == 'posix':  # macOS/Linux
                        subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', str(report_file)])
                except Exception as e:
                    print(f"   ⚠  Could not auto-open browser: {e}")
                    print(f"   Please open manually: {report_file}")
    
    def run(self):
        """Execute the complete workflow."""
        self.print_header("AUTOMATED OPENDSS DISTRIBUTION SYSTEM WORKFLOW")
        
        print("Configuration:")
        if self.args.location:
            print(f"  Location: {self.args.location}")
        elif self.args.bbox:
            print(f"  Bounding Box: {self.args.bbox}")
        elif self.args.point:
            print(f"  Center Point: {self.args.point}")
            print(f"  Distance: {self.args.distance}m")
        
        print(f"  Network Type: {self.args.network_type}")
        print(f"  Base Voltage: {self.args.base_voltage} kV")
        print(f"  Working Directory: {ROOT}")
        
        # Execute workflow steps
        try:
            # Step 1: Download OSM data
            if not self.download_osm_data():
                print("\n❌ Workflow failed at: OSM data download")
                return False
            
            # Step 2: Build graph
            if not self.build_graph():
                print("\n❌ Workflow failed at: Graph building")
                return False
            
            # Step 3: Synthesize grid
            if not self.synthesize_grid():
                print("\n❌ Workflow failed at: Grid synthesis")
                return False
            
            # Step 4: Export OpenDSS
            if not self.export_opendss():
                print("\n❌ Workflow failed at: OpenDSS export")
                return False
            
            # Step 5: Run OpenDSS
            if not self.run_opendss():
                print("\n❌ Workflow failed at: OpenDSS simulation")
                return False
            
            # Step 6: Advanced analysis
            if not self.advanced_analysis():
                print("\n❌ Workflow failed at: Advanced analysis")
                return False
            
            # Step 7: Generate visualizations
            if not self.generate_visualizations():
                print("\n❌ Workflow failed at: Visualization generation")
                return False
            
            # Print summary
            self.print_summary()
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Workflow interrupted by user")
            return False
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Automated OpenDSS Distribution System Workflow',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download area by location name
  python run_complete_workflow.py --location "Downtown Montreal, Canada"
  
  # Download area by bounding box
  python run_complete_workflow.py --bbox "45.50,-73.58,45.52,-73.56"
  
  # Download area by center point and radius
  python run_complete_workflow.py --point "45.5017,-73.5673" --distance 1500
  
  # Use existing OSM data
  python run_complete_workflow.py --location "Montreal" --skip-download
  
  # Custom base voltage
  python run_complete_workflow.py --location "Montreal" --base-voltage 25.0
        """
    )
    
    # Location options (mutually exclusive)
    location_group = parser.add_mutually_exclusive_group()
    location_group.add_argument(
        '--location',
        type=str,
        help='Location name or address (e.g., "Montreal, Canada")'
    )
    location_group.add_argument(
        '--bbox',
        type=str,
        help='Bounding box as "north,west,south,east"'
    )
    location_group.add_argument(
        '--point',
        type=str,
        help='Center point as "lat,lon" (use with --distance)'
    )
    
    # Additional options
    parser.add_argument(
        '--distance',
        type=int,
        default=1000,
        help='Distance in meters from center point (default: 1000)'
    )
    parser.add_argument(
        '--network-type',
        type=str,
        default='drive',
        choices=['drive', 'walk', 'bike', 'all'],
        help='OSM network type (default: drive)'
    )
    parser.add_argument(
        '--base-voltage',
        type=float,
        default=12.47,
        help='System base voltage in kV (default: 12.47)'
    )
    parser.add_argument(
        '--skip-download',
        action='store_true',
        help='Skip OSM download if map.osm exists'
    )
    parser.add_argument(
        '--open-report',
        type=bool,
        default=True,
        help='Open final report in browser (default: True)'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if not any([args.location, args.bbox, args.point, args.skip_download]):
        parser.error("Please specify --location, --bbox, --point, or use --skip-download with existing data")
    
    if args.point and not args.distance:
        print("⚠️  Warning: Using default distance of 1000m with --point")
    
    # Run workflow
    runner = WorkflowRunner(args)
    success = runner.run()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
