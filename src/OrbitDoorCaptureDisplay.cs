using System;
using System.Collections.Generic;

namespace SPT.ModKoreanAddon
{
    // ORBIT 3.5.0: display-only translations of DoorCaptureTool.Status and its OnGUI toast.
    // The source _status, _doorId, server replies, exceptions and preset names remain untouched.
    internal static class OrbitDoorCaptureDisplay
    {
        private static readonly Dictionary<string, string> Exact = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["Enable capture, bind the shortcut, then face a door until its interaction prompt appears."] =
                "문 포착을 활성화하고 단축키를 지정한 다음, 상호작용 안내가 나타날 때까지 문을 바라보세요.",
            ["Enter a raid with your player to capture a door."] = "문을 포착하려면 자신의 캐릭터로 레이드에 진입하세요.",
            ["Face a nearby door until its interaction prompt appears, then press the capture key."] =
                "가까운 문을 바라보아 상호작용 안내가 나타나면 문 포착 단축키를 누르세요.",
            ["Door ID copied. This powered door requires its access sequence and cannot use Marked Rush."] =
                "문 ID를 복사했습니다. 이 전력식 문은 별도 접근 절차가 필요하여 Marked Rush에 사용할 수 없습니다.",
            ["Door ID copied. This room's access is not supported by Marked Rush."] =
                "문 ID를 복사했습니다. 이 방의 접근 방식은 Marked Rush에서 지원하지 않습니다.",
            ["Door ID copied. Saving room to the active preset..."] = "문 ID를 복사했습니다. 현재 프리셋에 방을 저장하는 중...",
        };

        // These are complete, source-verified ORBIT 3.5.0 server/client messages.
        // Unknown, remote and OS exception text is deliberately not translated.
        private static readonly Dictionary<string, string> ExactDetail = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["This door already has a Marked Rush point. Its settings were kept."] =
                "이 문에는 Marked Rush 지점이 이미 있습니다. 기존 설정을 유지했습니다.",
            ["The active preset changed. Capture the door again."] = "활성 프리셋이 변경되었습니다. 문을 다시 포착하세요.",
            ["This map is not supported by the Rush editor."] = "이 지도는 Rush 편집기에서 지원하지 않습니다.",
            ["Invalid scene door ID."] = "장면의 문 ID가 올바르지 않습니다.",
            ["The room position must be near the door on the same floor."] = "방 위치는 문과 같은 층이며 문 근처여야 합니다.",
            ["This door is excluded from Marked Rush because its access is unsupported."] =
                "이 문은 접근 방식이 지원되지 않아 Marked Rush 대상에서 제외됩니다.",
            ["Save or discard pending edits in the ORBIT web UI, then capture again."] =
                "ORBIT 웹 UI에서 보류 중인 변경 사항을 저장하거나 취소한 뒤 다시 포착하세요.",
            ["Missing door capture."] = "문 포착 요청 데이터가 없습니다.",
            ["Invalid door capture response."] = "문 포착 응답이 올바르지 않습니다.",
            ["Update the ORBIT server mod to use door capture."] =
                "문 포착 기능을 사용하려면 서버의 ORBIT 모드를 업데이트하세요.",
        };

        private const string MirrorWarning = "The preset is saved, but a compatibility copy could not be updated: ";
        private const string MirrorWarningKr = "프리셋은 저장했지만 호환성 복사본을 갱신하지 못했습니다: ";
        private const string RoomAdded = "Room added in ";
        private const string AlreadyConfigured = "Already configured in ";
        private const string FailedSave = "Door ID copied. Could not confirm the save: ";
        private const string ExceptionSave = "Door ID copied. Save not confirmed: ";
        private const string ExceptionSuffix = " Capture again to check; existing points are kept.";
        private const string FailedCapture = "Door capture failed: ";

        internal static string TranslateHeader(string source)
        {
            if (!LocaleMode.IsKoreanMode() || source != "ORBIT door capture\n") return source;
            return "ORBIT 문 포착\n";
        }

        internal static string TranslateStatus(string source)
        {
            if (string.IsNullOrEmpty(source) || !LocaleMode.IsKoreanMode()) return source;
            if (Exact.TryGetValue(source, out var korean)) return korean;

            if (source.StartsWith(RoomAdded, StringComparison.Ordinal))
                return TranslatePresetResult(source.Substring(RoomAdded.Length), "방을 추가했습니다. 프리셋: ");
            if (source.StartsWith(AlreadyConfigured, StringComparison.Ordinal))
                return TranslatePresetResult(source.Substring(AlreadyConfigured.Length), "이미 설정된 방입니다. 프리셋: ");
            if (source.StartsWith(FailedSave, StringComparison.Ordinal))
                return "문 ID를 복사했지만 저장을 확인할 수 없습니다: " + TranslateServerDetail(source.Substring(FailedSave.Length));
            if (source.StartsWith(ExceptionSave, StringComparison.Ordinal) &&
                source.EndsWith(ExceptionSuffix, StringComparison.Ordinal))
            {
                var detail = source.Substring(ExceptionSave.Length,
                    source.Length - ExceptionSave.Length - ExceptionSuffix.Length);
                return "문 ID를 복사했지만 저장을 확인하지 못했습니다: " +
                    TranslateServerDetail(detail) + " 다시 포착하여 확인하세요. 기존 지점은 유지됩니다.";
            }
            if (source.StartsWith(FailedCapture, StringComparison.Ordinal))
                return "문 포착 실패: " + TranslateServerDetail(source.Substring(FailedCapture.Length));
            return source;
        }

        private static string TranslatePresetResult(string remainder, string prefix)
        {
            // Match only *known* server details. The name before ". " is an opaque
            // user-chosen preset name, including when it contains periods/colons.
            string[] knownDetailStarts =
            {
                "Saved in a personal copy. ",
                "Saved. ",
                "This door already has a Marked Rush point. Its settings were kept."
            };
            var split = -1;
            foreach (var detailStart in knownDetailStarts)
            {
                var at = remainder.LastIndexOf(". " + detailStart, StringComparison.Ordinal);
                if (at > split) split = at;
            }
            if (split < 0) return prefix + remainder;
            var preset = remainder.Substring(0, split);
            var detail = remainder.Substring(split + 2);
            return prefix + preset + ". " + TranslateServerDetail(detail);
        }

        private static string TranslateServerDetail(string source)
        {
            if (ExactDetail.TryGetValue(source, out var korean)) return korean;
            var rest = source;
            var leading = "";
            if (rest.StartsWith("Saved in a personal copy. ", StringComparison.Ordinal))
            {
                leading = "개인 프리셋 복사본에 저장했습니다. ";
                rest = rest.Substring("Saved in a personal copy. ".Length);
            }
            else if (rest.StartsWith("Saved. ", StringComparison.Ordinal))
            {
                leading = "저장했습니다. ";
                rest = rest.Substring("Saved. ".Length);
            }
            else return source;

            string tail;
            if (rest.StartsWith("Applies next raid.", StringComparison.Ordinal))
            {
                tail = "다음 레이드부터 적용됩니다.";
                rest = rest.Substring("Applies next raid.".Length);
            }
            else if (rest.StartsWith("Point disabled: check room coordinates and enable it in Rush objectives > Marked.", StringComparison.Ordinal))
            {
                tail = "지점이 비활성화되었습니다. 방 좌표를 확인한 뒤 Rush objectives > Marked에서 활성화하세요.";
                rest = rest.Substring("Point disabled: check room coordinates and enable it in Rush objectives > Marked.".Length);
            }
            else return source;

            // Only an empty tail or the exact WriteMirrors warning is emitted by
            // PresetService. A preset name may itself contain ". Saved. Applies
            // next raid."; do not parse that part of an unknown server reply as
            // a detail or rewrite a user-chosen name.
            var warningStart = " " + MirrorWarning;
            if (rest.Length != 0 && !rest.StartsWith(warningStart, StringComparison.Ordinal))
                return source;
            if (rest.StartsWith(warningStart, StringComparison.Ordinal))
                rest = " " + MirrorWarningKr + rest.Substring(warningStart.Length);
            return leading + tail + rest;
        }
    }
}
