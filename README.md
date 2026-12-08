# 海馬迴 MRI 影像組學輔助內側顳葉癲癇側化

課程「人工智慧於醫學影像組學的分析與應用」學期專題（115 學年度第 1 學期）｜朱凱麟 815010026

**三行摘要**
1. **安裝**：於 Colab 開啟重現用 notebook（[reproduce_W18.ipynb 從 GitHub 開啟](https://colab.research.google.com/github/daniel-ndmu/radiomics-hippocampus-tle/blob/main/notebooks/reproduce_W18.ipynb)）；第一格自動 clone 本 repo 並安裝 `requirements-colab.txt`。
2. **執行**：選單「執行階段 → 全部執行」；**不需修改任何儲存格、不需下載影像、不需 Google Drive**，約 15–30 分鐘。
3. **結果**：M11 印出主要比較 ΔAUC(C − A) = 0.005（95% CI −0.005–0.022），DeLong P = 0.3695；R2 印出「✓ 全部與報告版本一致」，或「✓ 主要結果與報告版本一致」（僅巢狀 CV 有微小差異，見第六節）。

研究問題：術前 MRI 雙側海馬迴之影像組學不對稱特徵，於「海馬迴體積不對稱＋年齡組＋性別」基準模型（模型 A）之外，能否提升藥物難治型內側顳葉癲癇（mTLE）左右側化之鑑別力（模型 C）。
主要假說：於事先切出、僅開啟一次之保留測試集上，AUC(C) − AUC(A) ≥ 0.05，且模型 C 之巢狀 CV AUC − 測試 AUC < 0.05。

---

## 一、環境

- 執行平台：Google Colab（Python 3.13，免費版 2 核心即可）。
- 套件：M0-1 依 `requirements-colab.txt` 安裝 PyRadiomics（GitHub commit 8ed5793）、neuroCombat 0.2.12、SimpleITK 2.5.8、nibabel、**scikit-learn 1.6.1**；其餘使用 Colab 內建套件。完整環境列於 `requirements.txt`。
- 實際版本於 M0-3 寫入 `versions.json`；與報告版本（`results/versions.json`）不同之套件由 R2 列出。M0-3 若顯示 PyYAML 等版本與 `requirements.txt` 不同（Colab 內建套件更新），僅影響設定檔讀取，不影響數值。
- 路徑：重現時全部輸出存於 `/content/ideas_radiomics_repro/`（R0 設定）；完整重跑時存於 Drive 之 `ideas_radiomics/`（M0-3 設定）。路徑僅於此二格設定。

## 二、版本

| 項目 | 版本 |
|---|---|
| 影像資料 | OpenNeuro `ds005602` v1.0.0（2024/10/28，doi:10.18112/openneuro.ds005602.v1.0.0），原始 T1w 與 FLAIR |
| FreeSurfer 分割 | IDEAS 公開、經人工檢查之 FreeSurfer 7.3.2（figshare freesurfer_zip；檔案清單與 MD5 見 `config/figshare_freesurfer_files.csv`） |
| 臨床資料表 | figshare tables_metadata 之 `Metadata_Release_Anon.csv`（不納入 repo；重現時以 `results/cohort.csv` 取代，見第三節） |
| 程式 | 主 notebook `notebooks/hippocampal_radiomics_TLE_colab_v2.ipynb`（完整流程 M0–M13、R0–R2、Q2）；重現用 `notebooks/reproduce_W18.ipynb`（14 格，由主 notebook 產生）。本 repo；開啟測試集前之定版為 Git tag `pre-test-lock`（c983dbb，2026/12/02）。之後僅新增儲存格（R0、R1、M12、M13、R2），原有程式格未修改 |
| 事先寫定之設定 | `config/analysis.yaml`（M0-2 逐項核對）；PyRadiomics 參數 `config/params.yaml`（檔首註解載明前處理與重取樣設定） |
| 隨機種子 | 2026（切分、交叉驗證、bootstrap、隨機森林）；LASSO（liblinear）未固定，見第六節 |

引用：Taylor PN, et al. The Imaging Database for Epilepsy And Surgery (IDEAS). *Epilepsia*. 2025;66(2):471–481. doi:10.1111/epi.18192。**本 repo 不含任何影像或臨床原始表。**

## 三、執行順序

### 路線一：重現報告數字（建議；約 15–30 分鐘）

**`notebooks/reproduce_W18.ipynb` →「全部執行」。** 該檔之 14 個程式格由主 notebook 原樣複製，依下列順序排列（以 `python notebooks/build_reproduce_notebook.py --check` 核對逐格相同）；於主 notebook 中依同一順序逐格執行亦可：

> M0-1 → M0-2 → M0-3 → **R0** → M8 → M10-1 → M10-2 → M11 → M12-1 → M12-2 → M4 → M13-1 → M13-2 → R2

- 不需修改任何儲存格（M0-2 之 `DEMO_MODE` 維持預設，R0 自動切換為重現模式）。
- R0 自 `results/` 還原切分前之逐一受試者輸出：四版本特徵矩陣、`meta.csv`、`qc_decisions.csv`、`perturbation_stats.csv`，以及世代名單 `cohort.csv`（受試者 ID 與切除側，依 M1 篩選順序）與排除流程 `flow.csv`；逐檔以 `results/MANIFEST.csv` 之 MD5 核對。
- 自 M8 切分起重新計算全部跨受試者統計量（ComBat、ICC、冗餘移除、標準化、LASSO）與模型；M11 重新以定版模型預測測試集（同一程式、同一資料，屬重現，非新增之測試集使用）。
- M4 僅定義前處理函式；M13-2 直接讀取 `results/features_AMY_*.csv`，不需影像。
- R2 逐檔比對九項輸出與報告版本，結果存於 `repro_check.csv`。

### 路線二：完整重跑（約 6–8 小時，需 Google Drive）

> M0-1 → M0-2（改 `DEMO_MODE = False`）→ M0-3 → M1 → M2 → M3 → M4 → M5 → M6 →〔品管判讀〕→ M7 → M8 → M9 → M10 → M11 → M12 → M4 → M13（R0、R1、R2 不需執行）

- 須將 `Metadata_Release_Anon.csv` 置於 Drive 之 `ideas_radiomics/metadata/`。
- 下載 244 人之 T1、FLAIR 與 FreeSurfer 輸出（流量約 50 GB，Drive 約 5 GB）；M5 萃取約 3.2 小時，M13-2 杏仁核萃取約 2 小時；M2、M5、M13-2 均可續跑。
- 品管判讀為人工步驟；重跑者可將 `results/qc_decisions.csv` 置於 Drive 之 `ideas_radiomics/`，略過判讀與 M7。
- 示範模式（`DEMO_MODE = True`，預設）以 PyRadiomics 示範影像與模擬特徵演練流程，**示範數字非研究結果**。
- R1 為以臨床原始表重建世代之替代重現路線（M0 → M1 → R1 → M8 …），一般重現請用 R0。

## 四、預期輸出

| 項目 | 預期值 | 印出之儲存格 | 檔案（`results/` 為報告版本） |
|---|---|---|---|
| 世代與切分 | 244 → 品管 240；訓練 168（左 93／右 75）、測試 72（左 40／右 32） | R0、M8 | `flow.csv`、`test_ids.csv` |
| ICC 篩選 | ICC ≥ 0.75：73／125（ICC 樣本 165）；與體積重複移除 11；冗餘後 20 | M10-2 | `stability_summary.json`、`icc_train_final.csv` |
| 訓練集 CV AUC | A 0.968、B 0.960、C 0.964（巢狀；重跑可能 ±0.001）、C-RF 0.964 | M10-2 | `test_results.csv`、`nested_cv_C.csv` |
| **主要比較** | **測試 AUC A 0.985、C 0.991；ΔAUC 0.005（−0.005–0.022），DeLong P = 0.3695；B6 判定「本樣本無法證明增量」** | M11 | `main_comparison.json`、`test_results.csv` |
| 假說第二條 | 巢狀 CV − 測試 = −0.027（重跑可能 ±0.002；< 0.05，通過） | M11 | `test_results.csv` |
| 探索性子群（B17） | 體積不明確 n = 34：A 0.932、C 0.957、ΔAUC 0.025（−0.022–0.096） | M11 | `test_subgroups_B17.csv` |
| 基本資料表與報告用圖 | 測試集 HS 90.3%、訓練集 81.5% | M12-1、M12-2 | `table1_baseline.csv`、`report/fig_*.png` |
| 事後探索：ILAE 1 | ILAE 1（n = 34）A、C 均 1.000；ILAE 2–5（n = 36）ΔAUC 0.022（0.000–0.065） | M13-1 | `m13_ilae1_sensitivity.csv` |
| 事後探索：杏仁核 | 海馬迴 C − A −0.005 ± 0.014；杏仁核 +0.001 ± 0.010（兩者均近 0；重跑可能 ±0.002） | M13-2 | `m13_specificity_summary.json` |
| 重現比對 | 九項「一致」；巢狀 CV 相關項目可能標「一致＊／差異＊」 | R2 | `repro_check.csv` |

2026/12/07 於 Colab（scikit-learn 1.6.1）實測兩次：R1 路線九項全部一致；R0 路線（全新執行階段、未掛載 Drive）巢狀 CV 有 1／25 摺內層擇選不同（模型 C 之 CV AUC 0.965、CV − 測試 −0.025），其餘各項均一致。2026/12/08 以 `reproduce_W18.ipynb` 於全新執行階段「全部執行」（commit f797e9a，約 15 分鐘）：R2 印出「✓ 主要結果與報告版本一致」；巢狀 CV 第 12 摺內層擇選不同（`nested_cv_C.csv`、`selection_frequency_C.csv` 標「差異＊」），模型 C 之 CV AUC 仍為 0.964，其餘七項一致。三次實測不同之摺各異，確認為 liblinear 之執行間隨機性。輸出檔之完整說明見第五節。

---

## 五、資料與設計說明

### 防洩漏設計（對應課程「洩漏自我稽核五問」）
- 切分單位為病人；左右海馬迴合併為同一人之不對稱特徵。
- 切分前僅執行逐一受試者運算（前處理、萃取、不對稱指標、分割品管）。
- ComBat、ICC 篩選、冗餘移除、標準化、LASSO 均於交叉驗證摺內執行；模型 C 之 CV AUC 以巢狀交叉驗證估計。
- 保留測試集僅開啟一次（`open_test_once()` 第二次呼叫即報錯）；開啟前以 Git tag `pre-test-lock` 標記程式與設定版本。

### 分割穩定性與特徵篩選
- 分割：FreeSurfer `aseg` 海馬迴 17／53（主要）；第二套分割為海馬迴亞區模組之 HBT（`[lr]h.hippoAmygLabels.HBT.FSvoxelSpace.mgz`，標籤 226／231／232；B11）。
- ICC(3,1)：以 aseg 與 HBT 於**左右不對稱指標**層級計算，門檻 0.75，僅用訓練摺受試者；無 HBT 之 7 人不參與（B15）。
- 擾動（探索性）：aseg 1 體素侵蝕與膨脹（SimpleITK，3D）；強度見 `perturbation_stats.csv`，擾動 ICC 見 `icc_train_final.csv`，僅報告，不用於篩選。
- 摺內順序：ComBat（批次＝T1 掃描儀型號 3 群，B12）→ ICC → 冗餘移除（Spearman |ρ| ≤ 0.90，以 `vol_ai` 為參照，B1）→ 標準化 → LASSO（≤ 5 個）。
- 前處理（M4，逐一受試者）：N4 → B-spline 重取樣 1 mm 等向 → 腦組織 z 分數截斷 ±3；FLAIR 剛體配準至 T1。特徵：T1 107 個＋FLAIR 一階 18 個，共 125 個（B13）。
- 上述設定均於開啟測試集前寫定，載明於 `docs/計畫書補充說明_20261125.md`（B1–B17）。

### 完整重跑之資料存放（Drive）
- 每位受試者一個資料夾 `subjects/sub-<ID>/`：`T1w.nii.gz`、`FLAIR.nii.gz`、JSON、`aseg.nii.gz`、`orig.nii.gz`、`aseg.stats`、`hbt_lh.nii.gz`、`hbt_rh.nii.gz`、`flair_to_t1.tfm`、`features.json`、`features_amy.json`。影像僅存於 Drive，不納入 repo。
- FreeSurfer 下載連結格式：`https://ndownloader.figshare.com/files/<file_id>?private_link=b13b8bb41390d3f7a088`（須用 `ndownloader.figshare.com` 網域）。
- 臨床資料表原始檔有一列完全重複（ID 209），程式去除後為 442 人；原始檔不修改。
- 品管：M3 產生 `qc/qc_page_*.png`（不顯示側別與病理）；判讀填入 `qc/qc_decisions_A.csv`（收／退），由 M7 檢核後寫入 `qc_decisions.csv`。
- 品管第二次盲審（Q2；RQS #2）：M3 以 seed 2026 隨機抽出 24 人；Q2-1 以隨機順序與代碼重繪縮圖，同一判讀者隔週再判，Q2-2 計算判讀者內一致比例、Cohen's κ 與 PABAK。不修改正式品管判定。
- Q2 結果（2026/12/08；第一次判讀 2026/12/02，相隔 6 日）：一致比例 95.8%（23／24）、Cohen's κ 0.65、PABAK 0.92（`results/qc2_summary.json`）。唯一不一致者 sub-70（第一次收、第二次退）：該例為無 HBT 者之一，第二次判讀以缺 HBT 及 aseg 輪廓之疑慮判退；依 B15，無 HBT 者品管僅判 aseg，正式判定維持第一次（收），不重新切分。樣本中第一次退件僅 1 人，κ 受盛行率影響（kappa paradox），故以一致比例與 PABAK 為主要描述。

### 輸出檔（`results/`）

| 檔案 | 內容 |
|---|---|
| `features_AI_v0/hbt/ero/dil.csv` | 原始版特徵矩陣（aseg／HBT／侵蝕／膨脹之不對稱指標；244 人 × 200 欄，建模取 125 欄） |
| `features_AI_filtered_train.csv`、`features_AI_filtered_test.csv` | 篩選後版特徵矩陣（ICC＋冗餘移除後） |
| `cohort.csv`、`flow.csv`、`qc_decisions.csv`、`test_ids.csv` | 世代名單（ID、切除側）、排除流程人數、品管判定、測試集名單 |
| `meta.csv` | 逐一受試者之掃描與臨床資訊（批次、年齡級距、性別、`vol_ai`、HS、ILAE） |
| `perturbation_stats.csv`、`volumes_alignment.csv`、`flair_registration.csv` | 遮罩擾動強度、對齊與兩套分割 Dice、FLAIR 配準 |
| `stability_summary.json`、`icc_train_final.csv` | ICC 與篩選摘要 |
| `nested_cv_C.csv`、`selection_frequency_C.csv`、`selected_features_C.csv` | 模型 C 巢狀 CV、穩定度選擇頻率、定版選入特徵 |
| `test_results.csv`、`main_comparison.json`、`test_subgroups_B17.csv`、`fig_test.png` | 保留測試集結果（僅開啟一次）；主要比較；B17 子群；ROC、校準、決策曲線 |
| `table1_baseline.csv`、`report/fig_*.png` | 基本資料表與報告用圖（M12） |
| `test_predictions.csv`、`m13_*.csv／json`、`features_AMY_*.csv` | 事後探索分析（M13） |
| `repro_check.csv`、`versions.json` | 重現比對結果；報告版本之套件版本 |
| `qc2_result.csv`、`qc2_summary.json` | 品管第二次盲審（Q2）：逐例兩次判定與判讀者內一致比例、κ、PABAK |
| `MANIFEST.csv` | 上列各檔之大小與 MD5 |

## 六、已知偏離與限制（程式面）

- M10 之 LASSO（liblinear）未固定 `random_state`（開啟測試集前之程式，依規定不修改）。巢狀 CV 內層於 AUC 對 C 近乎平坦時，擇選可能隨執行而有 1–2 摺不同：同一 Colab 環境重跑兩次，一次完全一致、一次 1／25 摺不同。受影響者僅模型 C 之巢狀 CV AUC（±0.001）、CV − 測試差距（±0.002）、選擇頻率及 M13-2 之配對差；主要比較、切分、ICC、測試集指標與定版選入特徵均不受影響。R2 以「一致＊／差異＊」標示此類差異。
- 模型 C 之 LASSO 保底規則：12／25 摺最佳 C 為搜尋下界、係數全為 0 時，程式保留 ICC 最高之 1 個特徵；選擇頻率 0.92 主要反映此規則（補充說明「測試集開啟後之發現」）。
- M12、M13、R0–R2 為測試集開啟後新增；M13 標示為事後探索分析，不作為主要結論。跨協定分析未執行。

## 七、RQS 自評（16 項；拿不到之項目列為待辦）

| # | 項目（配分） | 自評 | 依據／待辦 |
|---|---|---|---|
| 1 | 影像取得協定（0~+2） | 部分 | 掃描儀 3 型號、序列與解析度載於 BIDS JSON；多協定以摺內 ComBat 調和。協定非公開標準協定 |
| 2 | 多重分割（0/+1） | 部分 | aseg 與 HBT 兩套分割計算 ICC，另有侵蝕／膨脹擾動。品管僅一位判讀者；判讀者內一致率（相隔 6 日盲審 24 例）95.8%、κ 0.65、PABAK 0.92，尚無判讀者間一致性 |
| 3 | 假體研究（0/+1） | 拿不到 | 回溯性公開資料，無法補做；列為限制 |
| 4 | 多時間點影像（0/+1） | 拿不到 | 每人僅一次術前影像；列為限制 |
| 5 | 特徵縮減或多重檢定校正（−3/+3） | 拿得到 | ICC、冗餘移除、LASSO 均於摺內；生物關聯以 FDR 校正 |
| 6 | 納入非影像變項（0/+1） | 拿得到 | 模型 A、C 含年齡組、性別與海馬迴體積不對稱 |
| 7 | 生物相關性（0/+1） | 部分 | 選入特徵與 HS 病理無關聯（q_FDR 0.647）；非 HS 僅 7 例。待辦：病理定量或他院非 HS 病例 |
| 8 | 臨界值分析（0/+1） | 拿得到 | Youden 切點以訓練集樣本外預測決定 |
| 9 | 判別統計與重抽樣（0~+2） | 拿得到 | AUC、AUPRC；巢狀 CV；1,000 次 bootstrap 95% CI |
| 10 | 校準統計（0~+2） | 部分 | 校準斜率、截距、Brier 與校準曲線（`fig_test.png`）。待辦：以重抽樣估計校準之不確定性 |
| 11 | 前瞻設計並登錄（0/+7） | 拿不到 | 回溯性研究，屬設計取捨 |
| 12 | 驗證（−5~+5） | 部分 | 同院保留測試集（僅開啟一次）。待辦：取得外部資料前不宣稱外部驗證 |
| 13 | 與金標準比較（0/+2） | 部分 | 與現行定量做法（海馬迴體積不對稱）直接比較；完整術前評估資料 IDEAS 未提供 |
| 14 | 潛在臨床效用（0~+2） | 部分 | 測試集決策曲線（`fig_test.png`）；未實際用於臨床 |
| 15 | 成本效益分析（0/+1） | 不適用 | 增量價值未獲證實，成本效益無意義 |
| 16 | 開放科學與資料（0~+4） | 拿得到 | 影像與分割公開（OpenNeuro、figshare）；程式、參數檔、特徵矩陣公開於本 repo |

RQS 最弱三項（口頭報告）：#2 多重分割、#12 驗證、#7 生物相關性。
