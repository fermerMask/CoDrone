# CoDrone EDU 日本語ブロック教材エディタ

CoDrone EDU向けの日本語Blockly教材エディタのMVPです。

- 公式サイトのHTML/CSS/JSはコピーしていません。
- Blocklyで日本語ブロックを定義し、CoDrone EDU Python API向けのコードを生成します。
- 実機実行はローカルのFastAPIサーバーが担当します。
- 初期状態では `dry_run=true` のため、ドローンを接続しなくても動作確認できます。

## 構成

```text
frontend/  React + Vite + Blockly
backend/   FastAPI + codrone_edu 実行ラッパー
examples/  サンプルプログラム
```

## 1. フロントエンド起動

```bash
cd frontend
npm install
npm run dev
```

ブラウザで表示されたURLを開きます。

## 2. バックエンド起動

```bash
cd backend
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## 3. 実機で飛ばす場合

`frontend/src/App.tsx` の送信payloadで `dry_run: false` に変更してください。

```ts
const payload = { commands, dry_run: false };
```

安全のため、最初は必ずプロペラガード付き・広い場所・低バッテリーでない状態で、短いプログラムだけ実行してください。

## 実装済みブロック

- 接続する
- 離陸する
- 着陸する
- 緊急停止する
- N秒ホバリングする
- 前/後/左/右にN cm進む
- 左/右にN度回転する

## 今後の拡張候補

- LED色変更
- バッテリー取得
- 高度・距離センサー取得
- 条件分岐・繰り返し
- 教材テンプレート
- Blockly XML保存/読込
- Pythonコードのダウンロード
