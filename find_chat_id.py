"""봇에게 최근 말을 건 채팅방마다 그 방의 채팅 ID를 텔레그램으로 답장한다.
ID는 텔레그램으로만 보내고 실행 기록(공개)에는 찍지 않는다."""
import os
import sys

import requests

token = os.environ.get("TELEGRAM_BOT_TOKEN")
if not token:
    sys.exit("TELEGRAM_BOT_TOKEN 이 없습니다.")
api = f"https://api.telegram.org/bot{token}"
r = requests.get(f"{api}/getUpdates", timeout=30).json()
if not r.get("ok"):
    sys.exit(f"토큰 확인 실패: {r.get('description')}")
chats = {}
for u in r["result"]:
    msg = u.get("message") or u.get("channel_post") or u.get("my_chat_member") or {}
    chat = msg.get("chat")
    if chat:
        chats[chat["id"]] = chat.get("title") or chat.get("first_name") or "채팅방"
if not chats:
    sys.exit("봇에게 온 메시지가 없습니다. 텔레그램에서 봇에게 아무 말이나 보낸 뒤 다시 실행하세요.")
for cid, name in chats.items():
    text = (f"✅ '{name}'의 채팅 ID는 아래 숫자예요.\n\n{cid}\n\n"
            "GitHub Secrets에 TELEGRAM_CHAT_ID 이름으로 이 숫자를 저장하세요.")
    requests.post(f"{api}/sendMessage", json={"chat_id": cid, "text": text}, timeout=30)
print(f"채팅방 {len(chats)}곳에 채팅 ID를 보냈습니다.")
