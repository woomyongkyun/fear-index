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
        x1, y1 = _pt(cx, cy, r, lo + 3.4)
        x2, y2 = _pt(cx, cy, r, hi - 3.4)
        parts.append(f'<path d="M{x1:.1f} {y1:.1f}A{r} {r} 0 0 1 {x2:.1f} {y2:.1f}" stroke="{color}" '
                     f'opacity="{.95 if on else .3}"/>')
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
<g fill="none" stroke-width="22" stroke-linecap="round">{"".join(p for p in parts if p.startswith("<path"))}</g>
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
        f'height="{Y(lo) - Y(min(hi, 100)):.1f}" fill="{c}" opacity=".08"/>'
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
    xy = [(X(i), Y(v)) for i, (_d, v) in enumerate(points)]
    line = _smooth(xy)
    base = Y(0)
    area = f"{line}L{xy[-1][0]:.1f} {base:.1f}L{xy[0][0]:.1f} {base:.1f}Z"
    lx, ly = xy[-1]
    return f'''<svg viewBox="0 0 {w} {h}" class="timeline" role="img" aria-label="공포지수 추이 그래프" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="tlfill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="tlc" stop-opacity=".18"/><stop offset="1" class="tlc" stop-opacity="0"/></linearGradient></defs>
{bands}{grid}{months}<path d="{area}" class="area"/><path d="{line}" class="tl"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="5.5" class="dot"/></svg>'''


def _smooth(xy, k=0.18):
    """점들을 부드러운 곡선(카트멀-롬 → 베지어)으로 잇는 path."""
    d = f"M{xy[0][0]:.1f} {xy[0][1]:.1f}"
    for i in range(len(xy) - 1):
        p0, p1, p2 = xy[max(i - 1, 0)], xy[i], xy[i + 1]
        p3 = xy[min(i + 2, len(xy) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
        c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d
