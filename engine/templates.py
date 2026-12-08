"""The two templates. They are separate: one video uses one template from start to finish.
Either template works with any episode file. ASS colours are &HAABBGGRR."""
from pathlib import Path

F = Path(__file__).resolve().parent / "fonts"
def system(name, fallback):
    p = Path("C:/Windows/Fonts") / name
    return p if p.exists() else F / fallback
BODONI, BODONI_I = system("BOD_B.TTF", "InstrumentSerif-Regular.ttf"), system("BOD_BI.TTF", "InstrumentSerif-Italic.ttf")
fam = lambda p, name: name if "BOD" in p.name else "Instrument Serif"

TEMPLATES = {
    # Night, rain, fog, lightning, passing headlights, one lit window, gold 3D type that slams in.
    "noir": dict(
        day=dict(sky=("#0A1420", "#B8683A"), gamma=1.35, gain=.62, tint=(.80, .92, 1.12), contrast=.45, shadow=(-.01, 0, .015), bloom=.5),
        interior=dict(gamma=1.5, gain=.86, tint=(1.04, .95, .84), contrast=.5, bloom=.3),
        night=dict(sky=("#0A1420", "#8A5238"), gamma=1.05, gain=1.1, tint=(.94, .98, 1.08), contrast=.35, bloom=.3),
        clouds=.8, vignette=.36, window_glow=1.0, lit=True,
        outside=dict(rain=1.35, fog=.95), inside=dict(dust=.35, rainlight=.5), fog_col=(96, 108, 128), dust_col=(.8, .85, 1.0),
        soft=["fog", "shade"], fast="push", len=dict(soft=.85, fast=.46, rise=1.15, time=1.1, gate=2.1), enter="slam", reflect=.30,
        metal=dict(face=((255, 240, 196), (226, 184, 104), (150, 98, 40)), side=(58, 34, 14), bevel=170, shadow=.55),
        cap=dict(font=F / "InstrumentSans-Bold.ttf", fam="Instrument Sans", b=-1, i=0, size=82, col="&HFFFFFF&", upper=True, words=3, move="slam"),
        key=dict(font=BODONI, fam=fam(BODONI, "Bodoni MT"), b=-1, i=0, size=150, col="&H8CCBF0&"),
        chords=[(26, 50, 57, 65, 69), (26, 46, 58, 62, 70), (26, 45, 57, 60, 64), (26, 50, 62, 69, 77)], spread=.02, pulse="heart",
        bed=dict(day="rain", night="rain", interior="rainroom")),
    # Sunset, sunbeams, drifting pollen, lens flare, light leaks, pearl 3D type that rises from behind the roof.
    "golden": dict(
        day=dict(sky=("#5F86A3", "#F7B77C"), gamma=1.15, gain=.96, tint=(1.12, 1.0, .84), contrast=.4, shadow=(.02, .006, .012), high=(.03, .005, -.02), bloom=.4),
        interior=dict(gamma=1.2, gain=.94, tint=(1.12, 1.0, .84), contrast=.4, shadow=(.015, .005, 0), bloom=.2),
        night=dict(sky=("#38506E", "#F2A25C"), gamma=.86, gain=1.16, tint=(1.12, .99, .88), contrast=.35, shadow=(.015, .004, .008), bloom=.4),
        clouds=.5, vignette=.22, window_glow=.5, lit=False,
        outside=dict(rays=1.0, dust=.8, flare=1.0), inside=dict(dust=1.0, beam=1.0), fog_col=(240, 200, 150), dust_col=(1.0, .82, .52),
        soft=["sun", "melt"], fast="push", len=dict(soft=1.05, fast=.50, rise=1.3, time=1.25, gate=2.3), enter="rise", reflect=.12,
        metal=dict(face=((255, 255, 252), (255, 244, 222), (240, 200, 150)), side=(150, 98, 58), bevel=110, shadow=.50),
        cap=dict(font=F / "InstrumentSerif-Italic.ttf", fam="Instrument Serif", b=0, i=-1, size=122, col="&HF2FAFF&", upper=False, words=3, move="rise"),
        key=dict(font=BODONI_I, fam=fam(BODONI_I, "Bodoni MT"), b=-1, i=-1, size=158, col="&H9ADCFF&"),
        chords=[(41, 60, 65, 69, 76), (45, 60, 64, 72, 79), (38, 57, 65, 72, 76), (34, 58, 65, 69, 74)], spread=.14, pulse="arp",
        bed=dict(day="street", night="wind", interior="room")),
}
