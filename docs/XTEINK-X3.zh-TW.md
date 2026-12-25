# Xteink X3 / Witch(hunt) Reader

[專案首頁](../README.zh-TW.md) · [完整使用指南](USAGE.zh-TW.md) · [English](XTEINK-X3.md)

## 安裝與限制

本專案最初為 **Witch(hunt) Reader** 開發。[韌體主機端測試](../VALIDATION.md)使用實際的字型載入器與光柵化器，作者也已確認產生的字型可在執行 Witch(hunt) Reader 的 X3 實機使用。目前尚未記錄實測的韌體版本、字型家族及級距。以下設定僅適用於這套韌體。

- **建置時**省略 `--no-simplify`。受測光柵化器每個字形最多容納 512 個點、256 條輪廓。工具會嘗試簡化加粗後超過 512 點的字形。若無法安全簡化，就保留加粗後的輪廓並列出警告。
- **安裝時**在 SD 卡的 `/.crosspoint/fonts/` 下為每個家族建立一個目錄。下方範例的檔案路徑是 `/.crosspoint/fonts/IansuiX3-K10/IansuiX3-K10-Regular.ttf`。將 `manifest.json` 留在電腦即可。

### 查詢超限字形

完成[快速開始](USAGE.zh-TW.md#快速開始)後，另建一個名為 `IansuiX3` 的 **+1** 家族。這次省略 `--no-simplify`，讓工具依預設行為嘗試簡化超限字形。

```sh
font-embolden build ./fonts/Iansui-Regular.ttf --family IansuiX3 \
  --levels 1 -o output
font-embolden verify output/IansuiX3-K10
```

想知道警告對應到哪些字，可以用 Python 讀取兩份清單。

```sh
python - <<'PY'
import json
from pathlib import Path

for family in ("Iansui-K10", "IansuiX3-K10"):
    path = Path("output") / family / "manifest.json"
    files = json.loads(path.read_text(encoding="utf-8"))["files"]
    for name, info in files.items():
        print(name, len(info["oversize"]), "oversized glyphs")
        for code, gid in info["at_risk"].items():
            print(code, chr(int(code[2:], 16)), "GID", gid)
PY
```

以受測的芫荽版本為例，`IansuiX3-K10` 有 5 個超限字形，其中只有一個有直接對應的 Unicode 碼位，即 `U+9F98 龘`。快速開始中停用簡化的 `Iansui-K10` 則有 25 個字形超限，包含「灣」「鬱」「豔」。實際數量會隨字型版本而異。

### 大型 CJK 字型家族

以一組來源及授權明確、允許修改的大型靜態 TrueType CJK 家族為例（請將路徑改成自己的字型目錄），一次產生 **+1** 的完整四種樣式。若目錄內另有 Medium 與 Medium Italic，工具會自動略過，從各樣式的原始輪廓加粗。要保留原生粗體和粗斜體請加上 `--keep-bold`。

```sh
F="./fonts/My CJK Family"
font-embolden build "$F" --family LargeReading --levels 1 -o output
font-embolden verify output/LargeReading-K10
```

在 [X3 主機端測試](../VALIDATION.md#additional-family-checks)中，曾有一個本機混合字型家族（GenKiMin Alegreya TW）同時載入四種樣式時超過記憶體映射預算；該混合版本的確切授權文件尚未確認。若你的大型家族也遇到此限制，可以在電腦保留完整家族，另為 X3 準備只含 Regular 和 Bold 的資料夾。以下指令只在**電腦本機**建立資料夾，目標家族目錄已存在時就會停止。

```sh
family=LargeReading-K10
src="output/$family"
dest="sd-ready/$family"
font-embolden verify "$src" &&
  mkdir -p sd-ready &&
  mkdir "$dest" &&
  cp "$src/$family-Regular.ttf" "$src/$family-Bold.ttf" "$dest/"
```

將 `sd-ready/LargeReading-K10/` 複製到 SD 卡的 `/.crosspoint/fonts/` 下。兩個斜體檔案都留在 `output/LargeReading-K10/`。精簡版沒有清單檔，請對原始輸出目錄執行 `verify`。

