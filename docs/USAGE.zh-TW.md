# 完整使用指南

[專案首頁](../README.zh-TW.md) · [English](USAGE.md)

## 我的閱讀器適用嗎？

大量轉換前，先確認兩件事。

1. **能否匯入自己的字型？** 閱讀器必須支援輸出格式。TrueType 輪廓會輸出 TTF，CFF1 輪廓會輸出 OTF。若閱讀器只接受 TTF，請從 TrueType 字型開始。
2. **這本書能否更換內文字型？** 建議先用能自由換字型、可重排版的 EPUB 試讀。工具只處理字型檔，無法改變掃描圖片中的文字、改寫 PDF 或強制覆蓋書籍內嵌的樣式。

一般用途建議先加上 `--no-simplify`，略過專為 [Xteink X3 上的 Witch(hunt) Reader](XTEINK-X3.zh-TW.md) 設計、預設啟用的點數簡化步驟。工具仍會列出 X3 的限制，其他閱讀器的限制可能不同。

Kobo、FBReader 和 KOReader 使用者可以參考[安裝範例](#安裝到閱讀器)，或從下表選擇適合的操作。

| 想做的事 | 範例 |
| --- | --- |
| 從單一 Regular 檔案開始 | [芫荽](#快速開始) |
| 加粗一組 Regular 和 Bold | [GenKiMin2TW](#genkimin2tw) |
| 自動辨識目錄內的四種樣式 | [PT Serif](#pt-serif) |
| 用萬用字元依檔名選取同一家族 | [Alegreya（萬用字元）](#選取檔案萬用字元) |
| 從多個 OTF 檔案中挑選兩種樣式 | [Bitter Pro](#bitter-pro) |
| 從混有多個家族的目錄指定檔案 | [Alegreya](#alegreya) |
| 為 X3 準備大型字型家族 | [大型 CJK 字型家族](XTEINK-X3.zh-TW.md#大型-cjk-字型家族) |
| 比較相同字重下的換行位置 | [比較兩種字寬模式](#比較兩種字寬模式) |
| 一次處理多個家族 | [批次轉換](#批次轉換) |
| 查出哪些字在 X3 上可能無法顯示 | [查詢超限字形](XTEINK-X3.zh-TW.md#查詢超限字形) |

## 快速開始

需要 Python 3.11 以上版本。以下指令適用於 Linux 或 macOS。請在專案根目錄建立虛擬環境並安裝工具。`freetype-py` 需要能載入 FreeType，部分預先編譯的套件已包含這個函式庫。

```sh
git clone https://github.com/sungyachang/font-embolden.git
cd font-embolden
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
font-embolden --help
```

請自備靜態字型，將 `FONT` 改為實際檔案路徑。可將 `--family` 後的 `Iansui` 換成自己的家族名稱前綴；僅在來源授權允許修改版沿用原名稱時，才省略此選項。

```sh
FONT="./fonts/Iansui-Regular.ttf"
font-embolden inspect "$FONT"
font-embolden build "$FONT" --family Iansui --no-simplify -o output
font-embolden verify output
```

```text
output/
├── Iansui-K05/
│   ├── Iansui-K05-Regular.ttf
│   └── manifest.json
├── Iansui-K10/
│   ├── Iansui-K10-Regular.ttf
│   └── manifest.json
└── Iansui-K15/
    ├── Iansui-K15-Regular.ttf
    └── manifest.json
```

想稍微加深筆畫，可從 **K05** 開始。想要更明顯的效果，可先試 **K10**。選用 K15 前，建議用平常的閱讀字級檢查繁複漢字的筆畫間隙與標點。

## 字重級距

當 Regular 或 Italic 的來源字重為 400 時，各級距的理論筆畫增量如下。

| 後綴 | KOReader 設定 | OS/2 目標字重 | 每 em 為 1000 單位時的增量 |
| ---- | ------------- | ------------: | -------------------------: |
| K05  | +½            |           450 |                     7.8125 |
| K10  | +1            |           500 |                    15.625  |
| K15  | +1½           |           550 |                    23.4375 |

Regular 與 Italic 的目標固定為 450、500、550，必須高於來源字重。Bold 與 Bold Italic 以各自原始字重為基準，分別增加 50、100、150。例如 700 的 Bold 在 K10 變成 800，600 的 Bold 則變成 700。若計算結果超過 1000，請改用較低級距或 `--keep-bold`。

KOReader 有時會直接選用已安裝的 Medium。本工具固定從所選輪廓合成字重，不做字重插值或可變字型實例化。輸出時會更新各家族的名稱、樣式關聯及字形邊界等資料。

## 使用範例

每次執行處理一個家族。支援獨立的靜態單色 TTF 或 OTF 檔案，輪廓格式可為 TrueType `glyf` 或 CFF1，包含標準 CID-keyed CFF1。不支援 TTC／OTC 字型集合、可變字型、CFF2、彩色字型及採用非標準縮放矩陣的 CFF 字型。

請將 `./fonts` 換成實際的字型目錄。以下範例使用不同家族名稱或輸出位置，可以依序執行。若之前已產生同名家族，試做時請換一個新的輸出目錄。

### GenKiMin2TW

若手上只有 Regular 和 Bold，想先試 **+½**，直接指定兩個檔案並加上 `--levels 0.5`。即使檔名結尾只有 `-R` 和 `-B`，工具也能從這兩個檔案的字重資料辨識樣式。

```sh
font-embolden build ./fonts/GenKiMin2TW-R.ttf ./fonts/GenKiMin2TW-B.ttf \
  --family GenKiMin2TW --levels 0.5 --no-simplify -o output
font-embolden verify output/GenKiMin2TW-K05
```

輸出一個家族，Regular 從 400 加粗到 450，Bold 從 700 加粗到 750。加上 `--keep-bold` 則保留 700 的原始粗體。

```text
output/GenKiMin2TW-K05/
├── GenKiMin2TW-K05-Regular.ttf
├── GenKiMin2TW-K05-Bold.ttf
└── manifest.json
```

### PT Serif

如果目錄裡只有一個家族，可以先用 `inspect` 確認工具辨識出的樣式，再一次產生三個級距。

```sh
font-embolden inspect "./fonts/PT Serif"
font-embolden build "./fonts/PT Serif" --family PageSerif --no-simplify -o output
```

來源若具備 Regular、Italic、Bold、Bold Italic 四種樣式，會在三個目錄中產生共 **12 個字型檔**。工具只掃描目錄的第一層，會參考名稱、字重、樣式旗標及檔名。若 `inspect` 顯示某個檔案的樣式為 `null`，自動選擇時會略過該檔案。

### 選取檔案：萬用字元

若 Alegreya、Alegreya Sans 和 Alegreya SC 放在同一目錄，使用 `Alegreya-*.ttf` 可選取檔名以 `Alegreya-` 開頭的靜態字型檔。以下範例假設檔名採用這個慣例；請依實際檔案調整。

```sh
font-embolden inspect "$HOME/Documents/Fonts/Alegreya Family"/Alegreya-*.ttf

font-embolden build "$HOME/Documents/Fonts/Alegreya Family"/Alegreya-*.ttf \
  --family QuietPage --no-simplify -o output/wildcard
```

Bash 和 Zsh 會在執行指令前展開萬用字元。目錄名稱有空格時，請引用目錄路徑，將萬用字元留在引號外。

### Bitter Pro

若目錄中有許多 OTF 檔案，但只需要 Regular 與 Italic，直接列出這兩個檔案即可。兩種樣式都會加粗至 **+1**，並保留 CFF1 輪廓格式。

```sh
F="./fonts/Bitter Pro"
font-embolden build "$F/BitterPro-Regular.otf" "$F/BitterPro-Italic.otf" \
  --family MeadowSerif --levels 1 --no-simplify -o output
font-embolden verify output/MeadowSerif-K10
```

### Alegreya

若目錄裡同時有 Alegreya、Alegreya Sans、Alegreya SC，或含有 macOS 的 `._` 附屬檔案，可能遇到樣式重複或檔案讀取失敗。以下指令明確指定 Alegreya 襯線字型的四種樣式，只產生 **+½** 和 **+1½**。

```sh
F="./fonts/Alegreya Family"
font-embolden build \
  --regular "$F/Alegreya-Regular.ttf" \
  --italic "$F/Alegreya-Italic.ttf" \
  --bold "$F/Alegreya-Bold.ttf" \
  --bold-italic "$F/Alegreya-BoldItalic.ttf" \
  --family RiverText --levels 0.5 1.5 --no-simplify -o output
```

手動指定的路徑優先，沒有的樣式可以省略。這個範例會在 `RiverText-K05` 與 `RiverText-K15` 各產生四個字型檔，包含斜體與粗斜體。

### 比較兩種字寬模式

以芫荽為例，同樣加粗至 **+1**，分別使用兩種字寬模式。指定不同家族名稱後，兩個版本就能同時安裝，直接在閱讀器裡切換比較。

```sh
FONT="./fonts/Iansui-Regular.ttf"
font-embolden build "$FONT" --family IansuiFlow --metrics koreader --levels 1 --no-simplify -o output/comparison
font-embolden build "$FONT" --family IansuiFixed --metrics preserve --levels 1 --no-simplify -o output/comparison
font-embolden verify output/comparison
```

請固定頁邊距和字級，閱讀同一段文字。以受測的芫荽為例，原本前進寬度為 1000 單位的全形字，在 `IansuiFlow-K10` 會增加到 1016，在 `IansuiFixed-K10` 則維持 1000。可比較換行位置，並檢查相鄰字的筆畫是否相連。

### 批次轉換

用 shell 迴圈處理多個家族，每次執行只讀取一個目錄。任一步驟失敗時，子 shell 就會停止，原本的 shell 設定不受影響。

```sh
(
  set -e
  for pair in "PT Serif|PageSerif" "Bitter Pro|MeadowSerif"; do
    dir=${pair%|*}
    family=${pair#*|}
    font-embolden build "./fonts/$dir" --family "$family" --levels 0.5 --no-simplify -o output/batch
  done
  font-embolden verify output/batch
)
```

## 比較新舊粗體

兩次都從原始檔建置。若要在閱讀器上並存，請分別指定不同的家族名稱。

```sh
font-embolden build "./fonts/PT Serif" --family AllStyles --levels 1 -o output
font-embolden build "./fonts/PT Serif" --family NativeBold --keep-bold --levels 1 -o output
```

`manifest.json` 的 `keep_bold` 記錄這次選擇。加粗的檔案另有 `strength`，即使 `--metrics preserve` 讓字寬增量為零，輪廓仍會加粗。

## 建置選項

| 選項 | 用途 |
| --- | --- |
| `-o DIR`、`--output DIR` | 必填。指定輸出根目錄，每個級距各有一個子目錄。 |
| `--levels 0.5 1 1.5` | 預設產生全部三個級距。使用位置參數指定來源時，請將級距列表放在來源之後。 |
| `--family NAME` | 指定家族名稱前綴，限 1 至 40 個 ASCII 英文字母或數字。預設從來源家族名稱移除其他字元。 |
| `--keep-bold` | 保留 Bold 與 Bold Italic 的輪廓、字重、字寬，仍會更新家族名稱和樣式關聯。 |
| `--metrics koreader` | 預設模式。增加非零的水平前進寬度，包含空格，換行位置可能改變。 |
| `--metrics preserve` | 保留原始前進寬度，讓筆畫向左右擴展並保持置中。間距較窄的字形可能相連。 |
| `--no-simplify` | 略過 X3 點數簡化，建議其他閱讀器使用。此選項不影響字重及字寬策略。 |
| `--force` | 僅在既有家族目錄內的檔案仍符合清單時，才允許替換整個家族。 |

執行 `font-embolden build --help` 可查看全部參數及四種樣式的指定方式。

## 安裝到閱讀器

依快速開始的範例建置後，先執行 `font-embolden verify output`。請在電腦保留完整輸出目錄與清單檔。第一次試用可只安裝一個級距，例如 `output/Iansui-K10/` 內的字型檔。若家族有多種樣式，請一併安裝同一級距的斜體、粗體和粗斜體。

下列官方文件說明各閱讀器的**自訂字型匯入方式**。本專案尚未在這些閱讀器上測試產生的字型。

| 閱讀器 | 字型檔放置方式 |
| --- | --- |
| [Kobo 電子書閱讀器](https://help.kobo.com/hc/en-us/articles/13009477876631-Load-fonts-onto-your-Kobo-eReader) | 透過 USB 連線，將 TTF 或 OTF 檔案直接複製到裝置的 `fonts` 目錄。若目錄不存在，可自行建立。 |
| [FBReader Android 版 3.8 以上](https://fbreader.org/en/faq/question/preferences/fonts) | 將 TTF 或 OTF 檔案放進記憶卡上的資料夾，再到 **Settings → Fonts** 選取該資料夾。 |
| [KOReader](https://koreader.rocks/koreader-user-guide.pdf#page=13) | 將支援的字型檔放進 KOReader 安裝目錄下的 `fonts` 資料夾。KOReader 可能再套用自己的字重調整，實際顯示的字重可能與檔案標示的不同。 |

若使用其他裝置，請依閱讀 App 的字型匯入說明操作。`output/` 中每個家族各有一個目錄，方便在電腦上管理。安裝時的目錄結構則依閱讀器而定。

**用實際書頁比較效果。** 選取新家族，固定字級與頁邊距，比較同一段內文的換行、標點、重音符號、複雜漢字及各種樣式。若文字看起來完全沒變，請確認書籍是否強制使用出版社指定的字型。若顏色太深，請檢查閱讀器是否另外調高了字重或對比度。

## 驗證範圍與警告

工具先在暫存目錄建立並驗證字型，再逐一移入輸出目錄。建置時保留來源檔，檢查字形順序、字元對應、排版表格與前進寬度，使用 `--keep-bold` 時另會核對保留的粗體輪廓。已修改的 TrueType 輪廓會移除失效的微調指令，輸出檔也會移除失效的數位簽章。請勿同時對相同目標目錄執行多次建置。

`verify` 會檢查檔案清單、SHA-256 雜湊值、字型校驗和及字形載入，也會列出 `X3 risks`。這個數字只計算超過受測 X3 韌體限制的字形。數字大於零時，字型檔仍可能有效。即使為零，也不保證每台閱讀器都能載入整個家族。請查看各家族 `manifest.json` 中對應檔案的欄位。

| 欄位 | 意義 |
| --- | --- |
| `simplified` | 為符合點數限制而簡化的字形 ID。 |
| `degenerate` | FreeType 無法加粗的字形 ID。 |
| `oversize` | 仍超限的字形 ID，以及各自的點數和輪廓數。 |
| `at_risk` | 對應到超限字形的 Unicode 碼位。部分字形沒有直接對應的碼位。 |

### 常見錯誤

| 訊息 | 處理方式 |
| --- | --- |
| `Multiple candidates` 或 `Multiple families` | 參考 [Alegreya 範例](#alegreya)，手動指定各樣式的檔案。 |
| `FileExistsError` | 換一個輸出目錄。確認不再需要原有家族且驗證通過後，才用 `--force` 替換。 |
| `Modified output` | 保留現有變更，另選目錄建置。多放一個檔案也可能觸發此檢查。 |
| `No output manifests` | 指定產生的家族目錄或其上一層目錄。只有字型檔的副本無法用這個方式驗證。 |

## 效果差異與開發測試

另一次先前的 Linux 測試中，當時範例產生的 54 個字型檔都通過 OpenType Sanitizer，Fontconfig 也辨識出每個檔案預期的家族名稱與樣式。這項測試涵蓋檔案結構與命名，未測試各閱讀器如何選用字型或繪製書頁。

在[參考測試](../VALIDATION.md)的 238 組無微調（hinting）對照中，每組樣本的總墨量最大絕對相對誤差為 **0.387%**。啟用 FreeType 預設微調後，這個數字升至 **10.168%**。測試以 FreeType 重現 crengine 的即時加粗流程。座標取整、微調、文字排版、閱讀器的渲染引擎與螢幕都會影響實際效果。上述數據只代表受測樣本，無法用來預測特定裝置的顯示誤差。

基本測試會自行產生測試字型。安裝後，在專案根目錄執行以下指令。

```sh
python -m unittest discover -s tests -v
```

[演算法與驗證文件（英文）](../VALIDATION.md)收錄上游原始碼連結、測試字型、選用的 Reader 主機端驗證流程，以及產生對照圖和試閱 EPUB 的方法。

## 授權

本專案的 [MIT 授權](../LICENSE) 僅適用於程式碼與文件，不涵蓋輸入或輸出的字型。請確認來源字型允許修改及所需的再散布。若授權設有保留字型名稱（Reserved Font Name，RFN），使用 `--family` 指定完全不同的名稱；僅附加 K05／K10／K15 不足以避開此限制。工具不會自動判定授權或完整執行授權條款。詳見[字型授權與來源](FONT-LICENSES.zh-TW.md)。
