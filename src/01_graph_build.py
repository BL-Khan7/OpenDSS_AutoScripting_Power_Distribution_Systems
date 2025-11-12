"""01_graph_build.py

Build a street graph from an OSM XML file, snap buildings to nearest street node
and synthesize a feeder by computing a shortest-path tree! Under development! still experimenting with this!!!


Outputs (written to `out_dir`):
- nodes.geojson
- streets.geojson (edges)
- buildings_connected.geojson (with nearest_node column)
- feeder_edges.geojson (LineStrings of edges used by the feeder)
"""

from pathlib import Path
from typing import Optional
import os
import geopandas as gpd
import networkx as nx
import osmnx as ox
from shapely.geometry import LineString


def build_graph_from_osm(osm_xml_path: str, out_dir: str, source_node: Optional[int] = None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading OSM graph from: {osm_xml_path}")
    # read the drivable road network from the OSM xml file
    G = ox.graph_from_xml(osm_xml_path, simplify=True)

    # Nodes and edges as GeoDataFrames
    nodes_gdf, edges_gdf = ox.graph_to_gdfs(G, nodes=True, edges=True)
    nodes_gdf.to_file(out_dir / 'nodes.geojson', driver='GeoJSON')
    edges_gdf.to_file(out_dir / 'streets.geojson', driver='GeoJSON')

    print(f"Saved {len(nodes_gdf)} nodes and {len(edges_gdf)} street edges")

    # Extract buildings from the same OSM xml and attach to nearest node
    print("Extracting building footprints from OSM XML...")
    # Use features_from_xml to get all features, then filter for buildings
    features = ox.features_from_xml(osm_xml_path)
    buildings = features[features['building'].notnull()].copy() if 'building' in features.columns else features.iloc[[]]
    if buildings.empty:
        print("Warning: no building geometries found in OSM file")
    else:
        buildings = buildings[buildings.geometry.notnull()].copy()
        buildings['centroid'] = buildings.geometry.centroid
        xs = buildings['centroid'].x.values
        ys = buildings['centroid'].y.values
        try:
            nearest = ox.distance.nearest_nodes(G, xs, ys)
        except Exception:
            nearest = ox.distance.nearest_nodes(G, ys, xs)
        buildings['nearest_node'] = nearest
        bld_out = out_dir / 'buildings_connected.geojson'
    bld_gdf = buildings.copy()
    bld_gdf = bld_gdf.drop(columns=['geometry'])
    bld_gdf = bld_gdf.set_geometry('centroid')
    bld_gdf.to_file(bld_out, driver='GeoJSON')
    print(f"Saved connected buildings: {bld_out} (count={len(bld_gdf)})")

    # Choose a source node (substation). If not provided pick the highest-degree node
    if source_node is None:
        deg = dict(G.degree())
        if len(deg) == 0:
            raise RuntimeError('Graph has no nodes')
        source_node = max(deg, key=deg.get)
        print(f"Selected source node (highest degree): {source_node}")
    else:
        print(f"Using provided source node: {source_node}")

    # Build shortest-path tree (union of shortest paths from source to each building node)
    print("Computing shortest-path tree (feeder) to all connected building nodes...")
    building_nodes = set()
    if not buildings.empty:
        building_nodes = set(int(n) for n in buildings['nearest_node'].values)

    # compute single-source shortest path tree (paths to all reachable nodes)
    try:
        all_paths = nx.single_source_dijkstra_path(G, source=source_node, weight='length')
    except Exception:
        # For multigraphs, networkx functions sometimes require conversion
        Gi = nx.Graph()
        Gi.add_nodes_from(G.nodes(data=True))
        for u, v, key, data in G.edges(keys=True, data=True):
            length = data.get('length', 1.0)
            Gi.add_edge(u, v, length=length)
        all_paths = nx.single_source_dijkstra_path(Gi, source=source_node, weight='length')

    # collect unique undirected edges used by paths to building nodes
    feeder_edge_set = set()
    for bn in building_nodes:
        path = all_paths.get(bn)
        if not path:
            # building node not reachable from source
            continue
        for a, b in zip(path[:-1], path[1:]):
            feeder_edge_set.add((int(a), int(b)))

    print(f"Feeder uses {len(feeder_edge_set)} unique edges")

    # create GeoDataFrame for feeder edges
    feeder_records = []
    # ensure nodes_gdf index are ints
    nodes_gdf.index = nodes_gdf.index.map(int)
    nodes_idx = set(nodes_gdf.index)
    for (u, v) in feeder_edge_set:
        if u in nodes_idx and v in nodes_idx:
            pu = nodes_gdf.loc[u].geometry
            pv = nodes_gdf.loc[v].geometry
            line = LineString([pu.coords[0], pv.coords[0]])
            feeder_records.append({'u': u, 'v': v, 'geometry': line})

    if feeder_records:
        feeder_gdf = gpd.GeoDataFrame(feeder_records, geometry='geometry', crs=nodes_gdf.crs)
        feeder_out = out_dir / 'feeder_edges.geojson'
        feeder_gdf.to_file(feeder_out, driver='GeoJSON')
        print(f"Saved feeder edges: {feeder_out} (count={len(feeder_gdf)})")
    else:
        print("No feeder edges generated")

    return {
        'nodes': nodes_gdf,
        'streets': edges_gdf,
        'buildings': (bld_gdf if not buildings.empty else None),
        'feeder': (feeder_gdf if feeder_records else None),
        'source_node': source_node,
    }


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description='Build street graph & synthesize feeder from OSM XML')
    p.add_argument('--osm', default='data/raw/map.osm', help='Path to OSM XML file')
    p.add_argument('--out', default='data/processed', help='Output directory for processed files')
    p.add_argument('--source', type=int, default=None, help='Optional source node id')
    args = p.parse_args()
    build_graph_from_osm(args.osm, args.out, source_node=args.source)
