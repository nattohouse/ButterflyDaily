#!/usr/bin/env python3
"""Send a test message through the WeCom custom app."""
import json
import os
import urllib.parse
import urllib.request


def api_get(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def api_post(url, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def required_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(
            f"Missing GitHub Actions secret/environment value: {name}. "
            "Check Settings > Secrets and variables > Actions."
        )
    return value


def main():
    corp_id = required_env("WECOM_CORP_ID")
    secret = required_env("WECOM_APP_SECRET")
    agent_id = int(required_env("WECOM_AGENT_ID"))
    user_id = required_env("WECOM_TOUSER")

    token_url = "https://qyapi.weixin.qq.com/cgi-bin/gettoken?" + urllib.parse.urlencode(
        {"corpid": corp_id, "corpsecret": secret}
    )
    token_result = api_get(token_url)
    if token_result.get("errcode") != 0:
        raise RuntimeError(
            "WeCom gettoken failed: "
            f"errcode={token_result.get('errcode')}, "
            f"errmsg={token_result.get('errmsg')}"
        )

    token = token_result["access_token"]
    message = (
        "🦋 蝴蝶雷达｜微信推送测试成功\n"
        "企业微信自建应用已连通。下一步将接入每日 06:00 / 06:30 两份日报。"
    )
    result = api_post(
        "https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token="
        + urllib.parse.quote(token),
        {
            "touser": user_id,
            "msgtype": "text",
            "agentid": agent_id,
            "text": {"content": message},
            "safe": 0,
        },
    )
    if result.get("errcode") != 0:
        raise RuntimeError(
            "WeCom message send failed: "
            f"errcode={result.get('errcode')}, "
            f"errmsg={result.get('errmsg')}, "
            f"invaliduser={result.get('invaliduser', '')}"
        )
    print(
        f"Message sent successfully to {user_id}; "
        f"invaliduser={result.get('invaliduser', '')}"
    )


if __name__ == "__main__":
    main()
