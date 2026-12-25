# font-embolden

[English](README.md) · **繁體中文**

[![Tests](https://github.com/sungyachang/font-embolden/actions/workflows/tests.yml/badge.svg)](https://github.com/sungyachang/font-embolden/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**讓喜歡的閱讀字型再厚實一點。**

如果一般字重太淡、粗體又太重，可以製作介於兩者之間的字重，安裝到電子書閱讀器或閱讀 App。font-embolden 是受 KOReader 字重設定啟發的離線命令列工具，使用 FreeType 加粗字形輪廓，生成可獨立使用的靜態 TTF、OTF 字型家族，不需要安裝 KOReader。

最初為 Xteink X3 開發，已由作者確認產生的字型可在執行 [Witch(hunt) Reader](https://github.com/jpirnay/witchhunt-reader) 的 X3 實機使用。

![原始字重、K05、K10、K15 字型效果比較](docs/assets/weight-comparison.png)

*使用實際生成的字型，以固定字級渲染。詳見[比較圖說明](docs/assets/SPECIMEN.md)（英文）。*

## 主要功能

- 三種參考 KOReader 的中間字重：**+½、+1、+1½**。
- 支援中西文字型的靜態 TTF（TrueType）及 OTF（CFF1，含標準 CID-keyed CFF1）。
- 預設從各自的原檔加粗 Regular、Italic、Bold 和 Bold Italic。缺少的樣式不會額外生成。加上 `--keep-bold` 可保留原生粗體與粗斜體。
- 產生獨立可安裝的家族，更新字型名稱及樣式關聯。
- 可選擇 KOReader 式前進寬度擴展，或保留原始水平前進寬度。
- 提供 X3 字形簡化功能，並回報超出光柵化器限制的字形。
- 本機離線處理，保留來源檔案，內建字型驗證。

## 安裝

需要 Python 3.11 以上及 FreeType（部分 freetype-py 套件已包含）。以下指令適用於 Linux/macOS：

```sh
git clone https://github.com/sungyachang/font-embolden.git
cd font-embolden
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

## 快速開始

請自備靜態字型，將範例名稱與路徑改為實際字型檔。

```sh
font-embolden build ./MyFont-Regular.ttf --family MyFont --no-simplify -o output
font-embolden verify output
```

若使用 X3 上的 Witch(hunt) Reader，省略 `--no-simplify` 即可啟用預設的 X3 字形簡化。

```text
output/
├── MyFont-K05/
│   ├── MyFont-K05-Regular.ttf
│   └── manifest.json
├── MyFont-K10/
│   ├── MyFont-K10-Regular.ttf
│   └── manifest.json
└── MyFont-K15/
    ├── MyFont-K15-Regular.ttf
    └── manifest.json
```

選擇喜歡的字重家族，將字型檔安裝到閱讀器，再於可重排版書籍中選用。請在電腦上保留完整輸出目錄及清單檔，方便日後驗證。

## 字重級距

| 家族後綴 | 約略對應 KOReader | Regular / Italic（原始 400） | Bold / Bold Italic（原始 700） |
| --- | ---: | ---: | ---: |
| K05 | +½ | 450 | 750 |
| K10 | +1 | 500 | 800 |
| K15 | +1½ | 550 | 850 |

Regular 和 Italic 的目標字重固定。Bold 和 Bold Italic 從各自的來源字重增加 50、100、150，這是本工具的預設策略。若希望只加粗正文與斜體，請使用 `--keep-bold`。

KOReader 有時會直接選用原生 Medium，本工具則由所提供的輪廓合成字重。微調（hinting）、渲染方式及前進寬度皆可能影響外觀和換行。

### 在 Xteink X3 上閱讀

![GenKiMin Alegreya TW 原始字重與 K05、K10、K15 的三倍放大比較，保留 X3 截圖中的字距](docs/assets/x3/detail.png)

這是 **GenKiMin Alegreya TW** 在 Witch(hunt) Reader 上顯示的同一句話。X3 儲存的截圖只有黑白兩色，圖中使用四個 TTF 字型重建雙階段抗鋸齒（Two-pass）與一般濃度（Normal）的效果，灰階亮度為估計值。

這一頁的原版中文字每字前進 33 像素，三個加粗版都是 34 像素。每字多出的一個像素，讓正文第一行末尾的「裡」移到了下一行。若想保留原始前進寬度，可以使用 `--metrics preserve`。

[比較完整頁面](docs/assets/x3/overview.png) · [查看實機截圖與量測結果（英文）](VALIDATION.md#physical-device-testing)

### X3 全頁閱讀模擬｜Alegreya 與 EB Garamond

同一段《雨後的書店》英文改寫，以 **16 pt、雙階段抗鋸齒（Two-pass）、一般濃度（Normal）** 排版。比較 Alegreya 的 Regular 和 K05，可以看到 *coffee.* 移到下一行，第一頁也因此少了一行後文。

正文使用實際字型模擬，頁尾取自 X3 實機截圖。下方連結可開啟 **528 × 792 像素**的單頁原圖。實機換行與灰階可能略有差異。[模擬方法](docs/assets/SPECIMEN.md#latin)

#### Alegreya

![Alegreya 在 X3 上的全頁閱讀模擬，由左上至右下為 Regular、K05、K10、K15](docs/assets/x3/alegreya.png)

[Regular](docs/assets/x3/alegreya/regular.png) · [K05](docs/assets/x3/alegreya/k05.png) · [K10](docs/assets/x3/alegreya/k10.png) · [K15](docs/assets/x3/alegreya/k15.png)

#### EB Garamond

![EB Garamond 在 X3 上的全頁閱讀模擬，由左上至右下為 Regular、K05、K10、K15](docs/assets/x3/eb-garamond.png)

[Regular](docs/assets/x3/eb-garamond/regular.png) · [K05](docs/assets/x3/eb-garamond/k05.png) · [K10](docs/assets/x3/eb-garamond/k10.png) · [K15](docs/assets/x3/eb-garamond/k15.png)

## 常用指令

```sh
# 檢查來源家族
font-embolden inspect ./fonts/MyFont/

# 從只包含單一家族的目錄產生一種字重
font-embolden build ./fonts/MyFont/ --levels 1 --no-simplify -o family-output

# 沿用舊版行為，保留 Bold 和 Bold Italic 的原始輪廓
font-embolden build ./fonts/MyFont/ --keep-bold -o original-bold

# 保留原始水平前進寬度
font-embolden build ./MyFont-Regular.ttf --levels 0.5 --metrics preserve --no-simplify -o fixed

# 查看所有參數
font-embolden build --help
```

也可直接指定多個字型檔或各樣式的路徑。詳細範例、選項、驗證方式及疑難排解請見[完整使用指南](docs/USAGE.zh-TW.md)。

## 閱讀器相容性

閱讀器須支援匯入輸出的字型格式，以及更換內文字型。來源須為獨立靜態單色 TrueType TTF 或 CFF1 OTF；不支援 TTC/OTC 字型集合、可變字型、CFF2 及彩色字型。

| 平台 | 驗證狀態 |
| --- | --- |
| Xteink X3 / Witch(hunt) Reader | 作者確認實機可用；另有主機端光柵化器測試 |
| KOReader | 字重演算法參考來源；尚未實機測試輸出字型 |
| Kobo、FBReader | 有自訂字型匯入文件；尚未測試輸出字型 |
| 其他閱讀器（含 BOOX） | 取決於支援的格式及渲染器；尚未測試 |

X3 使用者請將每個字型家族的字型檔放入 SD 卡 `/.crosspoint/fonts/` 下各自的資料夾。字形限制、警告和大型家族的記憶體限制請見 [X3 專用指南](docs/XTEINK-X3.zh-TW.md)。

其他閱讀器建議使用 `--no-simplify`，並參考[安裝範例](docs/USAGE.zh-TW.md#安裝到閱讀器)。本工具無法修改嵌在圖片或 PDF 頁面中的文字，也無法強制覆蓋書籍內嵌樣式。

## 詳細文件

- [完整使用指南](docs/USAGE.zh-TW.md)：操作範例、選項、字型匯入、驗證及疑難排解。
- [Xteink X3 專用指南](docs/XTEINK-X3.zh-TW.md)：安裝方式、光柵化器限制及超限字形。
- [演算法與驗證](VALIDATION.md)（英文）：KOReader／FreeType 參考、主機端測試、限制及可重現的開發測試。

## 授權與致謝

[MIT 授權](LICENSE) 僅適用於本專案的程式碼及文件，字型仍受各自授權約束。請使用允許修改的字型，並確認再散布條件及保留字型名稱（RFN）限制；必要時透過 `--family` 指定完全不同的名稱。詳見[字型授權與來源](docs/FONT-LICENSES.zh-TW.md)。

靈感來自 [KOReader](https://github.com/koreader/koreader)，以 [FreeType](https://freetype.org/) 與 [fontTools](https://github.com/fonttools/fonttools) 為基礎。感謝 [Witch(hunt) Reader](https://github.com/jpirnay/witchhunt-reader) 讓 X3 能使用自訂字型。
