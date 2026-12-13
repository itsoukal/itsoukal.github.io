"""WCAG contrast for every text/background pair in style.css (apple-design web-build › Verify method)."""
def hx(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def blend(fg, a, bg): return tuple(a*f+(1-a)*b for f,b in zip(fg,bg))
def lum(c):
    def lin(v):
        v/=255; return v/12.92 if v<=0.03928 else ((v+0.055)/1.055)**2.4
    r,g,b=map(lin,c); return 0.2126*r+0.7152*g+0.0722*b
def ratio(a,b):
    la,lb=sorted((lum(a),lum(b)),reverse=True); return (la+0.05)/(lb+0.05)
S = {
 "light": dict(bg="#ffffff", alt="#f2f2f7", card="#ffffff", cardbg="#f2f2f7", label="#000000", l2=((60,60,67),0.73), chip=((60,60,67),0.85),
               ph=((60,60,67),0.76), fill=((120,120,128),0.12), track=((118,118,128),0.12), seg="#ffffff",
               acc_fill="#0071ec", acc_text="#0062ce", orange="#a65800", glass=((255,255,255),0.72)),
 "dark":  dict(bg="#000000", alt="#1c1c1e", card="#2c2c2e", cardbg="#1c1c1e", label="#ffffff", l2=((235,235,245),0.6), chip=((235,235,245),0.75),
               ph=((235,235,245),0.6), fill=((120,120,128),0.24), track=((118,118,128),0.24), seg="#636366",
               acc_fill="#0974df", acc_text="#3f9eff", orange="#ffb340", glass=((30,30,32),0.72)),
}
fails=0
for mode,t in S.items():
    bgs = {k: hx(t[k]) for k in ("bg","alt","card","cardbg")}
    nav = blend(t["glass"][0], t["glass"][1], bgs["bg"])          # glass over white/black page
    nav_alt = blend(t["glass"][0], t["glass"][1], bgs["alt"])
    chip_on = {k: blend(t["fill"][0], t["fill"][1], v) for k,v in bgs.items()}
    pairs = []
    for name,b in list(bgs.items())+[("nav",nav),("nav over alt",nav_alt)]:
        pairs.append(("label-2 on "+name, blend(t["l2"][0], t["l2"][1], b), b))
        pairs.append(("accent-text on "+name, hx(t["acc_text"]), b))
        pairs.append(("label on "+name, hx(t["label"]), b))
    for name,b in chip_on.items():
        pairs.append(("chip-text on chip/"+name, blend(t["chip"][0], t["chip"][1], b), b))
        pairs.append(("accent-text on fill/"+name, hx(t["acc_text"]), b))
        pairs.append(("placeholder on field/"+name, blend(t["ph"][0], t["ph"][1], b), b))
    pairs.append(("white on accent-fill (button)", (255,255,255), hx(t["acc_fill"])))
    pairs.append(("white on accent-fill (avatar)", (255,255,255), hx(t["acc_fill"])))
    pill = blend(t["fill"][0], t["fill"][1], nav)
    pairs.append(("accent-text on language pill (nav)", hx(t["acc_text"]), pill))
    pairs.append(("accent-text on secondary button (bg)", hx(t["acc_text"]), chip_on["bg"]))
    pairs.append(("placeholder on search field (bg)", blend(t["ph"][0], t["ph"][1], chip_on["bg"]), chip_on["bg"]))
    pairs.append(("orange status on bg", hx(t["orange"]), bgs["bg"]))
    seg_track = blend(t["track"][0], t["track"][1], bgs["bg"])
    pairs.append(("label on segment track", hx(t["label"]), seg_track))
    pairs.append(("label on selected segment", hx(t["label"]), hx(t["seg"])))
    pairs.append(("label-2 on footer(alt)", blend(t["l2"][0], t["l2"][1], bgs["alt"]), bgs["alt"]))
    print(f"--- {mode}")
    for n,f,b in pairs:
        r=ratio(f,b); ok=r>=4.5; fails+=not ok
        print(f"{'OK ' if ok else 'FAIL'} {r:5.2f}:1  {n}")
print("failures:",fails)
