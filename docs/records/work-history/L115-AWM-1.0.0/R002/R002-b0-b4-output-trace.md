# R002 — Output-first B-0/B-1/B-2/B-3/B-4 comparison

## B-0 (actual consumer and editing boundary)
L115 `ModEntry.OnLoadAsync()` obtains executing assembly and invokes `CustomItemServiceExtended.CreateCustomItems(asm)` during Preload. The WTT service consumes `db/CustomItems` and creates user-locale keys. `ModEntry.Wire` adjusts ammo/chamber/magazine/slots; `AddToTraders` registers offer IDs and rouble prices, not UI phrases. `L115Diag.OnLoadAsync` and `MuzzleSlot` only log or write configuration. No BepInEx/F12 or client UI is implemented in this server mod.

Addon registration in `src/AddonBridge.cs` `Enable`: runtime Harmony postfix on `KoreanPatchFix.ClientLocaleBundle.MergeGlobal`; callback `AfterMerge` only kr/kr-en; `overlay.Apply` on raw and merged result. The consumer `ClientLocaleModOverlay.Apply` reads `translations/L115 AWM.json` `locale`, resolves key with exact ID plus Name/ShortName/Description, allows `item_decorated` on Name and exact on other two, calls `LocaleDisplayRules.Select`. No new hook or server patch is necessary for these nine static keys.

## B-1/B-2 source provenance / WTT versions
Three unique item IDs in two original JSON files, with three locale fields each, exact values detailed in `R001-source-translation-and-handoff.md`. Duplicate release data match source root. English en is the only locale supplied. No later locale overwrite by L115 `Wire`, `MuzzleSlot`, `AddToTraders` is found. The actual installed WTT library could differ from documented 3.0.6; the original attached WTT DLL was not executed or decompiled. No final server-locale snapshot was provided.

## B-3 output-first re-survey
Output route 1: character/trader item inventory and inspect (client consumes global item Name/ShortName/Description keys). Starting from SPT global locale consumer, trace through `AddonBridge.MergeGlobal` postfix/overlay, backward to WTT item service `CreateCustomItems`, backward to all locale.en fields in source JSON. Exactly nine unique candidate keys supply this route; no extra independent L115 client-visible labels were found in readable source. This does not prove there are no UI strings embedded in asset bundles, so binary assets remain unverified. Auto inventory 1702 is not 1702 display routes.

## B-4 output rules, static expectation and first unknown
- `kr`: translated item names and intentionally unchanged L115 ShortName; descriptions `[source English item name]\n<translated Korean body>\n(L115 AWM)`.
- `kr-en`: name `<translated Korean name>\n(<actual matched English name>)`; descriptions as `kr`; unchanged short name is not duplicated.
- `en`: unmodified original English. No L115 Korean text is forced into other languages.
- Source absent/mismatched or existing merged translation changed by other provider: no overwrite. `seed_missing` is absent; no locale fallback or clone suffix is added.
- No code, profile, source or text was modified in R002; static expectation not actually compiled/played in SPT.

### Unverified condition
SPT 4.1.6 + user's installed WTT version, precise raw key values after server registration, Unity bundles' embedded assets, game item display and commerce/attachment behavior remain unobserved. Requires SPT runtime locale snapshot and in-game test; static tools do not substitute.

## Version synchronization:
`translations/L115 AWM.json` records 1.0.0, exactly matching `ModMetadata.cs` and version CSV / ledger; the source has no F12 profile.
