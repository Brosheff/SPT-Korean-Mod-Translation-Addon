using System;
using System.Text;
using System.Text.RegularExpressions;

namespace SPT.ModKoreanAddon
{
    // Mercy 1.0.0. Presentation-only transforms for ScenarioUi's menu and IMGUI overlay.
    // No ScenarioPreset, ScenarioEvent, ParamValues, status fields or timeline entries are mutated.
    internal static class MercyScenarioDisplayText
    {
        private static readonly Regex EventRow = new Regex(@"(?<open>Event: < )(?<name>[^<>\r\n]+)(?<close> >)(?<reason>  <color=#888888>\([^<>\r\n]+\)</color>)?", RegexOptions.CultureInvariant);
        private static readonly Regex RepeatRow = new Regex(@"\[ Repeat last launch: (?<name>[^\]\r\n]+) \]", RegexOptions.CultureInvariant);
        private static readonly Regex StatusLine = new Regex(@"(?<open>\n<color=#C5C3B2>)(?<value>[^<>\r\n]*)(?<close></color>)$", RegexOptions.CultureInvariant);
        private static readonly Regex OverlayTitle = new Regex(@"<b>Scenario (?<name>[^<\r\n]+)</b>", RegexOptions.CultureInvariant);
        private static readonly Regex TimelineCode = new Regex(@"(?<prefix>\+[0-9]+(?:\.[0-9]+)? \[)(?<kind>FORCED|SIMULATED|real|choice|no action|not eligible|EXECUTION FAILED|event|info)(?<suffix>\])", RegexOptions.CultureInvariant);
        private static readonly Regex Stage = new Regex(@"(?<prefix></color>\s+)(?<stage>Placing|Spawning|Setup|Running|Ended)(?<suffix>\s+[0-9]+:[0-9]{2})", RegexOptions.CultureInvariant);
        // Scenario.Title is "#<Id> <Preset.Name>" in the supplied 1.0.0 source.
        // Only the preset name is localized. The runtime scenario ID stays unchanged.
        private static readonly Regex InstanceTitle = new Regex(@"^(?<number>#[0-9]+ )(?<preset>.+)$", RegexOptions.CultureInvariant);
        private static readonly Regex EventScenarioRow = new Regex(@"(?<prefix>Scenario: < )(?<title>#[0-9]+ [^<>\r\n]+)(?<suffix> >)", RegexOptions.CultureInvariant);
        private static readonly Regex CleanupNotice = new Regex(@"^Scenario (?<title>#[0-9]+ .+?) cleaned up: (?<reason>[^\r\n]*)$", RegexOptions.CultureInvariant);

        private static string LocalizeInstanceTitle(string original, Func<string, string> tr)
        {
            var match = InstanceTitle.Match(original);
            if (!match.Success) return original;
            return match.Groups["number"].Value + T(tr, match.Groups["preset"].Value);
        }

        // OrderMenu.Notify also displays ScenarioUi/Scenarios status messages.  Its
        // GUIContent is translated at BuildNote, not at the input/game-state source.
        internal static string Notification(string original, Func<string, string> tr)
        {
            if (string.IsNullOrEmpty(original) || tr == null) return original;
            var cleanup = CleanupNotice.Match(original);
            if (cleanup.Success)
                return "시나리오 " + LocalizeInstanceTitle(cleanup.Groups["title"].Value, tr) +
                    " 정리 완료: " + T(tr, cleanup.Groups["reason"].Value);
            // Only the exact scenario status producer patterns, never arbitrary
            // OrderMenu notifications containing a coincidentally similar word.
            if (original.StartsWith("launched", StringComparison.Ordinal) ||
                original.StartsWith("launch failed: ", StringComparison.Ordinal) ||
                original.StartsWith("not done (", StringComparison.Ordinal) ||
                original.StartsWith("failed (", StringComparison.Ordinal) ||
                original.StartsWith("wiggle may start within ", StringComparison.Ordinal) ||
                original.StartsWith("middle finger may start within ", StringComparison.Ordinal) ||
                original.StartsWith("3 synthetic fire events, now ", StringComparison.Ordinal))
                return TranslateStatus(original, tr);
            int on = original.IndexOf(" on ", StringComparison.Ordinal);
            if (on > 0 && T(tr, original.Substring(0, on)) != original.Substring(0, on))
                return TranslateStatus(original, tr);
            return original;
        }

        private static string T(Func<string, string> translate, string value) => value == null ? null : (translate(value) ?? value);

        private static string ReplaceLabel(string text, Func<string, string> tr, string label) =>
            text.Replace(label, T(tr, label));

        private static string TranslateStatus(string value, Func<string, string> tr)
        {
            string exact = T(tr, value);
            if (!string.Equals(exact, value, StringComparison.Ordinal)) return exact;
            // ScenarioEvents.Run builds some result messages at runtime. Preserve names,
            // numeric values, reason text and game decisions; translate known prefixes only.
            // ScenarioEvents.Run sends 'Label on participant-tag: outcome'. The tag and
            // internal event key must remain unchanged, while the label/result can be localized.
            int on = value.IndexOf(" on ", StringComparison.Ordinal);
            if (on > 0)
            {
                string label = value.Substring(0, on);
                string translated = T(tr, label);
                int outcomeSep = value.IndexOf(": ", on + 4, StringComparison.Ordinal);
                if (translated != label && outcomeSep > 0)
                    return translated + " / 대상 " + value.Substring(on + 4, outcomeSep - on - 4) + ": " +
                        TranslateStatus(value.Substring(outcomeSep + 2), tr);
            }
            if (value.StartsWith("refused: ", StringComparison.Ordinal))
                return T(tr, "refused: ") + T(tr, value.Substring(9));
            if (value.StartsWith("launch failed: ", StringComparison.Ordinal))
                return "실행 실패: " + value.Substring("launch failed: ".Length);
            if (value.StartsWith("launched", StringComparison.Ordinal))
                return "실행됨" + value.Substring("launched".Length);
            if (value.StartsWith("not done (", StringComparison.Ordinal) && value.EndsWith(")", StringComparison.Ordinal))
                return "실행되지 않음(" + T(tr, value.Substring(10, value.Length - 11)) + ")";
            if (value.StartsWith("failed (", StringComparison.Ordinal))
                return "실패 (" + value.Substring(8);
            if (value.StartsWith("wiggle may start within ", StringComparison.Ordinal))
                return "몸 흔들기 시작 가능 시간 " + value.Substring("wiggle may start within ".Length)
                    .Replace(" s if its own conditions hold (room, you watching)", "초(공간과 플레이어의 주시 여부 등 조건 충족 시)");
            if (value.StartsWith("middle finger may start within ", StringComparison.Ordinal))
                return "가운뎃손가락 제스처 시작 가능 시간 " + value.Substring("middle finger may start within ".Length)
                    .Replace(" s if its own conditions hold", "초(자체 조건 충족 시)");
            if (value.EndsWith(" (no hit event)", StringComparison.Ordinal) && value.Contains(" damage, health "))
                return value.Replace(" damage, health ", " 피해, 체력 ").Replace(" (no hit event)", "(실제 피격 이벤트 없음)");
            if (value.StartsWith("given by ", StringComparison.Ordinal))
                return "명령 전달: " + value.Substring("given by ".Length);
            if (value.StartsWith("3 synthetic fire events, now ", StringComparison.Ordinal))
                return "모의 사격 이벤트 3건, 현재 " + value.Substring("3 synthetic fire events, now ".Length)
                    .Replace(" shots' worth (no shot fired, no near miss)", "발 상당(실제 발사·근접탄 없음)");
            return value;
        }

        internal static string Menu(string original, Func<string, string> tr)
        {
            if (string.IsNullOrEmpty(original) || tr == null ||
                !original.StartsWith("<b>Mercy: Debug Scenarios</b>", StringComparison.Ordinal)) return original;
            try
            {
                string s = original;
                // First line contains keyboard shortcuts. Change only the fixed words,
                // never the KeyCode strings, selected row number or underlying input.
                int firstBreak = s.IndexOf('\n');
                if (firstBreak >= 0)
                {
                    string header = s.Substring(0, firstBreak);
                    header = ReplaceLabel(header, tr, "Mercy: Debug Scenarios");
                    foreach (string word in new[] { "move", "change", "activate" })
                        header = header.Replace(" " + word + (word == "activate" ? ")" : ","),
                            " " + T(tr, word) + (word == "activate" ? ")" : ","));
                    s = header + s.Substring(firstBreak);
                }
                // The active-event scenario selector uses Scenario.Title rather
                // than ScenarioPreset.Name, so R008's direct preset lookup missed it.
                s = EventScenarioRow.Replace(s, m => m.Groups["prefix"].Value +
                    LocalizeInstanceTitle(m.Groups["title"].Value, tr) + m.Groups["suffix"].Value);
                foreach (string item in new[] {
                    "Watch: ", "Needs: ", "Unavailable: ",
                    "FORCED STATE: starts after a forced transition; never evidence that natural surrender works.",
                    "[ Launch ]", "[ Events and overrides... ]",
                    "[ Inspect: write full state and timeline to the log ]",
                    "[ Clean up newest scenario ]", "[ Clean up all scenarios ]",
                    "[ Close ]", "[ Back ]", "[ Fire event on the target ]",
                    "Scenario: none running", "Target: none", "Observer override: -"
                }) s = ReplaceLabel(s, tr, item);
                // Label-only anchors; never replace event ID, preset/parameter or state values.
                foreach (string label in new[] { "Mode: ", "Overlay detail: ", "Target: ", "Observer override: ", "Scenario: " })
                    s = s.Replace(label, T(tr, label));
                foreach (string value in new[] { "Natural trigger", "Forced state", "(only)", "full", "compact", "ON", "off", "not spawned" })
                {
                    // Values occur only in the menu's exact row layouts.
                    s = s.Replace("< " + value + " >", "< " + T(tr, value) + " >");
                    if (value == "(only)") s = s.Replace(" " + value + "</", " " + T(tr, value) + "</");
                }
                s = RepeatRow.Replace(s, m => "[ 마지막 실행 반복: " + T(tr, m.Groups["name"].Value) + " ]");
                s = EventRow.Replace(s, m =>
                {
                    string label = T(tr, m.Groups["name"].Value);
                    string reason = m.Groups["reason"].Value;
                    if (reason.Length > 0)
                    {
                        const string prefix = "  <color=#888888>(";
                        const string suffix = ")</color>";
                        if (reason.StartsWith(prefix, StringComparison.Ordinal) && reason.EndsWith(suffix, StringComparison.Ordinal))
                            reason = prefix + T(tr, reason.Substring(prefix.Length, reason.Length - prefix.Length - suffix.Length)) + suffix;
                    }
                    return T(tr, "Event: ") + "< " + label + " >" + reason;
                });
                s = StatusLine.Replace(s, m => m.Groups["open"].Value + TranslateStatus(m.Groups["value"].Value, tr) + m.Groups["close"].Value);
                // This is the event-page target selector, not an internal data value.
                s = s.Replace("Event: < ", T(tr, "Event: ") + "< ");
                return s;
            }
            catch (Exception) { return original; }
        }

        internal static string Overlay(string original, Func<string, string> tr)
        {
            // Draw is used only by Mercy.ScenarioUi.OnGUI; BuildOverlay is also used by
            // 'write to log', so never patch or mutate its return value.
            if (string.IsNullOrEmpty(original) || tr == null ||
                !original.StartsWith("<b>Scenario ", StringComparison.Ordinal)) return original;
            try
            {
                var lines = original.Split('\n');
                for (int i = 0; i < lines.Length; ++i)
                {
                    string line = lines[i];
                    if (line.StartsWith("<b>Scenario ", StringComparison.Ordinal))
                    {
                        line = OverlayTitle.Replace(line, m => "<b>시나리오 " + LocalizeInstanceTitle(m.Groups["name"].Value, tr) + "</b>");
                        line = Stage.Replace(line, m => m.Groups["prefix"].Value + T(tr, m.Groups["stage"].Value) + m.Groups["suffix"].Value);
                        line = line.Replace("FORCED STATE (not evidence of natural surrender)", T(tr, "FORCED STATE (not evidence of natural surrender)"));
                        line = line.Replace("natural trigger", T(tr, "natural trigger"));
                        line = line.Replace("  seed ", "  시드 ");
                    }
                    else if (line.StartsWith("<color=", StringComparison.Ordinal))
                    {
                        foreach (var label in new[] { "SETUP INCOMPLETE: ", "Override: ", "Forced: ", "Set up: ", "Timeline:" })
                            line = line.Replace(">" + label, ">" + T(tr, label));
                        const string truce = "setup truce (participants don't fire at each other until setup ends)";
                        line = line.Replace("강제 설정: " + truce,
                            T(tr, "Override: setup truce (participants don't fire at each other until setup ends)"));
                    }
                    else if (line.StartsWith("<b>", StringComparison.Ordinal))
                    {
                        // Participant display. Never translate the participant tag or nickname.
                        line = line.Replace("spawning...", T(tr, "spawning..."))
                            .Replace("spawn failed: ", T(tr, "spawn failed: "));
                        foreach (string label in new[] { " existing raid bot", ", squad ", ", group ", ", hp ", ", nerve ", ", layer ", ", hands ", ", OUT OF AMMO" })
                        {
                            int boundary = label.StartsWith(", ", StringComparison.Ordinal) ? 2 : 1;
                            string key = label.Substring(boundary).TrimEnd();
                            string translated = T(tr, key);
                            string whitespace = label.EndsWith(" ", StringComparison.Ordinal) ? " " : "";
                            if (translated != key) line = line.Replace(label, label.Substring(0, boundary) + translated + whitespace);
                        }
                        line = line.Replace("(set)", T(tr, "(set)")).Replace("(debug override)", T(tr, "(debug override)"));
                        line = line.Replace("<color=#C75A4A>dead</color>", "<color=#C75A4A>" + T(tr, "dead") + "</color>");
                        if (line.EndsWith("removed", StringComparison.Ordinal)) line = line.Substring(0, line.Length - 7) + T(tr, "removed");
                    }
                    else if (line.StartsWith("   ", StringComparison.Ordinal))
                    {
                        // The prefixes belong to status-only lines. Preserve names, enum
                        // data, numeric fields, health, inventory and user-controlled values.
                        foreach (var pair in new[] {
                            new[] { "captor of ", "포로 통제 중: " },
                            new[] { "restraint: ", "구속: " },
                            new[] { "last check ", "마지막 판단 " },
                            new[] { "plan ", "계획 " },
                            new[] { " lets go in ", " 석방까지 " },
                            new[] { " GLANCING AWAY", " 시선 돌림" },
                            new[] { " (custody)", " (포로 통제 중)" },
                            new[] { ", covered", ", 엄호 중" },
                            new[] { " OPENING: ", " 빈틈: " },
                            new[] { " [simulated opening]", " [모의 빈틈]" },
                            new[] { " (he saw it gone)", " (사라진 것을 알아챔)" },
                            new[] { " (moving)", " (이동 중)" },
                            new[] { " SCRAMBLE", " 급히 회수" },
                            new[] { ", drawing", ", 무기 꺼내는 중" },
                            new[] { ", order ", ", 명령 " },
                            new[] { ", gesture ", ", 제스처 " },
                            new[] { ", dropped ", ", 투하함 " },
                            new[] { ", going for ", ", 회수하러 이동 " },
                            new[] { ", complying ", ", 명령 이행 중 " },
                        }) line = line.Replace(pair[0], pair[1]);
                        line = line.Replace(" accepted", " 수락됨").Replace(" unanswered (", " 응답 없음(")
                            .Replace(" s left)", "초 남음)");
                    }
                    if (line.StartsWith(" <color=", StringComparison.Ordinal))
                    {
                        line = TimelineCode.Replace(line, m => m.Groups["prefix"].Value + T(tr, m.Groups["kind"].Value) + m.Groups["suffix"].Value);
                        int endTag = line.IndexOf("</color> ", StringComparison.Ordinal);
                        if (endTag >= 0)
                        {
                            int from = endTag + "</color> ".Length;
                            string originalMessage = line.Substring(from);
                            string localized = TranslateStatus(originalMessage, tr);
                            if (localized != originalMessage) line = line.Substring(0, from) + localized;
                        }
                        // Free-form non-event timeline strings remain unchanged until their
                        // exact sources/meaning are verified; never mutate Scenario.Timeline.
                    }
                    lines[i] = line;
                }
                return string.Join("\n", lines);
            }
            catch (Exception) { return original; }
        }
    }
}
