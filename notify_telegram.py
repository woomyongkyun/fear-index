"""CNN 공포·탐욕 지수와 아줌마 지수(ajummaindex.kr)를 읽어 텔레그램으로 보낸다.

환경 변수 TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID 가 있어야 보낸다.
python notify_telegram.py --dry-run  보내지 않고 메시지만 출력
"""
import datetime as dt
import json
import os
import sys

import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"}
KST = dt.timezone(dt.timedelta(hours=9))
CNN_RATING = {"extreme fear": "극공포", "fear": "공포", "neutral": "중립",
              "greed": "탐욕", "extreme greed": "극탐욕"}


def cnn():
    r = requests.get("https://production.dataviz.cnn.io/index/fearandgreed/graphdata",
                     headers={**UA, "Referer": "https://edition.cnn.com/"}, timeout=30)
    r.raise_for_status()
    f = r.json()["fear_and_greed"]
    return {"score": f["score"], "rating": CNN_RATING.get(f["rating"], f["rating"]),
            "prev": f["previous_close"]}


def ajumma():
    r = requests.get("https://ajummaindex.kr/", headers=UA, timeout=30)
    r.raise_for_status()
    start = r.text.index("window.__AX_TODAY__=") + len("window.__AX_TODAY__=")
    d, _ = json.JSONDecoder().raw_decode(r.text[start:])
    v = d["value"]
    band = ("극공포" if v >= 75 else "공포" if v >= 55 else "평온" if v >= 45
            else "탐욕" if v >= 25 else "극탐욕")
    # CNN과 같은 방향(0=공포, 100=탐욕)으로 뒤집는다. 원본은 100=공포.
    delta = d.get("delta")
    return {"value": 100 - v, "band": band, "delta": None if delta is None else -delta,
            "date": d["date"],
            "updated": d.get("updated", "")}


def message():
    now = dt.datetime.now(KST)
    lines = [f"📊 {now:%m/%d} {'월화수목금토일'[now.weekday()]}요일 {now:%H:%M} 공포지수",
             "(둘 다 0에 가까울수록 공포, 100에 가까울수록 탐욕)", ""]
    try:
        c = cnn()
        diff = c["score"] - c["prev"]
        lines.append(f"🇺🇸 CNN 공포·탐욕 {c['score']:.0f} ({c['rating']})")
        lines.append(f"    전일 {c['prev']:.0f} → {diff:+.0f}")
    except Exception as e:  # noqa: BLE001
        lines.append(f"🇺🇸 CNN 공포·탐욕: 읽기 실패 ({type(e).__name__})")
    lines.append("")
    try:
        a = ajumma()
        d = a["delta"]
        lines.append(f"🇰🇷 아줌마 지수 {a['value']:.0f} ({a['band']})")
        lines.append(f"    {a['date'][5:].replace('-', '/')} {a['updated']} 기준"
                     + (f" · 전일 대비 {d:+.1f}" if d is not None else "")
                     + "  ※ 0=공포, 100=탐욕")
    except Exception as e:  # noqa: BLE001
        lines.append(f"🇰🇷 아줌마 지수: 읽기 실패 ({type(e).__name__})")
    return "\n".join(lines)


def main():
    text = message()
    print(text)
    if "--dry-run" in sys.argv:
        return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        sys.exit("TELEGRAM_BOT_TOKEN 또는 TELEGRAM_CHAT_ID 가 없습니다.")
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat, "text": text}, timeout=30)
    if not r.ok:
        sys.exit(f"텔레그램 전송 실패: {r.status_code} {r.json().get('description', '')}")
    print("전송 완료")


if __name__ == "__main__":
    main()
