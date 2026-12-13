#!/usr/bin/env python3
"""Dependency-free runner for the S2 reproducibility tests."""
import importlib.util
from pathlib import Path

test_path = Path(__file__).parents[1] / "tests/test_s2_reproduce.py"
spec = importlib.util.spec_from_file_location("test_s2_reproduce", test_path)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

tests = [
    module.test_archive_qualification_and_denominators,
    module.test_relationship_lag_season_holdout_reproduction,
    module.test_ndbc_profile_and_reconstruction_limits_are_explicit,
]
for test in tests:
    test()
    print(f"PASS {test.__name__}")
print(f"{len(tests)} tests passed")
