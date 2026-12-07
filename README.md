# 海馬迴 MRI 影像組學輔助內側顳葉癲癇側化

課程「人工智慧於醫學影像組學的分析與應用」學期專題（115 學年度第 1 學期）。

研究問題：術前 MRI 雙側海馬迴之影像組學不對稱特徵，於「海馬迴體積不對稱＋年齡組＋性別」基準模型之外，能否提升藥物難治型內側顳葉癲癇（mTLE）左右側化之鑑別力。

主要假說：於事先切出、僅開啟一次之保留測試集上，模型 C 之 AUC 較基準模型 A 高 ≥ 0.05，且模型 C 之測試 AUC 與訓練集交叉驗證 AUC 相差 < 0.05。

## 資料

- 來源：IDEAS（Imaging Database for Epilepsy And Surgery），公開於 OpenNeuro；資料連結參照 cnnp-lab.com/ideas-data。
- 引用：Taylor PN, et al. *Epilepsia*. 2025;66(2):471–481. doi:10.1111/epi.18192
- **本 repo 不含任何影像**。原始 T1、FLAIR 由 notebook 自 OpenNeuro 下載；FreeSurfer 分割與臨床資料表取自 figshare（參照「可重現性」）。

## 結構

```
notebooks/   Colab notebook（M0–M12 為分析流程，模組編號即執行順序；R1–R2 為重現捷徑與結果比對）
config/      PyRadiomics 參數檔、事先寫定之分析設定、figshare 檔案清單
docs/        計畫書補充說明、進度試算表
results/     特徵矩陣、模型結果、圖表（報告版本；MANIFEST.csv 載明各檔 MD5）
```

## Colab 執行方式

1. 於 Colab 以「從 GitHub 開啟」載入 `notebooks/hippocampal_radiomics_TLE_colab_v2.ipynb`。
2. M0-1：自動 clone 本 repo 並安裝 `requirements-colab.txt`（PyRadiomics、neuroCombat、SimpleITK 固定版本及 nibabel）。`REPO_REF` 平時為 `"main"`；期末重現改為繳交版 tag（參照「重現報告數字」），即取得與報告數字相同之程式版本。斷線或重新啟動後，自本格重跑。
3. M0-2：選擇執行模式。`DEMO_MODE = True`（預設）以 PyRadiomics 示範影像及模擬特徵演練完整流程，示範數字非研究結果；真實資料設 `DEMO_MODE = False`，試跑另設 `PILOT_N = 3`。事先寫定之參數均讀自 `config/analysis.yaml`，並與計畫書寫定值逐項核對，不符即停止。
4. M0-3：掛載 Google Drive（失敗時自動重試一次並列出處理方式），於 `ideas_radiomics/` 進行寫入測試；環境紀錄寫入 `versions.json`（套件版本、repo commit、執行時間、與 `requirements.txt` 不同之套件）。
5. 真實資料：將 figshare tables_metadata 三個檔置於 Drive 之 `ideas_radiomics/metadata/`，再依 notebook 末尾之執行順序與檢查清單進行。中間結果均存於 Drive，M2、M3、M5 可續跑。

## 重現報告數字（W18）

兩條路線均於 Colab 執行，M0-1 之 `REPO_REF` 設為繳交版 tag（M0–M11 之程式內容與開啟測試集前之 `pre-test-lock` 相同）。

| 路線 | 執行順序 | 需時（參考） | 說明 |
|---|---|---|---|
| 一、重現捷徑（建議） | M0 → M1 → R1 → M8 → M10 → M11 → M12 →（M4 → M13，事後探索分析）→ R2 | 約 30–60 分鐘（M13-2 讀取 repo 之杏仁核特徵檔時；自影像萃取另需約 2 小時） | 不下載影像。R1 自 `results/` 還原逐一受試者之輸出（四版本特徵矩陣、`meta.csv`、`qc_decisions.csv`、`perturbation_stats.csv`），逐檔以 MD5 核對；自 M8 切分起重新計算全部跨受試者統計量與模型。R2 逐檔比對重算結果與報告版本，輸出 `repro_check.csv`。 |
| 二、完整重跑 | M0 → M12（參照 notebook 末尾之執行順序與檢查清單） | 約 6–8 小時 | 下載 244 人之 T1、FLAIR 與 FreeSurfer 輸出（流量約 50 GB，Drive 約 5 GB），M5 萃取約 3.2 小時。品管判讀為人工步驟：將 `results/qc_decisions.csv` 置於 Drive 之 `ideas_radiomics/`，略過人工判讀與 M7。 |

兩條路線之共同前提：
1. M0-2 設 `DEMO_MODE = False`。
2. figshare tables_metadata 之 `Metadata_Release_Anon.csv` 置於 Drive 之 `ideas_radiomics/metadata/`（臨床資料表不納入 repo）。
3. 路線一之輸出存於 Drive 之 `ideas_radiomics_repro/`，不覆寫路線二或原始執行之結果。
4. `requirements-colab.txt` 鎖定 scikit-learn 1.6.1（產生報告數字之版本）：不同版本之巢狀 CV 內層擇選與隨機森林結果可能略有差異（2026/12/04 以 1.9.1 實測：主要比較、ICC、選入特徵完全一致，巢狀 CV 有 2／25 摺擇選不同、C-RF 指標略異）。其餘 Colab 內建套件不強制改版，版本差異由 R2 列出。2026/12/07 於 Colab（scikit-learn 1.6.1）以重現捷徑實測：R2 九項均與報告版本一致（含巢狀 CV 25 摺）。另，M10 之 LASSO（liblinear）未固定 `random_state`（開啟測試集前之程式，依規定不修改）；於沙盒（scikit-learn 1.9.1、多核心）重跑兩次時，巢狀 CV 各有 2／25 摺擇選不同，可能來自套件版本或平行運算之隨機性。主要比較、切分、ICC 與定版模型之測試集結果均不受影響。

## 防洩漏設計（對應課程「洩漏自我稽核五問」）

- 切分單位為病人；左右海馬迴合併為同一人之不對稱特徵。
- 切分前僅執行逐一受試者運算（前處理、萃取、不對稱指標）。
- ComBat、ICC 篩選、冗餘移除、標準化、LASSO 均於交叉驗證摺內執行；模型 C 之訓練集 CV AUC 以巢狀交叉驗證估計。
- 保留測試集僅開啟一次（`open_test_once()` 第二次呼叫即報錯）；開啟前以 Git tag `pre-test-lock` 標記程式與設定版本。

## 真實資料下載與存放

- 執行順序：M1 世代篩選 → M2 逐人下載 → M3 對齊檢查與品管縮圖 → M4／M5 萃取 → M6 FLAIR 配準檢查圖 → 品管判讀（人工，可與 M5 同時進行）→ M7 品管判定匯入 → M8 切分 → M9 產生 `meta.csv` → M10 建模 → M11 保留測試集。
- `meta.csv`：`_batch` 為 T1 掃描儀型號三群（B12）；`_age` 為掃描時年齡級距下限（B14）；另含 `_sex`、`vol_ai`、`hs`、`ilae1`、`flair_thickness_mm`。
- 影像組學特徵：T1 全部 107 個＋FLAIR 一階 18 個，共 125 個（B13）。多數 FLAIR 為 3–5 mm 厚切，故不採用 FLAIR 紋理特徵。
- `config/figshare_freesurfer_files.csv`：figshare freesurfer_zip 之 542 個檔案清單（file_id、檔名、大小、MD5），2026/11/27 取得；下載時逐檔核對 MD5。
- Drive 端每位受試者一個資料夾 `subjects/sub-<ID>/`：`T1w.nii.gz`、`FLAIR.nii.gz`、JSON、`aseg.nii.gz`、`orig.nii.gz`、`aseg.stats`、`hbt_lh.nii.gz`、`hbt_rh.nii.gz`、`flair_to_t1.tfm`、`features.json`。影像僅存於 Drive，不納入 repo。
- 品管：M3 產生 `qc/qc_page_*.png`（不顯示側別與病理）及 `qc/qc_decisions_template.csv`；判讀結果填入 `qc/qc_decisions_A.csv`（收／退），由 M7 檢核後寫入正式檔 `qc_decisions.csv`。

## 分割穩定性與特徵篩選設定

- 分割：IDEAS 公開、經人工檢查之 FreeSurfer 7.3.2 `aseg`（海馬迴 17／53；杏仁核 18／54 為探索性對照）。
- 兩套分割（B11）：FreeSurfer `aseg`（主要）與 FreeSurfer 海馬迴亞區模組之 HBT（`[lr]h.hippoAmygLabels.HBT.FSvoxelSpace.mgz`，取標籤 226／231／232）。兩者之 Dice 輸出於 `volumes_alignment.csv`。
- ICC：ICC(3,1)，以 aseg 與 HBT 兩套分割於**左右不對稱指標**層級計算，門檻 0.75，僅用訓練摺受試者；無 HBT 之 7 人不參與 ICC 計算（B15）。
- 擾動（探索性）：aseg 另行 1 體素侵蝕與膨脹（SimpleITK，3D）並萃取；擾動強度輸出於 `perturbation_stats.csv`，擾動 ICC 輸出於 `icc_train_final.csv`，僅報告，不用於篩選。
- 摺內順序：ComBat（以 aseg 版本估計，同一參數套用至 HBT 版本）→ ICC → 冗餘移除（Spearman |ρ| ≤ 0.90，以 `vol_ai` 為參照）→ 標準化 → LASSO（≤ 5 個）。
- 上述設定均於開啟測試集前寫定（B1–B4：2026/11/25；B11：2026/11/27；B12–B15：2026/12/01），載明於 `docs/計畫書補充說明_20261125.md`。

## 輸出檔（`results/`，執行後產生）

| 檔案 | 內容 |
|---|---|
| `features_AI_v0/hbt/ero/dil.csv` | 原始版特徵矩陣（aseg／HBT／侵蝕／膨脹之不對稱指標） |
| `features_AI_filtered_train.csv`、`features_AI_filtered_test.csv` | 篩選後版特徵矩陣（ICC＋冗餘移除後） |
| `perturbation_stats.csv` | 遮罩擾動強度 |
| `stability_summary.json`、`icc_train_final.csv` | ICC 與篩選摘要 |
| `nested_cv_C.csv`、`selection_frequency_C.csv` | 模型 C 巢狀 CV 結果、穩定度選擇頻率 |
| `test_results.csv`、`fig_test.png`、`selected_features_C.csv` | 保留測試集結果（僅開啟一次） |
| `versions.json` | 套件版本 |
| `test_ids.csv`、`flow.csv`、`qc_decisions.csv` | 測試集名單、排除流程人數、品管判定（收／退） |
| `meta.csv` | 逐一受試者之臨床與掃描資訊（批次、年齡級距、性別、`vol_ai`、HS、ILAE） |
| `test_subgroups_B17.csv`、`main_comparison.json` | 探索性子群（B17）；主要比較之 ΔAUC、95% CI、DeLong P |
| `table1_baseline.csv`、`report/fig_*.png` | 報告用基本資料表與圖（M12） |
| `m13_ilae1_sensitivity.csv`、`test_predictions.csv` | 事後探索：術後 ILAE 1 敏感度分析；定版模型之測試集預測機率（M13-1） |
| `features_AMY_v0.csv`、`features_AMY_hbt.csv` | 事後探索：訓練集 168 人之杏仁核不對稱特徵（aseg／HBT；M13-2 直接讀取，不需影像） |
| `m13_amygdala_nested_cv.csv`、`m13_specificity_summary.json` | 事後探索：杏仁核特異性對照（訓練集巢狀 CV，逐摺與海馬迴配對） |
| `repro_check.csv` | 2026/12/07 Colab 重現捷徑之 R2 比對結果（九項均一致） |
| `MANIFEST.csv` | 上列各檔之大小與 MD5（R1 據以核對前 22 個檔案）；M12、M13 之輸出亦列入 |

## 可重現性

- OpenNeuro 資料集編號與版本：`ds005602` v1.0.0（2024/10/28，doi:10.18112/openneuro.ds005602.v1.0.0），僅含原始 T1w 與 FLAIR。
- 臨床資料表：figshare tables_metadata 之 `Metadata_Release_Anon.csv`（置於 Drive 之 `metadata/`，不納入 repo）。原始表有一列完全重複（ID 209），程式去除後為 442 人；原始檔不修改。
- FreeSurfer：figshare freesurfer_zip，每人一個 `<ID>.tar.gz`，下載連結格式為 `https://ndownloader.figshare.com/files/<file_id>?private_link=b13b8bb41390d3f7a088`。2026/11/27 實測 `figshare.com/ndownloader/...` 對程式下載回傳驗證頁，須使用 `ndownloader.figshare.com` 網域。
- 取出檔案：`mri/aseg.mgz`、`mri/orig.mgz`、`stats/aseg.stats` 及左右 `hippoAmygLabels.HBT.FSvoxelSpace.mgz`（B11）。
- HBT 缺漏（B15）：7 人（ID 70、71、317、351、358、415、416）之 FreeSurfer 未執行海馬迴亞區模組，無 HBT 檔；保留建模，僅於訓練摺內 ICC 排除（受試者資料夾以 `no_hbt` 標記）。
- 隨機種子 2026；分析設定僅載明於 `config/analysis.yaml`（PyRadiomics 參數僅載明於 `config/params.yaml`），建模開始後不再擴充。
- M5 運算設定：兩位受試者平行處理（Colab 免費版 2 核心），SimpleITK 每程序固定 1 條執行緒。ITK 隨機取樣配準（FLAIR→T1）之結果隨執行緒數略有差異，固定後結果與平行人數無關。M5 結束時擇一人於主程序重算，並與存檔結果比對。進度寫入 Drive 之 `ideas_radiomics/progress.txt`。
- `requirements-colab.txt` 為 notebook 實際安裝之套件；`requirements.txt` 為完整環境（Colab 內建套件僅核對，不強制改版，差異寫入 `versions.json`）。

## 進度

參照 `docs/project_plan.xlsx`。期末口頭報告 W17–W18（12/24、12/31）；實作成果 W18（12/31）繳交。
