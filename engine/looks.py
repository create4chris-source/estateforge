"""The two looks. A photo is relit once, then filmed. Colours in caption styles are ASS order: &HAABBGGRR."""

LOOKS = {
    # Sunset, warm film, soft light. The dream, the money, the glory.
    "golden": dict(
        day=dict(sky=("#5F86A3", "#F7B77C"), gamma=1.15, gain=.96, tint=(1.12, 1.0, .84), contrast=.4, shadow=(.02, .006, .012), high=(.03, .005, -.02), bloom=.4),
        interior=dict(gamma=1.2, gain=.94, tint=(1.12, 1.0, .84), contrast=.4, shadow=(.015, .005, 0), bloom=.2),
        night=dict(gamma=.95, gain=1.04, tint=(1.02, .98, 1.02), contrast=.35, bloom=.35),
        vignette=.24, window_glow=.5, type="#FFFDF6", halo=-.34,
        caption=dict(style="GoldenCap", words=4, col="&HF2FAFF&", on="&HF2FAFF&", build=True, upper=False),
        chords=[(41, 60, 65, 69, 76), (45, 60, 64, 72, 79), (38, 57, 65, 72, 76), (34, 58, 65, 69, 74)], spread=.16),
    # Dusk and night, lit windows, monumental gold type. The refusal, the fall, the twist.
    "noir": dict(
        day=dict(sky=("#0A1420", "#B8683A"), gamma=1.35, gain=.62, tint=(.80, .92, 1.12), contrast=.45, shadow=(-.01, 0, .015), bloom=.5),
        interior=dict(gamma=1.5, gain=.80, tint=(.98, .95, .92), contrast=.5, bloom=.3),
        night=dict(gamma=1.05, gain=1.12, tint=(.94, .98, 1.08), contrast=.35, bloom=.3),
        vignette=.34, window_glow=1.0, type="#F1D9A4", halo=.16,
        caption=dict(style="NoirCap", words=3, col="&HFFFFFF&", on="&HA4D9F1&", build=False, upper=True),
        chords=[(26, 50, 57, 65, 69), (26, 46, 58, 62, 70), (26, 45, 57, 60, 64), (26, 50, 62, 69, 77)], spread=.02),
}

STYLES = """GoldenCap,Instrument Serif,108,&H00F2FAFF,&H00101820,&H50000000,0,-1,0,1,4,4,5
GoldenTitle,Instrument Serif,190,&H00F2FAFF,&H30101820,&H60000000,0,-1,-2,1,3,4,5
GoldenPrice,Bodoni MT,170,&H00F2FAFF,&H30101820,&H60000000,0,0,0,1,3,4,5
NoirCap,Instrument Sans,68,&H00FFFFFF,&H00081018,&H50000000,-1,0,3,1,4,3,5
NoirPrice,Bodoni MT,170,&H00A4D9F1,&H20081018,&H60000000,-1,0,0,1,3,4,5
Place,Instrument Sans,34,&H00F2FAFF,&H30101820,&H70000000,-1,0,10,1,2.5,2,5
Small,Instrument Sans,26,&H00F2FAFF,&H30101820,&H80000000,-1,0,5,1,2,1,5"""
