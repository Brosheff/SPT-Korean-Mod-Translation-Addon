# L115 AWM R002 — 원본 44개 파일 역감사·인계 결과

## A. 기준
- R001 원본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-L115-AWM-1.0.0-R001-Source.zip` SHA-256 `2470eb608f46123ec4ae9938196ddba46af7649a4d7397e18c08fe700b31eb7a`; current working tree reconstructed from the same source ZIP. Translation and C# code remain unmodified.
- Original: `L115-main.zip` SHA-256 `68ee208f810518114ecbd7fc504aa37a2d22c5910e92aa4f25174065db5f9831`; L115 AWM 1.0.0 (`com.l115awm.rifle`).
- Reviewed current docs: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/DISTRIBUTION_LAYOUT.txt`.

## B. Original and output route
- 44 non-directory original files from full ZIP and 1,702 broad string candidates extracted independently; see `R002-candidate-audit.csv` with original file, pointer/offset, exact source, classification, and context.
- Classified occurrences: 16 translated, 2 source-kept, 1,684 non-target. Because root and built-release JSON each contain the same 9 locales.en values, **unique translated rules are only eight** and **one unique L115 ShortName is source-kept**.
- Original source entry: `ModEntry.OnLoadAsync` → `WTT CreateCustomItems(asm)` → `db/CustomItems` 3 IDs × Name, ShortName, Description → additive `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select`. Three item keys times 3 fields equals 9 unique user-facing source fields. No distinct in-game F12 or TMP UI was found in readable L115 source.
- `ModEntry`/`MuzzleSlot` diagnostic messages and `obj/` NuGet metadata were segregated from player-facing locales. No arbitrary new locales/source variants or global matching changes introduced.

## C. R002 remaining uncertainty
- Of 44 file-level reviews, 31 were documented as reviewed for their identified purpose and 13 compiled/binary asset files remain pending for exhaustive content inspection; their exact paths are in `handoff.json` and the file audit report.
- The WTT DLL was not executed and its installed runtime version was not established. The WTT v3.0.6 registration rule is documented in the current addon instructions, not a live observation from this user's server.
- Full `--require-complete` fails for 13 pending binary file reviews and 9 pending stages. This is **expected, not hidden**; see `R002-strict-incomplete.txt`.
- No SPT 4.1.6 English/Korean raw locale snapshots or actual game screenshots for L115; actual source values and final merged results remain unverified.
- .NET executable, C# compiler, SPT server/client unavailable in this environment: build and in-game verification not run. Source ZIP was produced; no installable distribution was built.

## D. Verification and version records
- `R001-static` and `R002-static` source checks passed; 157 translation profiles (including 9 L115 locale rows), `build/verify_release.py source`, `build/check_csharp_delimiters.py`, `verify_workflow.py documents`, normal schema 2 handoff passed. Complete-mode handoff did not pass, by design.
- Version record 1 profile / 1 matched with ledger+CSV (`1.0.0` via ModMetadata); mismatch 0, unverified version 0. This is an identity check, **not** compatibility or in-game verification.
- Existing L115 translation file and other projects' source/data unchanged. `docs/records/work-history/L115-AWM-1.0.0/R002/` audit/manifest/test evidence and one new `docs/tools/test_l115_awm_r002.py` are the only additions.
- Docs rules do not require a new rule revision; general README/install instructions unchanged. Support list already records L115 v1.0.0 and is not modified; `note/update.md` is not a development log and is not modified in this pre-release R002 turn.

## E. Further action
- Confirm actual WTT registration in SPT 4.1.6 by capturing `raw` locale for the nine keys and `kr`/`kr-en` final result, then compare with the exact profile source before any alteration.
- Inspect unresolved binary asset UI strings if feasible, or keep explicit asset coverage limitation.
- Build on the user's Windows project and confirm item name/shortName/description in inventory/inspection, trader stock and magazine mechanics separately. Do not assert success from static checks.
