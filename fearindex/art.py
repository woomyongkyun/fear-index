"""SVG 그림: 게이지, 추이 그래프."""
import math

from .config import BANDS, band_of

def _pt(cx, cy, r, value):
    a = math.pi * (1 - value / 100)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def gauge_svg(value: float) -> str:
    """CNN 공포·탐욕 지수와 같은 모양의 반원 게이지. 왼쪽 0(극공포) → 오른쪽 100(극탐욕).

    지금 구간만 진하게 칠하고 나머지는 옅게 둔다. 안쪽에 0·25·50·75·100 눈금, 가운데에 큰 숫자."""
    cx, cy, r = 160, 160, 128
    b = band_of(value)
    parts = []
    for lo, hi, key, name, color in BANDS:
        hi = min(hi, 100)
        on = key == b["key"]
        x1, y1 = _pt(cx, cy, r, lo + 0.5)
        x2, y2 = _pt(cx, cy, r, hi - 0.5)
        parts.append(f'<path d="M{x1:.1f} {y1:.1f}A{r} {r} 0 0 1 {x2:.1f} {y2:.1f}" stroke="{color}" '
                     f'opacity="{1 if on else .28}"/>')
        mid = (lo + hi) / 2
        lx, ly = _pt(cx, cy, r + 22, mid)
        anchor = "end" if mid < 40 else "start" if mid > 60 else "middle"
        parts.append(f'<text x="{lx:.1f}" y="{ly - (6 if anchor == "middle" else 0):.1f}" class="gl{" on" if on else ""}" '
                     f'text-anchor="{anchor}">{name}</text>')
    ticks = ""
    for t in (0, 25, 50, 75, 100):
        x1, y1 = _pt(cx, cy, r - 16, t)
        x2, y2 = _pt(cx, cy, r - 24, t)
        tx, ty = _pt(cx, cy, r - 36, t)
        ticks += (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="tk"/>'
                  f'<text x="{tx:.1f}" y="{ty + 4:.1f}" class="gt">{t}</text>')
    nx, ny = _pt(cx, cy, r - 44, value)
    return f'''<svg viewBox="-40 -16 400 250" class="gauge" role="img" aria-label="공포지수 {value:.0f}, {b["name"]}" xmlns="http://www.w3.org/2000/svg">
<g fill="none" stroke-width="26" stroke-linecap="butt">{"".join(p for p in parts if p.startswith("<path"))}</g>
{"".join(p for p in parts if p.startswith("<text"))}{ticks}
<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" class="needle"/><circle cx="{cx}" cy="{cy}" r="10" class="hub"/>
<text x="{cx}" y="{cy + 66}" class="gv" fill="{b["color"]}">{value:.0f}</text>
</svg>'''


def timeline_svg(points, w=720, h=240) -> str:
    """points: [(날짜 문자열, 값)]. 위쪽이 탐욕, 아래쪽이 공포 (CNN과 같은 방향)."""
    if len(points) < 2:
        return ""
    pl, pr, pt, pb = 34, 10, 12, 26
    n = len(points)
    X = lambda i: pl + (w - pl - pr) * i / (n - 1)
    Y = lambda v: pt + (h - pt - pb) * (1 - v / 100)
    bands = "".join(
        f'<rect x="{pl}" y="{Y(min(hi, 100)):.1f}" width="{w - pl - pr}" '
        f'height="{Y(lo) - Y(min(hi, 100)):.1f}" fill="{c}" opacity=".13"/>'
        for lo, hi, _k, _n, c in BANDS)
    grid = "".join(f'<text x="{pl - 6}" y="{Y(v) + 4:.1f}" class="ax" text-anchor="end">{v}</text>'
                   f'<line x1="{pl}" x2="{w - pr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="gr"/>'
                   for v in (25, 50, 75))
    months, seen = "", None
    for i, (d, _v) in enumerate(points):
        m = d[:7]
        if m != seen:
            if seen is not None:
                months += f'<text x="{X(i):.1f}" y="{h - 8}" class="ax">{int(d[5:7])}월</text>'
            seen = m
    line = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, (_d, v) in enumerate(points))
    lx, ly = X(n - 1), Y(points[-1][1])
    return f'''<svg viewBox="0 0 {w} {h}" class="timeline" role="img" aria-label="공포지수 추이 그래프" xmlns="http://www.w3.org/2000/svg">
{bands}{grid}{months}<polyline points="{line}" class="tl"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" class="dot"/></svg>'''
