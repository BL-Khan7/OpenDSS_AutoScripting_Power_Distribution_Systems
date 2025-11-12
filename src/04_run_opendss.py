"""04_run_opendss.py

Run OpenDSS using DSS-Python(the `dss.engine` binding).
To:
attempt to use `dss.engine` (DSS-Python) and redirect the provided Master.dss, solve, and export bus voltages to CSV

"""
from pathlib import Path
import csv
import sys


def use_dss_engine(master: str, out_dir: Path):
    """Try to run using DSS-Python `dss.engine` binding.

    Returns: dict with keys: backend, success, message
    """
    try:
        import dss
    except Exception as e:
        return {"backend": "dss.engine", "success": False, "message": f"import dss failed: {e}"}

    # Try common ways to send text/commands to the engine (best-effort)
    try:
        engine = None
        if hasattr(dss, 'engine'):
            # Typical API: dss.engine.Engine()
            try:
                engine = dss.engine.Engine()
            except Exception:
                # Some builds expose a singleton or different constructor
                engine = getattr(dss.engine, 'Engine', None)
                if callable(engine):
                    engine = engine()

        if engine is None:
            return {"backend": "dss.engine", "success": False, "message": "dss.engine present but Engine() unavailable"}

        # Send redirect to the engine using a few likely method names
        sent = False
        for method in ('run_command', 'text', 'Redirect', 'command'):
            if hasattr(engine, method):
                try:
                    getattr(engine, method)(f"Redirect {master}")
                    sent = True
                    break
                except Exception:
                    # try next
                    pass

        if not sent:
            # some engines expose a `.dss` attribute or `.run` helper; try generic attribute
            if hasattr(engine, 'dss') and hasattr(engine.dss, 'text'):
                engine.dss.text(f"Redirect {master}")
                sent = True

        if not sent:
            return {"backend": "dss.engine", "success": False, "message": "Could not send Redirect command to dss.engine (unknown API)"}

        # Try to extract bus voltages using a few possible access patterns. This is best-effort.
        volt_csv = out_dir / 'voltages.csv'
        try:
            # common pattern: engine.circuit.AllBusNames / AllBusVmagPu
            names = None
            vmag = None
            # try a few attribute paths
            candidates = [
                (lambda eng: getattr(eng, 'Circuit', None) and eng.Circuit.AllBusNames()),
                (lambda eng: getattr(eng, 'circuit', None) and eng.circuit.AllBusNames()),
            ]
            for cand in candidates:
                try:
                    names = cand(engine)
                except Exception:
                    names = None
                if names:
                    break

            # Try to get voltages
            candidates_v = [
                (lambda eng: getattr(eng, 'Circuit', None) and eng.Circuit.AllBusVmagPu()),
                (lambda eng: getattr(eng, 'circuit', None) and eng.circuit.AllBusVmagPu()),
            ]
            for cand in candidates_v:
                try:
                    vmag = cand(engine)
                except Exception:
                    vmag = None
                if vmag:
                    break

            if names and vmag and len(names) == len(vmag):
                # Normalize bytes/tuples to strings
                rows = []
                for n, v in zip(names, vmag):
                    try:
                        name = n.decode() if isinstance(n, (bytes, bytearray)) else str(n)
                    except Exception:
                        name = str(n)
                    rows.append((name, float(v)))

                out_dir.mkdir(parents=True, exist_ok=True)
                with open(volt_csv, 'w', newline='', encoding='utf8') as f:
                    w = csv.writer(f)
                    w.writerow(['bus', 'vmag_pu'])
                    for r in rows:
                        w.writerow(r)

                return {"backend": "dss.engine", "success": True, "message": f"Redirected and wrote voltages to {volt_csv}"}
            else:
                return {"backend": "dss.engine", "success": True, "message": "Redirected but could not extract voltages programmatically from dss.engine (unknown attribute layout)."}
        except Exception as e:
            return {"backend": "dss.engine", "success": False, "message": f"redirected but failed extracting voltages: {e}"}

    except Exception as e:
        return {"backend": "dss.engine", "success": False, "message": f"dss.engine run failed: {e}"}


def use_opendssdirect(master: str, out_dir: Path):
    """Run using `opendssdirect` (a widely used DSS-Python binding)."""
    try:
        import opendssdirect as dss
    except Exception as e:
        return {"backend": "opendssdirect", "success": False, "message": f"import opendssdirect failed: {e}"}

    try:
        # Convert to absolute path
        master_path = Path(master).resolve()
        dss_dir = master_path.parent
        
        # Change to the dss directory so relative paths in Master work
        import os
        orig_dir = os.getcwd()
        os.chdir(str(dss_dir))
        
        try:
            # Initialize and redirect
            dss.run_command("Clear")
            result = dss.run_command(f"Redirect {master_path.name}")
            
            # Check if we have a circuit
            try:
                circuit_name = dss.Circuit.Name()
                if not circuit_name:
                    return {"backend": "opendssdirect", "success": False, "message": f"No circuit created after redirect. DSS result: {result}"}
            except Exception as e:
                return {"backend": "opendssdirect", "success": False, "message": f"No active circuit after redirect: {e}"}
        
            # Collect bus names and voltages (per-unit magnitudes)
            names = dss.Circuit.AllBusNames()
            # Try different API methods for voltages
            try:
                vmag = dss.Circuit.AllBusVmagPu()
            except AttributeError:
                try:
                    vmag = dss.Circuit.AllBusVmag()
                except AttributeError:
                    # Fallback: get from buses individually
                    vmag = []
                    for bus_name in names:
                        dss.Circuit.SetActiveBus(bus_name.decode() if isinstance(bus_name, bytes) else bus_name)
                        vmag.append(dss.Bus.puVmagAngle()[0])  # Get magnitude in pu

            # names may be bytes; convert
            rows = []
            for n, v in zip(names, vmag):
                if isinstance(n, (bytes, bytearray)):
                    try:
                        n = n.decode()
                    except Exception:
                        n = str(n)
                rows.append((n, float(v)))

            out_dir.mkdir(parents=True, exist_ok=True)
            volt_csv = out_dir / 'voltages.csv'
            with open(volt_csv, 'w', newline='', encoding='utf8') as f:
                w = csv.writer(f)
                w.writerow(['bus', 'vmag_pu'])
                for r in rows:
                    w.writerow(r)

            return {"backend": "opendssdirect", "success": True, "message": f"Redirected and wrote voltages to {volt_csv}"}
        finally:
            os.chdir(orig_dir)
    except Exception as e:
        return {"backend": "opendssdirect", "success": False, "message": f"opendssdirect run failed: {e}"}


def run_dss(master: str, out_dir: str = 'dss/results'):
    master_path = Path(master)
    if not master_path.exists():
        print(f"Master file not found: {master}")
        return 1

    out = Path(out_dir)

    # Prefer DSS-Python dss.engine
    res = use_dss_engine(str(master_path), out)
    if res.get('success'):
        print(f"Ran with backend: {res.get('backend')}. {res.get('message')}")
        return 0

    print(f"dss.engine attempt: {res.get('message')}")
    # Fallback to opendssdirect
    res2 = use_opendssdirect(str(master_path), out)
    if res2.get('success'):
        print(f"Ran with backend: {res2.get('backend')}. {res2.get('message')}")
        return 0

    print(f"Both backends failed. dss: {res.get('message')}; opendssdirect: {res2.get('message')}")
    return 2


if __name__ == '__main__':
    import argparse

    p = argparse.ArgumentParser(description='Run OpenDSS master file and export bus voltages')
    p.add_argument('--master', default='dss/Master.dss', help='Path to Master.dss')
    p.add_argument('--out', default='dss/results', help='Directory to write results (csv)')
    args = p.parse_args()
    rc = run_dss(args.master, args.out)
    sys.exit(rc)
