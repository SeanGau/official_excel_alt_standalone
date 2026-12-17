# 客語能力認證獎勵金稽核示範專案

「公民科技體驗營｜新竹場」教材與範例專案，示範如何以假資料搭配 Vibe Coding 打造可離線運作的公務試算表稽核工具。

- **GitHub Pages Portal**：https://seangau.github.io/official_excel_alt_standalone/

## 目錄結構

```text
.
├── index.html                 # GitHub Pages 入口 Portal（簡報、學習單、範例、Repo、Antigravity）
├── README.md
├── demo/
│   └── index.html             # 純前端單機版審核管理系統（由 scripts/build_standalone.py 打包）
├── docs/
│   ├── 簡報.html              # 課程簡報投影片
│   ├── 簡報大綱.md            # 簡報逐頁大綱
│   ├── 學習單.html            # 問題拆解互動學習單
│   └── 學習單.md              # 學習單 Markdown 原稿
├── backend/
│   ├── app.py                 # FastAPI 後端服務與靜態頁面託管
│   ├── audit_engine.py        # 5 條業務規則稽核引擎
│   ├── run.bat                # Windows 一鍵啟動後端腳本
│   └── static/
│       └── index.html         # 搭配 FastAPI 後端使用的前端頁面
├── scripts/
│   ├── generate_fake_data.py  # 產生含 7 大地雷測試案例的假資料 CSV
│   └── build_standalone.py    # 將 data/fake_data.csv 打包成 demo/index.html
├── data/
│   ├── fake_data.csv          # 預設 100 筆虛構測試資料
│   └── fake_data_2.xlsx       # Excel 格式測試資料範例
└── tests/
    ├── test_audit.py          # 稽核引擎規則測試
    └── test_api.py            # FastAPI API 端點測試
```

## 常用指令

- **開啟單機版範例**：直接於瀏覽器開啟 `demo/index.html`（或透過根目錄 `index.html` Portal 進入）。
- **重新產生假資料**（預設輸出至 `data/fake_data.csv`）：
  ```bash
  python scripts/generate_fake_data.py --count 100
  ```
- **重新打包單機版範例**（輸出至 `demo/index.html`）：
  ```bash
  python scripts/build_standalone.py
  ```
- **啟動 FastAPI 後端服務**（預設開啟 `http://127.0.0.1:8000`）：
  ```bash
  python backend/app.py
  ```
  或於 Windows 雙擊 `backend/run.bat`。
- **執行測試**：
  ```bash
  python tests/test_audit.py
  python tests/test_api.py
  ```
