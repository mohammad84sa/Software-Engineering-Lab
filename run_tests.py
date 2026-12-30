"""Run each suite in a fresh process to isolate modules named main and app."""
from pathlib import Path
import subprocess
import sys
import unittest
from lab import ROOT, PROJECTS


def suite():
    # Offline packet decoding only. Do not query host adapters during these tests.
    if ROOT.joinpath(PROJECTS[1]).resolve() == Path.cwd():
        try:
            from scapy.config import conf
        except ImportError:
            pass
        else:
            from unittest.mock import patch
            from scapy.interfaces import NetworkInterfaceDict
            conf.route_autoload = conf.route6_autoload = False
            with patch.object(NetworkInterfaceDict, "reload"), patch.object(
                    NetworkInterfaceDict, "register_provider"):
                import scapy.all
    sys.path.insert(0, str(Path.cwd()))
    tests = unittest.defaultTestLoader.discover("tests" if Path("tests").exists() else ".")
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    return int(not result.wasSuccessful() or not result.testsRun
               or ("--strict" in sys.argv and bool(result.skipped)))


if __name__ == "__main__":
    if "--suite" in sys.argv:
        raise SystemExit(suite())
    failed = []
    for folder in (*PROJECTS, "."):
        print(f"\n--- {folder if folder != '.' else 'Integration'} ---", flush=True)
        args = [sys.executable, "-B", __file__, "--suite", *sys.argv[1:]]
        if subprocess.call(args, cwd=ROOT / folder):
            failed.append(folder)
    if failed:
        print("Check:", ", ".join(failed))
    raise SystemExit(bool(failed))
