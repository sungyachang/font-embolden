# 字型授權與來源

[專案首頁](../README.zh-TW.md) · [完整使用指南](USAGE.zh-TW.md) · [English](FONT-LICENSES.md)

MIT 授權涵蓋 font-embolden 的程式碼與文件，不會授予所處理字型的相關權利。本儲存庫未附帶任何第三方字型檔。

## 開源字型範例

以下公開上游授權已於 2026-12-23 核對，皆採 SIL Open Font License 1.1（OFL-1.1）。這些連結能確認上游專案的授權，但無法證明任意同名字型檔的來源。請從可信來源取得字型並保留其授權文件，且核對實際版本；部分專案提供本工具不直接支援的可變字型或字型集合。

| 來源字型 | 授權 | 名稱及來源注意事項 |
| --- | --- | --- |
| 芫荽（Iansui） | [OFL-1.1](https://github.com/ButTaiwan/iansui/blob/main/OFL.txt) | 目前上游授權未列保留字型名稱。 |
| 源起明體（GenKiMin2 TW） | [OFL-1.1](https://github.com/ButTaiwan/genyo-font/blob/master/SIL_Open_Font_License_1.1.txt) | 上游保留 Source 名稱；仍須核對實際取得的獨立 TTF／OTF 版本。 |
| PT Serif | [OFL-1.1](https://github.com/google/fonts/blob/main/ofl/ptserif/OFL.txt) | 保留 PT Sans、PT Serif 及 ParaType。 |
| Bitter Pro | [OFL-1.1](https://github.com/solmatas/BitterPro/blob/master/OFL.txt) | 保留 Bitter Pro；仍須確認實際版本的保留名稱。 |
| Alegreya | [OFL-1.1](https://github.com/huertatipografica/Alegreya/blob/master/OFL.txt) | 目前上游授權未列保留名稱；舊版本可能不同。 |
| Alegreya Sans | [OFL-1.1](https://github.com/huertatipografica/Alegreya-Sans/blob/master/OFL.txt) | 目前上游授權未列保留名稱；舊版本可能不同。 |
| Alegreya SC | [OFL-1.1](https://github.com/google/fonts/blob/main/ofl/alegreyasc/OFL.txt) | 請確認實際版本的版權與保留名稱。 |
| Merriweather | [OFL-1.1](https://github.com/google/fonts/blob/main/ofl/merriweather/OFL.txt) | 目前 Google Fonts 授權保留 Merriweather；仍須核對實際版本。 |
| Noto Serif CJK TC／Noto Serif TC | [OFL-1.1](https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE) | 目前上游版本採 OFL；請核對實際字型版本。 |

本機混合字型 GenKiMin Alegreya TW 僅出現在歷史驗證紀錄。其名稱所指的上游組成字型採開放授權，但尚未獨立核對該混合版本的確切字型檔與授權文件。本專案未散布此字型，也不將其列為推薦下載的範例。

## 修改及散布字型時

- 確認實際來源字型允許修改。可以免費下載的字型不一定採開放授權；專有字型可能需要取得權利人的明確許可。
- 若為 OFL 字型，散布衍生字型時應保留版權與授權聲明、附上 OFL 授權文件，且衍生字型仍採 OFL，不得單獨出售字型檔。
- 如有保留字型名稱（Reserved Font Name，RFN），請使用 `--family` 指定完全不同的家族名稱，除非已取得權利人許可。僅附加字重後綴不足以遵守此限制。詳見[官方保留名稱說明](https://openfontlicense.org/ofl-reserved-font-names/)。
- 本工具不會審查字型授權、保證符合授權條款，或自動將來源字型的外部授權文件加入輸出目錄。再散布前請自行確認輸入及輸出的字型中繼資料及應附的授權文件。

詳細說明請參考 [SIL Open Font License FAQ](https://openfontlicense.org/ofl-faq/)。
