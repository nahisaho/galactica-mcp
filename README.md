# GALACTICA MCP Server

[GALACTICA](https://github.com/paperswithcode/galai) (Meta AI) を MCP サーバーとして公開し、SATORI / AIRA から利用可能にします。

## モデルサイズ

| サイズ | パラメータ数 | メモリ目安 (fp16) |
|--------|------------|-----------------|
| `mini` | 125M | ~0.3 GiB |
| `base` | 1.3B | ~2.6 GiB |
| `standard` | 6.7B | ~13.4 GiB |
| `large` | 30B | ~60 GiB |
| `huge` | 120B | ~240 GiB |

## セットアップ

```bash
bash scripts/setup.sh
```

## 起動

```bash
bash scripts/start-mcp.sh
```

デフォルト: Standard モデル、Streamable HTTP トランスポート、ポート 3002

### 環境変数

| 変数 | デフォルト | 説明 |
|------|-----------|------|
| `GALACTICA_MODEL` | `standard` | モデルサイズ |
| `GALACTICA_TRANSPORT` | `http` | `stdio`, `sse`, or `http` |
| `GALACTICA_HOST` | `0.0.0.0` | バインドアドレス |
| `GALACTICA_PORT` | `3002` | ポート番号 |
| `GALACTICA_PRELOAD` | `true` | 起動時にモデルをプリロード |

## MCP ツール一覧 (9 tools)

| ツール | 説明 |
|--------|------|
| `generate_text` | 自由形式の科学テキスト生成 |
| `predict_citations` | 学術引用予測（`[START_REF]`） |
| `generate_latex` | LaTeX 数式生成 |
| `generate_molecule` | SMILES 分子生成（`[START_I_SMILES]`） |
| `predict_protein_annotations` | タンパク質アノテーション予測（`[START_AMINO]`） |
| `scientific_qa` | 科学 Q&A |
| `reasoning` | ステップバイステップ推論（`<work>`） |
| `summarize` | TLDR 要約 |
| `model_info` | モデル情報取得 |

## AIRA / SATORI との接続

`.vscode/mcp.json`:
```json
{
  "servers": {
    "galactica-mcp": {
      "type": "http",
      "url": "http://127.0.0.1:3002/mcp"
    }
  }
}
```
