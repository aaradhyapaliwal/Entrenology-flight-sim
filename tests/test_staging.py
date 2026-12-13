import pytest
from src.staging import delta_v, stage_masses, two_stage_total_mass

def test_delta_v():
    dv = delta_v(300.0, 2000.0, 1000.0)
    assert abs(dv - 2038.5) < 1.0

def test_stage_impossible():
    res = stage_masses(dv=15000.0, isp=300.0, eps=0.1, payload=1000.0)
    assert res is None

def test_two_stage_mass():
    total_m = two_stage_total_mass(9400.0, 282.0, 348.0, 0.06, 0.08, 1000.0, 0.58)
    assert total_m is not None
    assert 38000 < total_m < 41000