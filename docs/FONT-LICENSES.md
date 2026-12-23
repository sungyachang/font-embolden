# Font licenses and sources

[Project home](../README.md) · [Usage guide](USAGE.md) · [繁體中文](FONT-LICENSES.zh-TW.md)

The MIT license covers font-embolden's code and documentation. It does not grant rights to the fonts you process. No third-party font binaries are bundled in this repository.

## Open font examples

The following public upstream licenses were checked on 2026-12-23. Each is SIL Open Font License 1.1 (OFL-1.1). These links establish the upstream project's license, not the provenance of arbitrary files with matching names. Obtain fonts from trustworthy sources, retain their license files, and check the exact release; some projects offer variable or collection files that the CLI cannot directly process.

| Font source | License | Naming and provenance notes |
| --- | --- | --- |
| Iansui (芫荽) | [OFL-1.1](https://github.com/ButTaiwan/iansui/blob/main/OFL.txt) | No RFN stated in the current upstream license. |
| Genki Serif / GenKiMin2 TW | [OFL-1.1](https://github.com/ButTaiwan/genyo-font/blob/master/SIL_Open_Font_License_1.1.txt) | Upstream reserves Source. Check the license of the exact standalone TTF/OTF you obtain. |
| PT Serif | [OFL-1.1](https://github.com/google/fonts/blob/main/ofl/ptserif/OFL.txt) | Reserves PT Sans, PT Serif and ParaType. |
| Bitter Pro | [OFL-1.1](https://github.com/solmatas/BitterPro/blob/master/OFL.txt) | Reserves Bitter Pro; check the particular release for its RFNs. |
| Alegreya | [OFL-1.1](https://github.com/huertatipografica/Alegreya/blob/master/OFL.txt) | Current upstream license does not state an RFN; older releases may differ. |
| Alegreya Sans | [OFL-1.1](https://github.com/huertatipografica/Alegreya-Sans/blob/master/OFL.txt) | Current upstream license does not state an RFN; older releases may differ. |
| Alegreya SC | [OFL-1.1](https://github.com/google/fonts/blob/main/ofl/alegreyasc/OFL.txt) | Check the release's own copyright and RFN declarations. |
| Merriweather | [OFL-1.1](https://github.com/google/fonts/blob/main/ofl/merriweather/OFL.txt) | Reserves Merriweather in the current Google Fonts license; check the actual release. |
| Noto Serif CJK TC / Noto Serif TC | [OFL-1.1](https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE) | OFL for current upstream releases; check the exact font version. |

The local composite named GenKiMin Alegreya TW appears in the [X3 comparison and validation results](../VALIDATION.md#physical-device-testing). Its named upstream components have open licenses, but the exact composite binary and its licensing documentation were not independently verified. It is not distributed or recommended as a downloadable example here.

## When modifying or sharing fonts

- Verify that your actual font license permits modification. A freely downloadable font is not necessarily an open font. Proprietary font software may require explicit permission from its copyright holder.
- For OFL fonts, retain copyright and license notices, provide the OFL with redistributed font files, and distribute derivatives under the OFL. Do not sell the font files by themselves.
- If a source has Reserved Font Names (RFNs), choose a distinct output family name via `--family` rather than reusing those names, unless the rights holder has authorized it. Merely appending a weight suffix is not sufficient. See the [official OFL RFN guidance](https://openfontlicense.org/ofl-reserved-font-names/).
- The CLI does not audit permissions, guarantee compliance, or package the source font's external license text for you. Check actual input and output font metadata and include required notices before any redistribution.

For more detail, see the [SIL Open Font License FAQ](https://openfontlicense.org/ofl-faq/).
