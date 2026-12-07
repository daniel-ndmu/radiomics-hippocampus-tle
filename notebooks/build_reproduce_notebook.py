"""由主 notebook 產生重現用 notebook（reproduce_W18.ipynb），並核對兩者之程式格逐格相同。

用法（於 repo 根目錄）：
    python notebooks/build_reproduce_notebook.py          # 產生
    python notebooks/build_reproduce_notebook.py --check  # 僅核對，不一致即以非零代碼結束
重現用 notebook 之程式格全部由主 notebook 原樣複製，不另寫程式；主 notebook 修改後須重新產生。
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = HERE / "hippocampal_radiomics_TLE_colab_v2.ipynb"
OUT = HERE / "reproduce_W18.ipynb"
ORDER = ["M0-1", "M0-2", "M0-3", "R0", "M8", "M10-1", "M10-2", "M11", "M12-1", "M12-2", "M4", "M13-1", "M13-2", "R2"]
NOTE = {
    "M0-1": "取得 repo 並安裝套件（約 2–4 分鐘）",
    "M0-2": "匯入與事先寫定之參數（`DEMO_MODE` 維持預設，R0 自動切換）",
    "M0-3": "儲存位置與環境紀錄（不掛載 Google Drive）",
    "R0": "切換為重現模式；自 repo `results/` 還原世代與逐一受試者之輸出，逐檔核對 MD5",
    "M8": "品管後切分（seed 2026）：訓練 168、測試 72",
    "M10-1": "建模資料（僅訓練集）",
    "M10-2": "摺內建模、巢狀 CV、Youden 切點、定版（約 5 分鐘）",
    "M11": "保留測試集：主要比較 ΔAUC(C − A)",
    "M12-1": "基本資料表",
    "M12-2": "報告用圖",
    "M4": "前處理函式定義（M13-2 需要；不讀取影像）",
    "M13-1": "事後探索：術後 ILAE 1 敏感度分析",
    "M13-2": "事後探索：杏仁核特異性對照（讀取 repo 之杏仁核特徵檔，約 5 分鐘）",
    "R2": "重現結果與報告版本逐檔比對",
}

def src(c): return "".join(c["source"])
def tag(s):
    first = s.split("\n", 1)[0]
    return first.split("：", 1)[0].replace("# ── ", "").strip() if first.startswith("# ── ") else None

def main_cells():
    nb = json.load(open(MAIN, encoding="utf-8"))
    cells = {tag(src(c)): c for c in nb["cells"] if c["cell_type"] == "code" and tag(src(c))}
    missing = [k for k in ORDER if k not in cells]
    if missing: sys.exit(f"主 notebook 缺少程式格：{missing}")
    return nb, cells

def md(t): return {"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(True)}

HEADER = """
# 重現報告數字（W18 交換執行用）｜海馬迴 MRI 影像組學輔助內側顳葉癲癇側化

朱凱麟 815010026｜人工智慧於醫學影像組學的分析與應用（115-1）學期專題

**執行方式：選單「執行階段 → 全部執行」即可，不需修改任何儲存格、不需掛載 Google Drive、不需下載影像或臨床原始表。** 總耗時約 15–30 分鐘。

- 本檔之 14 個程式格均由主 notebook（`hippocampal_radiomics_TLE_colab_v2.ipynb`）原樣複製，依執行順序排列；以 `notebooks/build_reproduce_notebook.py --check` 可核對兩者逐格相同。完整分析流程（下載、萃取、品管等）見主 notebook。
- 預期結果：M11 印出 **ΔAUC(C − A) = 0.005（95% CI −0.005–0.022），DeLong P = 0.3695**；R2 印出「✓ 全部與報告版本一致」或「✓ 主要結果與報告版本一致」（後者表示僅巢狀 CV 有微小差異：LASSO 未固定 random_state，見 README 第六節）。
- 遇錯誤時：請記錄停止之儲存格標題（例如「M10-2」）與錯誤訊息最後一行。
- 本檔之 M11 以定版程式重新預測同一保留測試集，屬重現，不構成新增之測試集使用；報告數字採 2026/12/02 之版本。
"""

def build():
    nb, cells = main_cells()
    out_cells = [md(HEADER)]
    for i, k in enumerate(ORDER, 1):
        out_cells.append(md(f"### 步驟 {i}／{len(ORDER)}｜{k}：{NOTE[k]}"))
        c = json.loads(json.dumps(cells[k])); c["outputs"] = []; c["execution_count"] = None
        out_cells.append(c)
    out = {"cells": out_cells, "metadata": nb["metadata"], "nbformat": nb["nbformat"], "nbformat_minor": nb["nbformat_minor"]}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"已產生 {OUT.name}：{len(ORDER)} 個程式格")

def check():
    _, cells = main_cells()
    rep = json.load(open(OUT, encoding="utf-8"))
    got = [src(c) for c in rep["cells"] if c["cell_type"] == "code"]
    want = [src(cells[k]) for k in ORDER]
    bad = [ORDER[i] for i, (a, b) in enumerate(zip(got, want)) if a != b]
    if len(got) != len(want) or bad:
        sys.exit(f"不一致：{bad or '程式格數不同'}；請重新執行 build_reproduce_notebook.py")
    print(f"✓ {OUT.name} 之 {len(got)} 個程式格與主 notebook 逐格相同")

if __name__ == "__main__":
    check() if "--check" in sys.argv else (build(), check())
