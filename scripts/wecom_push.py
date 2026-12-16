#!/usr/bin/env python3
"""Send a test message through a WeCom self-built app."""
import json
import os
import sys
import urllib.parse
import urllib.request


def request_json(url: str, data: dict | None = None) -> dict:
    payload = None if data is None else json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"} if payload else {},
        method="POST" if payload else "GET",
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> int:
    corp_id = os.getenv("WECOM_CORP_ID", "").strip()
    agent_secret = os.getenv("WECOM_AGENT_SECRET", "").strip()
    agent_id = os.getenv("WECOM_AGENT_ID", "").strip()
    to_user = os.getenv("WECOM_TO_USER", "").strip()

    missing = [
        name for name, value in [
            ("WECOM_CORP_ID", corp_id),
            ("WECOM_AGENT_SECRET", agent_secret),
            ("WECOM_AGENT_ID", agent_id),
            ("WECOM_TO_USER", to_user),
        ] if not value
    ]
    if missing:
        print("Missing GitHub Actions secrets: " + ", ".join(missing), file=sys.stderr)
        return 2

    try:
        agent_id_int = int(agent_id)
    except ValueError:
        print("WECOM_AGENT_ID must be an integer.", file=sys.stderr)
        return 2

    query = urllib.parse.urlencode({"corpid": corp_id, "corpsecret": agent_secret})
    token_data = request_json(f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?{query}")
    if token_data.get("errcode") != 0 or not token_data.get("access_token"):
        print(
            "WeCom token request failed: "
            + json.dumps({k: v for k, v in token_data.items() if k != "access_token"}, ensure_ascii=False),
            file=sys.stderr,
        )
        return 1

    message = os.getenv(
        "WECOM_TEST_MESSAGE",
        "🦋 蝴蝶雷达测试：企业微信应用已成功连接 GitHub Actions。\n下一步将接入每日 06:00 和 06:30 两份日报。",
    )
    send_data = {
        "touser": to_user,
        "msgtype": "text",
        "agentid": agent_id_int,
        "text": {"content": message},
        "enable_duplicate_check": 1,
        "duplicate_check_interval": 1800,
    }
    result = request_json(
        "https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token="
        + urllib.parse.quote(token_data["access_token"]),
        send_data,
    )
    if result.get("errcode") != 0:
        print(
            "WeCom message send failed: "
            + json.dumps({k: v for k, v in result.items() if k not in ("access_token",)}, ensure_ascii=False),
            file=sys.stderr,
        )
        return 1

    print("WeCom test message sent successfully.")
    print("errcode=0; invaliduser=" + str(result.get("invaliduser", "")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
