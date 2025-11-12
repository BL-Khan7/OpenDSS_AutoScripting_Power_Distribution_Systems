
from pathlib import Path
import osmnx as ox
import geopandas as gpd
import argparse


def download_area(place_name: str, out_dir: str, network_type: str = 'drive'):
    """Download by place name."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"📍 Downloading OSM data for: {place_name}")
    print(f"   Network type: {network_type}")
    
    try:
        # Download street network
        G = ox.graph_from_place(place_name, network_type=network_type)
        
        # Save as OSM XML for compatibility
        osm_file = out_dir / 'map.osm'
        ox.save_graph_xml(G, filepath=osm_file)
        
        print(f"✅ Downloaded {len(G.nodes)} nodes, {len(G.edges)} edges")
        print(f"   Saved to: {osm_file}")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def download_by_bbox(north, south, east, west, out_dir: str, network_type: str = 'drive'):
    """Download by bounding box."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📍 Downloading OSM data for bounding box:")
    print(f"   North: {north}, South: {south}, East: {east}, West: {west}")
    print(f"   Network type: {network_type}")
    
    try:
        # OSMnx v1.x uses bbox as (north, south, east, west)
        G = ox.graph_from_bbox(bbox=(north, south, east, west), network_type=network_type)
        
        osm_file = out_dir / 'map.osm'
        ox.save_graph_xml(G, filepath=osm_file)
        
        print(f"✅ Downloaded {len(G.nodes)} nodes, {len(G.edges)} edges")
        print(f"   Saved to: {osm_file}")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def download_by_point(lat, lon, distance, out_dir: str, network_type: str = 'drive'):
    """Download by center point and distance."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📍 Downloading OSM data around point:")
    print(f"   Center: ({lat}, {lon})")
    print(f"   Distance: {distance}m")
    print(f"   Network type: {network_type}")
    
    try:
        G = ox.graph_from_point((lat, lon), dist=distance, network_type=network_type)
        
        osm_file = out_dir / 'map.osm'
        ox.save_graph_xml(G, filepath=osm_file)
        
        print(f"✅ Downloaded {len(G.nodes)} nodes, {len(G.edges)} edges")
        print(f"   Saved to: {osm_file}")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Download OpenStreetMap data')
    
    # Location options
    p.add_argument('--place', '--location', type=str, help='Location name or address')
    p.add_argument('--bbox', type=str, help='Bounding box as "north,west,south,east"')
    p.add_argument('--point', type=str, help='Center point as "lat,lon"')
    p.add_argument('--distance', type=int, default=1000, help='Distance in meters (for point)')
    p.add_argument('--network-type', type=str, default='drive',
                   choices=['drive', 'walk', 'bike', 'all'],
                   help='Network type to download')
    p.add_argument('--out', default='data/raw', help='Output directory')
    
    args = p.parse_args()
    
    # Download based on input method
    success = False
    if args.place:
        success = download_area(args.place, args.out, args.network_type)
    elif args.bbox:
        coords = [float(x.strip()) for x in args.bbox.split(',')]
        if len(coords) != 4:
            print("❌ Error: bbox must be 'north,west,south,east'")
        else:
            north, west, south, east = coords
            success = download_by_bbox(north, south, east, west, args.out, args.network_type)
    elif args.point:
        coords = [float(x.strip()) for x in args.point.split(',')]
        if len(coords) != 2:
            print("❌ Error: point must be 'lat,lon'")
        else:
            lat, lon = coords
            success = download_by_point(lat, lon, args.distance, args.out, args.network_type)
    else:
        print("❌ Error: Must specify --place, --bbox, or --point")
    
    import sys
    sys.exit(0 if success else 1)
