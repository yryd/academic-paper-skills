#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Style lint for Chinese and English academic drafts (AI-tell + format).

Pattern ids map to references/06-zh-deai.md (A1–F5) and 07-zh2en.md (EN-*).

    lint_style.py paper/zh/*.md
    lint_style.py paper/en/results.md --lang en
    lint_style.py draft.md --extra my_phrases.txt --json

Exit 0 always unless --fail-on-warn / --fail-on-error is set: this is a triage
tool, not a gate. Stdlib only, Python 3.8+.
"""
import argparse
import glob
import json
import os
import re
import sys

ZH_SENT_END = "。！？；!?;"
EN_SENT_END = ".!?"

# (id, lang, regex, severity, message)
PATTERNS = [
    # ---------------- Chinese ----------------
    ("A1", "zh", r"(具有|有着)[^。；\n]{0,12}(重要|深远|重大)[^。；\n]{0,6}(意义|影响|价值)", "error",
     "意义通胀：删掉，或换成具体后果+条件。"),
    ("A1", "zh", r"为[^。；\n]{0,20}(提供|奠定)了?[^。；\n]{0,12}(理论指导|新思路|参考价值|重要依据)", "error",
     "万能收尾：写清楚在什么条件下改变了什么认识。"),
    ("A2", "zh", r"填补了?[^。；\n]{0,10}空白", "error", "不可证伪的空白宣称：删除或改为限定检索范围的说法。"),
    ("A2", "zh", r"(首次|率先)[^。；\n]{0,12}(系统|揭示|提出|报道|实现|发现)", "error",
     "「首次」需要检索边界+限定语，且不能出现在 Results。"),
    ("A3", "zh", r"(深入|充分|系统|深刻)(地)?(揭示|阐明|证实|反映)[^。；\n]{0,20}(内在机制|本质|规律|重要角色)", "error",
     "机制过度宣称：MD 一般只能给关联，降级为「与…一致/提示」。"),
    ("A3", "zh", r"(证明|证实)了?[^。；\n]{0,10}(机理|机制)", "warn", "机理不宜用「证明」，检查是否有自由能/电子结构证据。"),
    ("A4", "zh", r"综上所述|总而言之|由此可见", "warn", "结论段不要复述摘要；直接回答改变了什么认识。"),
    ("B1", "zh", r"(显著|大幅|极大|明显)(地)?(提高|提升|改善|增强|降低|增加|减少)", "warn",
     "「显著」默认读作统计显著：给数值、条件与误差，或改用中性动词。"),
    ("B1", "zh", r"(优异的?|良好的?|突出的?|卓越的?)(性能|能力|性质|效果|表现)", "warn", "空泛形容词：删，或换成可测的量。"),
    ("B2", "zh", r"(进一步|更加|愈发的?)?(显著|大幅)[^。；\n]{0,4}(地)?(提高|提升|改善)", "warn", "程度副词堆叠。"),
    ("B3", "zh", r"(进行了?|开展了?)[^。；\n]{0,10}(研究|分析|探讨|考察|表征)", "warn",
     "名词化空动词：直接写动作与对象（「计算了 298 K 的 MSD」）。"),
    ("B4", "zh", r"[\u4e00-\u9fa5]{2,6}、[\u4e00-\u9fa5]{2,6}、[\u4e00-\u9fa5]{2,6}", "info",
     "三连排比：确认三项都成立，否则删成两项。"),
    ("C1", "zh", r"值得注意的是|需要指出的是|不难发现|众所周知|毋庸置疑", "warn", "路标句：删，或把要点放进主句。"),
    ("C2", "zh", r"(^|[。；\n])\s*(首先|其次|再次|最后)[，,]", "warn", "机械序次词：让逻辑关系自己承担衔接。"),
    ("C2", "zh", r"不仅[^。；\n]{0,25}而且", "info", "「不仅…而且」对举：检查是否真的递进。"),
    ("C3", "zh", r"随着[^。；\n]{0,20}(发展|进步|需求)[^。；\n]{0,10}(日益|越来越)", "error",
     "模板化开头：第一句就要有具体问题与后果。"),
    ("E1", "zh", r"(导致|致使|造成)了?[^。；\n]{0,8}(下降|上升|提高|降低)", "info",
     "因果断言：确认是控制变量结果，不是同时变化的关联。"),
    ("E2", "zh", r"(可能|或许|推测|暗示)[^。；\n]{0,30}(有关|相关|导致|来自)", "info",
     "推测句：确认整段标注了证据层级（观察/关联/推测）。"),
    ("H1", "zh", r"本版|上一版|上版|修订版|修订说明|修改说明|相较上一稿", "error",
     "版本/修订历史不得出现在稿件中；变更说明只给作者。"),
    ("H2", "zh", r"本文档|本次更新|此次修订", "error",
     "写作过程或文档元信息不得出现在正文。"),
    ("H3", "zh", r"\bTODO\b|\bXXX\b|待核", "error",
     "占位符或待核标记未清理。"),
    ("H4", "zh", r"(?<![\w])/(?:home|Users)/[^\s，。；]+", "error",
     "本地绝对路径泄露内部目录结构。"),
    ("H5", "en", r"\brevision history\b|\bchangelog\b|\bthis version\b", "error",
     "Meta-information leaked into the manuscript."),
    ("F6", "zh", r"[图表]\s*@(?:fig|tbl)-", "error",
     "不要在 @fig/@tbl 前手写“图/表”：编译后会得到“图 图 1”。"),
    ("F1", "zh", r"\*\*[^*\n]{1,40}\*\*", "warn", "正文加粗强调：删。"),
    ("F2", "zh", r"——", "warn", "破折号插入语：改逗号、括号或断句。"),
    ("F3", "zh", r"[\u4e00-\u9fa5]，?[a-zA-Z]+,[^0-9]", "info", "中英标点混用：检查是否用了半角逗号。"),
    ("F4", "zh", r"^\s*[-*]\s+[\u4e00-\u9fa5]", "info", "列表化正文：确属可枚举项才用列表。"),
    # ---------------- English ----------------
    ("EN-A1", "en", r"\b(plays?|played)\s+(a\s+)?(crucial|pivotal|vital|key|critical)\s+role\b", "error",
     "significance inflation: delete or give the datum."),
    ("EN-A1", "en", r"\b(provides?|offers?)\s+(a\s+)?(new\s+)?(insight|perspective|avenue)\b", "warn",
     "generic value claim: state the consequence and its condition."),
    ("EN-A2", "en", r"\bfor\s+the\s+first\s+time\b|\bnovel\b(?!\s+(framework|method)\b)", "warn",
     "'first'/'novel' need a scope qualifier and a verified citation boundary."),
    ("EN-B1", "en", r"\b(significantly|dramatically|substantially|markedly)\s+(improv|enhanc|increas|decreas|reduc)", "warn",
     "If not statistical, give the number and the condition."),
    ("EN-B2", "en", r"\b(delve|leverage|harness|navigate|foster|underscore|showcase|elucidate|garner|embark)\b", "warn",
     "AI-favoured verb: use a plain field verb."),
    ("EN-C1", "en", r"\bIt\s+is\s+(important|worth|interesting)\s+to\s+(note|mention|emphasi[sz]e)\b", "warn",
     "signposting: just state it."),
    ("EN-C2", "en", r"\b(In\s+conclusion|To\s+summari[sz]e|Overall,)\b", "info",
     "generic closer: answer what changed and under what condition."),
    ("EN-D1", "en", r"—", "error", "em dash: use a comma, semicolon, parentheses or a full stop."),
    ("EN-D2", "en", r"\*\*[^*\n]{1,40}\*\*", "warn", "bold emphasis in running prose: delete."),
    ("EN-E1", "en", r",\s+(highlighting|underscoring|reflecting|demonstrating|suggesting)\s+the\b", "warn",
     "trailing -ing clause: state the mechanism or stop the sentence."),
    ("EN-E2", "en", r"\b(a|an)\s+\w+,\s+\w+,\s+and\s+\w+\b", "info",
     "possible rule-of-three: keep only what is true."),
]


def sentences(text, lang):
    seps = ZH_SENT_END if lang == "zh" else EN_SENT_END
    out, buf = [], ""
    for ch in text:
        buf += ch
        if ch in seps:
            if buf.strip():
                out.append(buf.strip())
            buf = ""
    if buf.strip():
        out.append(buf.strip())
    return out


def is_cjk(s):
    return any("\u4e00" <= c <= "\u9fff" for c in s)


def lint_file(path, extra_patterns=(), langs=("zh", "en")):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    text = "\n".join(lines)
    hits = []
    all_pats = list(PATTERNS) + list(extra_patterns)
    for pid, lang, rx, sev, msg in all_pats:
        if lang not in langs:
            continue
        cre = re.compile(rx, re.M)
        for m in cre.finditer(text):
            ln = text.count("\n", 0, m.start()) + 1
            frag = m.group(0).strip()
            if len(frag) > 60:
                frag = frag[:57] + "…"
            hits.append({"id": pid, "line": ln, "match": frag, "severity": sev,
                         "message": msg})

    # long sentences without a stop (the "one comma to the end" habit)
    sents = sentences(text, "zh")
    for s in sents:
        core = s.rstrip(ZH_SENT_END + " ")
        if is_cjk(core) and len(core) > 60 and core.count("，") >= 3:
            hits.append({"id": "C5", "line": text.count("\n", 0, max(0, text.find(s[:12]))) + 1,
                         "match": core[:40] + "…", "severity": "info",
                         "message": f"长句({len(core)}字，{core.count('，')}个逗号)：考虑拆句。"})

    words = len(re.findall(r"[A-Za-z']+", text))
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    metrics = {
        "chars_cjk": cjk,
        "words_en": words,
        "sentences": len([s for s in sents if s.strip()]),
        "avg_sentence_cjk": round(cjk / max(1, len([s for s in sents if is_cjk(s)])), 1),
        "em_dash": text.count("—"),
        "bold": len(re.findall(r"\*\*", text)) // 2,
        "bullets": len(re.findall(r"^\s*[-*]\s+", text, re.M)),
    }
    return hits, metrics


def load_extra(path):
    out = []
    if not path:
        return out
    with open(path, encoding="utf-8") as f:
        for ln in f:
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            out.append((f"X{len(out)+1}", "zh" if is_cjk(s) else "en",
                        re.escape(s), "warn", f"项目自定义禁用：{s}"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--lang", choices=["zh", "en", "both"], default="both")
    ap.add_argument("--extra", help="file with one discouraged phrase per line")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on-error", action="store_true")
    ap.add_argument("--fail-on-warn", action="store_true")
    a = ap.parse_args()

    langs = ("zh", "en") if a.lang == "both" else (a.lang,)
    extra = load_extra(a.extra)
    files = []
    for p in a.paths:
        files.extend(sorted(glob.glob(p)) or ([p] if os.path.exists(p) else []))
    if not files:
        print("no input files", file=sys.stderr)
        sys.exit(2)

    report, total = [], {"error": 0, "warn": 0, "info": 0}
    for fp in files:
        hits, metrics = lint_file(fp, extra, langs)
        for h in hits:
            total[h["severity"]] = total.get(h["severity"], 0) + 1
        report.append({"file": fp, "metrics": metrics, "hits": hits})

    if a.json:
        print(json.dumps({"files": report, "totals": total}, ensure_ascii=False, indent=1))
    else:
        for item in report:
            hits = item["hits"]
            m = item["metrics"]
            print(f"\n== {item['file']}  ({m['chars_cjk']} 汉字 / {m['words_en']} words, "
                  f"{m['sentences']} sentences, em-dash={m['em_dash']}, bold={m['bold']})")
            if not hits:
                print("   clean")
                continue
            by = {}
            for h in hits:
                by.setdefault(h["id"], []).append(h)
            for pid in sorted(by):
                group = by[pid]
                print(f"   [{pid}] {group[0]['severity']:5s} x{len(group)}  {group[0]['message']}")
                for h in group[:3]:
                    print(f"        L{h['line']}: {h['match']}")
                if len(group) > 3:
                    print(f"        … and {len(group)-3} more")
        print(f"\ntotals: error={total['error']} warn={total['warn']} info={total['info']}")
        if total["error"] or total["warn"]:
            print("按 references/06-zh-deai.md 逐条处理；命中不等于必删，但每条都要有取舍理由。")

    code = 0
    if a.fail_on_warn and (total["error"] or total["warn"]):
        code = 1
    if a.fail_on_error and total["error"]:
        code = 1
    sys.exit(code)


if __name__ == "__main__":
    main()
