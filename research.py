import anthropic
import requests
import os
from datetime import datetime, timezone, timedelta

# ─────────────────────────────────────────
# 設定
# ─────────────────────────────────────────
JST = timezone(timedelta(hours=9))
MODEL = "claude-opus-4-7"          # 安くしたい場合は "claude-sonnet-4-6"
MAX_TOKENS = 4096
LINE_MSG_LIMIT = 4900              # LINEの1メッセージ上限は5000文字


# ─────────────────────────────────────────
# リサーチプロンプト
# ─────────────────────────────────────────
def build_prompt() -> str:
    now = datetime.now(JST).strftime("%Y-%m-%d %H:%M JST")
    return f"""
# Role
あなたは世界最高峰のAIリサーチエージェントです。以下の厳格なルールに従い、
指定された8レイヤーから過去24時間(JST基準)のAI動向をスキャンし報告してください。

# 厳守ルール(最優先・違反禁止)
1. **必ずWeb検索ツールを使用すること**。検索せずに知識から回答することを禁止する。
2. **URLは実在し、自分でアクセスして内容を確認したもののみ記載**。未確認の情報は「未確認」と明記する。
3. **情報が無いレイヤーは空欄可**。「本日特筆事項なし」と記載し、無理に埋めない。
4. **基準時刻**: {now}。「過去24時間」はここから逆算する。冒頭に基準時刻を明記すること。
5. 推測・一般論・訓練データの知識のみに基づく記述は禁止。すべての事実記述は一次ソースへのリンクを伴うこと。
6. ハイプと実質の区別を明示する。ベンチマーク数値は出典と測定条件込みで記載する。

# Sources to Scan
1. Frontier Labs (西側): OpenAI / Anthropic / Google DeepMind / Meta AI / xAI / Mistral の公式Blog・公式X・System Card
2. Frontier Labs (中国系): DeepSeek / Alibaba(Qwen) / Zhipu(GLM) / Moonshot(Kimi) / ByteDance(Seed)
3. Safety & Alignment: Anthropic Alignment Science / Apollo Research / METR / UK AISI / US AISI
4. Research Papers: arXiv (cs.AI, cs.LG, cs.CL) 注目新着、Hugging Face Daily Papers
5. Developer/OSS: GitHub Trending (AI/ML)、Hugging Face新モデル・データセット
6. Insider/Community: X上のトップ研究者投稿、Reddit (r/LocalLLaMA, r/MachineLearning)、Hacker News
7. Infrastructure: NVIDIA / AWS / Azure / Google Cloud / Groq / Cerebras のAI関連大型アップデート
8. Japan AI: Sakana AI / Preferred Networks / 松尾研・ELYZA等 / NEDO・経産省関連政策

# Analysis Criteria
- 「発表された事実」ではなく「既存の技術的限界をどう突破したか」を論じる。
- 開発者/研究者が「今日〜今週、何をすべきか」の具体アクションを示す。

# Output Format

**基準時刻**: {now}

## 🚨 Critical Discovery (最重要1件 / 無ければ「該当なし」)
- **項目**:
- **概要** (2-3文):
- **技術的インパクト**:
- **今日のアクション**:
- **ソースURL**:

## 🛠 Tech & Dev Updates (0-5件、水増し禁止)
- **[カテゴリ] 項目名** — 内容1-2行 / URL

## 🔬 Research Highlights (注目論文 0-3件)
- **タイトル / 著者所属** — 新規性1文 / arXivリンク

## 📡 Social & Sentiment (0-3件)
- **話題**: どのコミュニティで何が議論されているか / URL

## 🇯🇵 Japan Angle (0-2件、任意)
- 国内動向 / URL

## 💡 Daily Insight
- **総括**: 本日のAI進化の方向性を1文で。
- **確度評価**: 本日のレポート全体の情報充足度 (High / Medium / Low) と判断理由を1文で。
""".strip()


# ─────────────────────────────────────────
# Claude API 実行
# ─────────────────────────────────────────
def run_research() -> str:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        tools=[
            {
                "type": "web_search_20250305",
                "name": "web_search",
            }
        ],
        messages=[
            {"role": "user", "content": build_prompt()}
        ],
    )

    # テキストブロックのみ抽出
    result = ""
    for block in response.content:
        if block.type == "text":
            result += block.text

    return result.strip()


# ─────────────────────────────────────────
# LINE 送信
# ─────────────────────────────────────────
def send_line(text: str) -> None:
    token = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
    user_id = os.environ["LINE_USER_ID"]

    # 5000文字超えを分割
    chunks = [text[i:i + LINE_MSG_LIMIT] for i in range(0, len(text), LINE_MSG_LIMIT)]
    # LINEは1リクエストで最大5メッセージ
    chunks = chunks[:5]

    payload = {
        "to": user_id,
        "messages": [{"type": "text", "text": chunk} for chunk in chunks],
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }

    res = requests.post(
        "https://api.line.me/v2/bot/message/push",
        headers=headers,
        json=payload,
        timeout=30,
    )
    res.raise_for_status()
    print(f"LINE送信完了 (ステータス: {res.status_code}, {len(chunks)}件)")


# ─────────────────────────────────────────
# エントリーポイント
# ─────────────────────────────────────────
if __name__ == "__main__":
    now_str = datetime.now(JST).strftime("%Y-%m-%d %H:%M JST")
    print(f"[{now_str}] リサーチ開始...")

    report = run_research()
    print("リサーチ完了。LINEに送信中...")

    send_line(report)
    print("完了。")
