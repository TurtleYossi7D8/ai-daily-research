# ai-daily-research

毎朝7時(JST)にClaude API + Web検索で過去24時間のAI動向をスキャンし、LINE Messaging APIで自分のLINEへ自動送信するGitHub Actions Bot。

---

## 🏗 アーキテクチャ

```mermaid
flowchart LR
    A[GitHub Actions\nSchedule 22:00 UTC] --> B[research.py]
    B --> C[Claude API\nclaude-opus-4-7]
    C <--> D[web_search tool\n実リアルタイム検索]
    C --> E[レポート生成]
    E --> F[LINE Messaging API\nPush Message]
    F --> G[自分のLINE]
```

---

## 主な機能

### 8レイヤーのソーススキャン
| レイヤー | 対象 |
|---|---|
| Frontier Labs (西側) | OpenAI / Anthropic / Google DeepMind / Meta AI / xAI / Mistral |
| Frontier Labs (中国系) | DeepSeek / Qwen / GLM / Kimi / ByteDance Seed |
| Safety & Alignment | Anthropic Alignment Science / Apollo Research / METR / UK AISI / US AISI |
| Research Papers | arXiv (cs.AI, cs.LG, cs.CL) / Hugging Face Daily Papers |
| Developer/OSS | GitHub Trending / Hugging Face新モデル・データセット |
| Insider/Community | X トップ研究者 / r/LocalLLaMA / r/MachineLearning / Hacker News |
| Infrastructure | NVIDIA / AWS / Azure / GCP / Groq / Cerebras |
| Japan AI | Sakana AI / PFN / 松尾研・ELYZA / NEDO・経産省 |

### ハルシネーション抑制ルール(プロンプトに内蔵)
- Web検索ツール使用を必須化（知識のみからの回答を禁止）
- 記載するURLは実際にアクセスして確認したものに限定
- 情報がないレイヤーは「本日特筆事項なし」と記載し水増し禁止

### LINE自動配信
- LINE Messaging API Push Messageで自分のLINEへ直接送信
- 5000文字超のレポートは自動分割（最大5メッセージ）

---

## 技術スタック

- **CI/CD**: GitHub Actions (ubuntu-latest)
- **言語**: Python 3.12
- **AI**: Anthropic Python SDK / claude-opus-4-7 / web_search tool
- **通知**: LINE Messaging API (Push Message)
- **認証**: GitHub Secrets (APIキー・トークン管理)

---

## セットアップ手順

### 1. リポジトリをクローン

```bash
git clone https://github.com/TurtleYossi7D8/ai-daily-research.git
cd ai-daily-research
```

### 2. GitHub Secretsを登録

GitHubリポジトリの **Settings → Secrets and variables → Actions → New repository secret** から以下の3つを登録:

| Secret名 | 値の取得先 |
|---|---|
| `ANTHROPIC_API_KEY` | [Anthropic Console](https://console.anthropic.com/) |
| `LINE_CHANNEL_ACCESS_TOKEN` | [LINE Developers Console](https://developers.line.biz/) → Messaging API チャネル → Channel access token |
| `LINE_USER_ID` | LINE Developers Console → Basic settings → Your user ID |

### 3. 動作確認

GitHubリポジトリの **Actions タブ → 「毎朝AIリサーチ → LINE」→ Run workflow** で手動実行。  
数分後にLINEへレポートが届けば成功。

---

## 設計上の工夫

### ハルシネーション抑制
プロンプトに「情報が無いレイヤーは空欄可・水増し禁止」を明記している。無理に埋めさせると古い学習データから生成されるリスクがあるため、不確実な情報は積極的に欠落させる設計にした。

### モデル選択: Opus 4.7 vs Sonnet 4.6
`claude-opus-4-7` はWeb検索の活用精度と多角的ソースの統合品質が高いため採用。コストを抑えたい場合は `research.py` の `MODEL` 変数を `"claude-sonnet-4-6"` に変更することで切り替え可能。

### LINE Messaging API採用の経緯
LINE Notify は2025年3月末にサービス終了。後継として公式が推奨するMessaging API (Push Message) を採用した。

---

## 今後の拡張予定

- **週次サマリ**: 7日分のレポートを集計し「今週のAIトレンド」を日曜夜に送信
- **Notionデータベースへの蓄積**: レポートをNotionに自動保存し、過去分の横断検索を可能にする
- **Discord対応**: LINEと並行してDiscordチャンネルへも配信できるよう送信先を設定で切り替え可能にする

---

## 著者

GitHub: [@TurtleYossi7D8](https://github.com/TurtleYossi7D8)
