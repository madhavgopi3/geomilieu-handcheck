# geomilieu-handcheck

[Read the complete report](https://github.com/madhavgopi3/geomilieu-handcheck/blob/main/Review%20and%20independent%20verification%20of%20an%20industrial%20noise%20model.pdf)

Independent recalculation of one source–receiver path in an industrial noise model, used to verify the stored results of DGMR Geomilieu.

The model is the Geomilieu example project (DEMODB, *Gebied 1 – Geluid industrie*, situation 2008, HMRI 1999 method II.8). The path checked is the cooling installation (Koelinstallatie, Distri bv) to receiver P3, Flat Makreel, which governs the 24-hour value at that receiver.

## What it calculates

For each octave band from 31.5 Hz to 8 kHz:

    LAeq,period = LW − Dgeo − Dair − Dground − Cm − Cb
    Letmaal     = max(Lday, Levening + 5, Lnight + 10)

| Term | Meaning | Value on this path |
| --- | --- | --- |
| Dgeo | Geometric spreading, 10 log(4πr²) | 53.44 dB (r = 132.59 m) |
| Dair | Air absorption, α × r, from the model's absorption table | 0.00 to 8.9 dB |
| Dground | Ground effect, hard ground (B = 0) | −6 dB at 31.5–63 Hz, −2 dB above |
| Cm  | Meteorological correction | 0 (path shorter than 10 × (hs + hr)) |
| Cb  | Operating-time correction, 10 log(period ÷ hours on) | 1.80 / 3.00 / 2.00 dB (day / evening / night) |

Screening, reflections and vegetation are zero on this path.

## Inputs

All values were read from the model in Geomilieu: source and receiver coordinates and heights, sound power per octave band, operating hours per period, and the air absorption table. They are set at the top of the script.

## Run

Python 3, standard library only.

    python hmri_handcheck.py

The script prints the octave-band levels per period next to the values Geomilieu gives, the difference per band, and the 24-hour value.

## Result

| Period | Hand calculation dB(A) | Geomilieu dB(A) |
| --- | --- | --- |
| Day | 36.58 | 36.56 |
| Evening | 35.38 | 35.36 |
| Night | 36.38 | 36.36 |
| Letmaal | 46.38 | 46.37 |

From 63 Hz to 8 kHz the results agree to within 0.01 dB per band. At 31.5 Hz Geomilieu applies a ground effect of about −4.1 dB instead of the −6 dB that follows from the method for hard ground. The Omgevingswet version of the model gives the same value. The effect on the A-weighted total is 0.02 dB.

## Context

This check is part of a review of the example model, which also compares the HMRI, Omgevingswet and CNOSSOS-NL versions of the same site. Model data © DGMR. Calculations were done with the Geomilieu V2026.3 demo.
