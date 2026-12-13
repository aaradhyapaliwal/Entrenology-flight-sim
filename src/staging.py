"""
staging.py - Tsiolkovsky rocket equation and multi-stage mass sizing.
"""
import math

G0 = 9.80665  # Earth standard surface gravity (m/s^2)


def delta_v(isp: float, m_start: float, m_final: float) -> float:
    """
    Tsiolkovsky Rocket Equation (1903):
        Delta-v = Isp * g0 * ln(m_start / m_final)
    """
    if m_final <= 0 or m_start < m_final:
        raise ValueError("m_start must be greater than m_final and m_final > 0")
    return isp * G0 * math.log(m_start / m_final)


def stage_masses(dv: float, isp: float, eps: float, payload: float):
    """
    Calculates required stage mass (structure + propellant) for a given delta_v.
    """
    r = math.exp(dv / (isp * G0))
    denom = 1.0 - eps * r
    if denom <= 0:
        return None
    m0 = payload * r * (1.0 - eps) / denom
    return m0 - payload


def two_stage_total_mass(dv_total: float, isp1: float, isp2: float,
                         eps1: float, eps2: float, payload: float, split: float):
    """
    Calculates total lift-off mass for a 2-stage rocket.
    """
    s2 = stage_masses(dv_total * split, isp2, eps2, payload)
    if s2 is None:
        return None
    s1 = stage_masses(dv_total * (1.0 - split), isp1, eps1, payload + s2)
    if s1 is None:
        return None
    return payload + s2 + s1


def find_best_split(dv_total: float, isp1: float, isp2: float,
                    eps1: float, eps2: float, payload: float):
    """
    Searches for optimal delta-v split between stage 1 and stage 2.
    """
    best = None
    for percent in range(5, 96):
        split = percent / 100.0
        m = two_stage_total_mass(dv_total, isp1, isp2, eps1, eps2, payload, split)
        if m is not None:
            if best is None or m < best[1]:
                best = (split, m)
    return best


if __name__ == "__main__":
    dv_target = 9400.0
    payload_kg = 1000.0

    print("--- Single Stage vs Two Stage Analysis ---")
    single = stage_masses(dv_target, isp=311, eps=0.06, payload=payload_kg)
    if single is None:
        print("Single stage (Isp 311s, 6% structure): IMPOSSIBLE")
    else:
        print(f"Single stage: {single/1000:.1f} tonnes")

    split, mass = find_best_split(dv_target, isp1=282, isp2=348,eps1=0.06, eps2=0.08, payload=payload_kg)
    print(f"Two stages (282s / 348s):")
    print(f"  Best split: {split*100:.0f}% of delta-v in stage 2")
    print(f"  Total lift-off mass: {mass/1000:.1f} tonnes per tonne of payload")
