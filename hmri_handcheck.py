"""
Independent check of one source-receiver path in the DGMR Geomilieu example
project (Gebied 1 - Geluid industrie, Situatie 2008, model "Actueel",
HMRI 1999 method II.8).

Path:     Koelinstallatie (Distri bv, ItemID 23)  ->  P3 "Flat Makreel" (ItemID 25)
Inputs:   read from the item properties and Rekeninstellingen in Geomilieu.
Compare:  per-source results in Geomilieu's Resultatentabel (Details,
          Gebruik groepen off, Octaafwaarden).

Transfer model (per octave band):
    Li      = Lw - Dgeo - Dlucht - Dbodem              (Dscherm, Drefl, Dveg = 0 here)
    LAeq,p  = Li - Cm - Cb,p
    Letmaal = max(L_day, L_evening + 5, L_night + 10)
"""

import math

BANDS = [31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000]


def esum(levels):
    """Energetic sum of levels in dB."""
    return 10 * math.log10(sum(10 ** (x / 10) for x in levels))


# --- Source: Koelinstallatie --------------------------------------------------
src_xy = (86992.53, 435370.76)
src_h = 8.00                                   # m above ground
Lw = [64, 76, 84, 85, 83, 79, 75, 70, 61]      # dB(A) per octave, total 89.69

# Operating hours per period (Bedrijfstijden tab)
period_hours = {"dag": 12, "avond": 4, "nacht": 8}
hours_on = {"dag": 7.928, "avond": 2.005, "nacht": 5.048}

# --- Receiver: P3 Flat Makreel ------------------------------------------------
rec_xy = (87117.47, 435387.73)
rec_h = 49.00                                  # Hoogte A; incident level (no facade reflection)

# --- Calculation settings (Rekeninstellingen) ---------------------------------
alpha_dB_per_km = [0.02, 0.07, 0.25, 0.76, 1.63, 2.86, 6.23, 19.00, 67.40]
B_default = 0.0                                # Bodemfactor, no ground areas on this path

# --- Geometry -----------------------------------------------------------------
d = math.dist(src_xy, rec_xy)                  # horizontal distance
r = math.hypot(d, rec_h - src_h)               # slant distance

# --- Geometric divergence: Dgeo = 10 log(4 pi r^2) -----------------------------
Dgeo = 10 * math.log10(4 * math.pi * r ** 2)

# --- Air absorption -----------------------------------------------------------
Dlucht = [a * r / 1000 for a in alpha_dB_per_km]

# --- Ground effect: Dbodem = Db,br + Db,ont + Db,mid ---------------------------
# Middle zone only counts when d > 30 (hb + ho)
m = 0.0 if d <= 30 * (src_h + rec_h) else 1 - 30 * (src_h + rec_h) / d
Bb = Bo = Bm = B_default


def zone_term(f, B):
    """Db,br or Db,ont for hard ground (B = 0); the a(h)-d(h) terms drop out."""
    if f <= 63:
        return -3.0
    return -1.0 + B                            # valid for B = 0 at 125-1000 Hz as well


def mid_term(f):
    if f <= 63:
        return -3.0 * m
    return 3.0 * m * (Bm - 1)


Dbodem = [zone_term(f, Bb) + zone_term(f, Bo) + mid_term(f) for f in BANDS]

# --- Meteorological correction ------------------------------------------------
# Cm = 0 when d <= 10 (hb + ho); here 10 x 57 = 570 m > d
Cm = 0.0 if d <= 10 * (src_h + rec_h) else None

# --- Immission level and period levels ----------------------------------------
Li = [Lw[i] - Dgeo - Dlucht[i] - Dbodem[i] for i in range(len(BANDS))]
Cb = {p: 10 * math.log10(period_hours[p] / hours_on[p]) for p in period_hours}
LAeq = {p: [x - Cm - Cb[p] for x in Li] for p in period_hours}

# --- Geomilieu results to compare with ----------------------------------------
geomilieu = {
    "dag":   [12.84, 26.75, 30.72, 31.66, 29.54, 25.38, 20.93, 14.24, -1.18],
    "avond": [11.64, 25.55, 29.52, 30.46, 28.34, 24.18, 19.73, 13.04, -2.38],
    "nacht": [12.64, 26.55, 30.52, 31.46, 29.34, 25.18, 20.73, 14.04, -1.38],
}

if __name__ == "__main__":
    print(f"d = {d:.2f} m, r = {r:.2f} m, Dgeo = {Dgeo:.2f} dB, m = {m}, Cm = {Cm}")
    print("Cb:", {p: round(v, 2) for p, v in Cb.items()})
    print()
    header = "band     " + "".join(f"{f:>8}" for f in BANDS) + "   dB(A)"
    for p in period_hours:
        print(f"--- {p} ---")
        print(header)
        print("own      " + "".join(f"{x:8.2f}" for x in LAeq[p]) + f"{esum(LAeq[p]):8.2f}")
        print("Geomilieu" + "".join(f"{x:8.2f}" for x in geomilieu[p]) + f"{esum(geomilieu[p]):8.2f}")
        print("diff     " + "".join(f"{a - b:8.2f}" for a, b in zip(LAeq[p], geomilieu[p])))
        print()
    own = {p: esum(LAeq[p]) for p in LAeq}
    letmaal = max(own["dag"], own["avond"] + 5, own["nacht"] + 10)
    print(f"Letmaal own = {letmaal:.2f} dB(A)   Geomilieu = 46.37 dB(A)")
