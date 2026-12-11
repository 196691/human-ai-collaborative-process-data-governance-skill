# -*- coding: utf-8 -*-
"""run.py —— 把成品的创作过程从聊天记录里捋出来

用法：
  python run.py index                     建索引（只读，不改任何原始文件）
  python run.py locate                    告诉每份成品落在哪几段对话
  python run.py find  <关键词> [条数]      在全部聊天记录里搜，标出最早命中（起点候选）
  python run.py show  <编号> <起> <止>     看某段对话（摘录：作者前100 + AI头100 + 尾100）
  python run.py diff  <成品名> <编号> <序号> 成品与某条 AI 回复逐块比对（双向）
  python run.py build                     生成交付物（完整版，不切段）
  python run.py split                     按段切一份额外的（不覆盖完整版）
"""
import os, sys, io, json, csv, hashlib, random, difflib, re, shutil
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_common import (load_json, to_rounds, iter_raw_files, draft_text, norm,
                        fingerprints, md5_of, ts_str)

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)

# 工作区：优先用当前目录（里面有 00_本次配置.json 就用它），否则退回脚本旁边
WORKSPACE = os.getcwd() if os.path.exists(os.path.join(os.getcwd(), "00_本次配置.json")) else PKG
CFGPATH = os.path.join(WORKSPACE, "00_本次配置.json")
if not os.path.exists(CFGPATH):
    print("✗ 找不到 00_本次配置.json")
    print("  请在工作目录下放一份配置（可从 templates/config.example.json 复制），")
    print("  或者先按 references/向用户提问.md 问清楚再写。")
    raise SystemExit(1)
CFG = json.load(open(CFGPATH, encoding="utf-8"))
P = CFG.get("params", {})
WORK = os.path.join(WORKSPACE, "work")
os.makedirs(WORK, exist_ok=True)
IDX = os.path.join(WORK, "索引.jsonl")
FLEN = P.get("finger_len", 25); FSTEP = P.get("finger_step", 1)
HITMIN = P.get("hit_min", 12)
STRONG = P.get("strong", 95); MID = P.get("mid", 80); WEAK = P.get("weak", 60)


def die(msg):
    print("✗ " + msg); sys.exit(1)


def need(key, human):
    v = CFG.get(key)
    if not v:
        die(f"配置里 `{key}` 是空的——{human}")
    return v


def rcsv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wcsv(path, rows):
    if not rows:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)


def finals():
    """要做的成品清单"""
    d = need("final_dir", "成品文件放在哪个文件夹？")
    which = CFG.get("which") or "ALL"
    names = ([f for f in os.listdir(d) if not f.startswith("~$") and not f.startswith(".")]
             if which == "ALL" else list(which))
    out = []
    for n in names:
        p = os.path.join(d, n)
        if os.path.isfile(p):
            out.append((p, n))
        else:
            print(f"  ! 找不到成品：{n}")
    if not out:
        die("成品文件名都对不上，请确认 `which` 里写的是成品文件夹里的文件名")
    return out


# ================= index =================
def cmd_index():
    chat = need("chat_dir", "聊天记录放在哪个文件夹？")
    fs = iter_raw_files(chat)
    print(f"① 建索引：{chat}")
    n_win = n_round = 0
    rows = []
    with open(IDX, "w", encoding="utf-8") as out:
        for fp in fs:
            rel = os.path.relpath(fp, chat)
            name = os.path.basename(fp)
            try:
                d = load_json(fp)
            except Exception as e:
                print(f"  ! 跳过（解析失败）{name}: {e}")
                continue
            msgs = d if isinstance(d, list) else d.get("messages", d)
            if not isinstance(msgs, list):
                msgs = []
            rds, noreply, _ = to_rounds(msgs)
            n_win += 1; n_round += len(rds)
            times = [r["t_start"] for r in rds if r["t_start"]]
            rows.append(dict(编号="", 文件=name, 路径=rel, 条数=len(msgs), 轮数=len(rds),
                             无回复=noreply, 起点=min(times) if times else "",
                             终点=max(times) if times else ""))
            for rd in rds:
                out.write(json.dumps(dict(文件=name, 路径=rel, 序号=rd["round"],
                                          时间=rd["t_start"], 作者=rd["user_text"],
                                          AI思考=rd["ai_thinking"], AI=rd["ai_text"]),
                                     ensure_ascii=False) + "\n")
    rows.sort(key=lambda x: (str(x["起点"] or "9999"), x["文件"]))
    for i, r in enumerate(rows, 1):
        r["编号"] = "W%03d" % i
    wcsv(os.path.join(WORK, "总表.csv"), rows)
    print(f"   文件 {n_win} 个｜对话 {n_round} 条｜索引 {os.path.getsize(IDX)/1024/1024:.1f} MB")

    print(f"② 算覆盖率：{len(finals())} 份成品")
    fplist = []
    for fp, fn in finals():
        t = norm(draft_text(fp))
        fplist.append((fn, t, fingerprints(t, FLEN, FSTEP)))
        print(f"   {fn}: {len(t)} 字（归一化后）")
    code_of = {r["文件"]: r["编号"] for r in rows}
    hits = []
    with open(IDX, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            for fn, t, fsh in fplist:
                for pos, txt in (("作者", r["作者"]), ("AI", r["AI"]), ("AI思考", r["AI思考"])):
                    s = norm(txt)
                    if len(s) < 120:
                        continue
                    h = len(fingerprints(s, FLEN, FSTEP) & fsh)
                    if h < HITMIN:
                        continue
                    cov = difflib.SequenceMatcher(None, t, s, autojunk=False).ratio()
                    hits.append(dict(成品=fn, 编号=code_of.get(r["文件"], ""), 文件=r["文件"],
                                     序号="第%d轮" % r["序号"], 位置=pos, 时间=r["时间"],
                                     覆盖率="%.1f%%" % (cov * 100), 字数=len(s)))
    wcsv(os.path.join(WORK, "覆盖率.csv"), hits)
    print(f"   可能相关的对话 {len(hits)} 条 → work/覆盖率.csv")


# ================= locate =================
def cmd_locate():
    rows = rcsv(os.path.join(WORK, "覆盖率.csv"))
    if not rows:
        die("还没有 work/覆盖率.csv，先跑 index")
    out = []
    for fn in dict.fromkeys(r["成品"] for r in rows):
        rs = sorted([r for r in rows if r["成品"] == fn], key=lambda x: x["时间"])
        prev = {}
        for r in rs:
            cov = float(r["覆盖率"].rstrip("%"))
            pos = r["位置"]
            slope = "" if pos not in prev else "%+.1f" % (cov - prev[pos])
            prev[pos] = cov
            if pos == "AI" and cov >= STRONG:
                v = "成稿那一轮（很可能）"
            elif pos == "AI" and cov >= MID:
                v = "成稿那一轮（需逐块核对）"
            elif pos == "AI" and cov >= WEAK:
                v = "写作中／过渡版"
            elif pos == "作者":
                v = "作者贴出来的稿子"
            else:
                v = "写作中"
            out.append(dict(r, 斜率=slope, 参考判断=v))
        ai = [r for r in rs if r["位置"] == "AI"]
        au = [r for r in rs if r["位置"] == "作者"]
        best_ai = max(ai, key=lambda x: float(x["覆盖率"].rstrip("%"))) if ai else None
        best_au = max(au, key=lambda x: float(x["覆盖率"].rstrip("%"))) if au else None
        print(f"\n【{fn}】")
        if best_ai:
            print(f"  AI 写的里面最像的：{best_ai['编号']} {best_ai['序号']} {best_ai['时间']} 覆盖率 {best_ai['覆盖率']}")
        if best_au:
            print(f"  作者贴的里面最像的：{best_au['编号']} {best_au['序号']} {best_au['时间']} 覆盖率 {best_au['覆盖率']}")
        if best_ai and best_au and float(best_au["覆盖率"].rstrip("%")) > float(best_ai["覆盖率"].rstrip("%")):
            print("  注意：作者贴出来的覆盖率更高——那是把稿子贴回来给你看，不是 AI 写的。成稿要往 AI 那边找。")
    wcsv(os.path.join(WORK, "定稿链.csv"), out)
    print("\n→ work/定稿链.csv（逐条覆盖率与参考判断）")


# ================= find =================
def cmd_find():
    if len(sys.argv) < 3:
        die("用法: run.py find <关键词> [最多显示条数]")
    kw = sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    if not os.path.exists(IDX):
        die("还没有索引，先跑 index")
    code_of = {}
    for r in rcsv(os.path.join(WORK, "总表.csv")):
        code_of[r["文件"]] = r["编号"]
    hits = []
    with open(IDX, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            where = []
            if kw in r["作者"]: where.append("作者")
            if kw in r["AI"]: where.append("AI")
            if kw in r["AI思考"]: where.append("AI思考")
            if where:
                hits.append((r["时间"], code_of.get(r["文件"], ""), r["文件"], r["序号"],
                             "/".join(where), r["作者"][:100]))
    hits.sort()
    print(f"「{kw}」在聊天记录里出现 {len(hits)} 条")
    if hits:
        print(f"\n最早出现在：{hits[0][0]}  {hits[0][1]} 第{hits[0][3]}条  （{hits[0][4]}）")
        print(f"  作者当时说：「{hits[0][5]}」")
        print("\n最早 5 条：")
        for h in hits[:5]:
            print(f"  {h[0]}  {h[1]:>5} 第{h[3]:<5}轮 {h[4]:<10}「{h[5][:50]}」")
        print("\n最晚 5 条：")
        for h in hits[-5:]:
            print(f"  {h[0]}  {h[1]:>5} 第{h[3]:<5}轮 {h[4]:<10}「{h[5][:50]}」")
        print(f"\n要看某一段：run.py show <编号> <起> <止>")


# ================= show =================
def cmd_show():
    if len(sys.argv) < 3:
        die("用法: run.py show <编号> <起> <止>")
    code = sys.argv[2]
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    b = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
    if not os.path.exists(IDX):
        die("还没有索引，先跑 index")
    code_of = {}
    for r in rcsv(os.path.join(WORK, "总表.csv")):
        code_of.setdefault(r["编号"], r["文件"])
    target = code_of.get(code, code)
    U, H, T = P.get("sample_user", 200), P.get("sample_ai_head", 100), P.get("sample_ai_tail", 100)
    n = 0
    with open(IDX, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["文件"] != target:
                continue
            if not (a <= r["序号"] <= b):
                continue
            n += 1
            ai = r["AI"] or ""
            print(f"\n── {code} 第{r['序号']}条  {r['时间']}  作者{len(r['作者'])}字  AI{len(ai)}字")
            print(f"   作者（前{U}字）: {r['作者'][:U]}")
            print(f"   AI 开头: {ai[:H]}")
            print(f"   AI 结尾: {ai[-T:] if len(ai) > T else ''}")
    if not n:
        print(f"这段区间里没有内容（编号 {code}，第 {a}–{b} 条）")
    else:
        print(f"\n（这是摘录，不是全文。要看全文只在成稿那一轮这么做。）")


# ================= diff =================
def cmd_diff():
    if len(sys.argv) < 5:
        die("用法: run.py diff <成品文件名> <编号> <第几条>")
    fn, code, seq = sys.argv[2], sys.argv[3], int(sys.argv[4])
    d = need("final_dir", "成品文件放在哪个文件夹？")
    fp = os.path.join(d, fn)
    if not os.path.exists(fp):
        die(f"找不到成品：{fp}")
    text = norm(draft_text(fp))
    code_of = {}
    for r in rcsv(os.path.join(WORK, "总表.csv")):
        code_of.setdefault(r["编号"], r["文件"])
    target = code_of.get(code, code)
    got = None
    with open(IDX, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["文件"] == target and r["序号"] == seq:
                got = r; break
    if not got:
        die("索引里没找到这一条")
    cand = norm(got["AI"] or got["作者"])
    sm = difflib.SequenceMatcher(None, text, cand, autojunk=False)
    only_final, only_cand = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if i2 - i1:      # 成品有、这条没有
            only_final.append((i1, text[i1:i2]))
        if j2 - j1:      # 这条有、成品没有
            only_cand.append((j1, cand[j1:j2]))
    print(f"成品 {fn}  对比  {code} 第{seq}轮")
    print(f"成品 {len(text)} 字｜这一轮 {len(cand)} 字｜相似度 {sm.ratio()*100:.1f}%")
    print(f"\n【成品有、这一轮没有】共 {len(only_final)} 块")
    for pos, seg in sorted(only_final, key=lambda x: -len(x[1]))[:15]:
        print(f"  - {seg[:120]}")
    print(f"\n【这一轮有、成品没有】共 {len(only_cand)} 块")
    for pos, seg in sorted(only_cand, key=lambda x: -len(x[1]))[:15]:
        print(f"  + {seg[:120]}")
    print("\n提示：「成品有、这一条没有」的块，拿其中十几个字回聊天记录搜（run.py find），")
    print("      出现在这一条之后的，就是后来补进去的内容，终点要延到那一轮。")



# ---------- 脱敏（只处理五类） ----------
PAT_ID = re.compile(r"(?<!\d)(\d{12})(\d{6})(?!\d)")
PAT_CARD = re.compile(r"(?<!\d)(\d{10,13})(\d{6})(?!\d)")
PAT_PHONE = re.compile(r"(?<!\d)(1[3-9]\d{3})(\d{6})(?!\d)")
PAT_MAIL = re.compile(r"([\w.+-]+@[\w-]+\.[\w.]+)")
PAT_WX = re.compile(r"(?:微信|weixin|WX|wx|V信|vx|薇信)[号：:\s]*([A-Za-z][A-Za-z0-9_-]{5,19})(?![A-Za-z0-9_-])")
PAT_QQ = re.compile(r"(?:QQ|qq|扣扣)[号：:\s]*(\d{5,11})(?!\d)")
PAT_PLATE = re.compile(r"([京津沪渝冀豫云辽黑湘皖鲁新苏浙赣鄂桂甘晋蒙陕吉闽贵粤青藏川宁琼使领][A-HJ-NP-Z][A-HJ-NP-Z0-9]{4,5}[A-HJ-NP-Z0-9挂学警港澳])")
PAT_ADDR2 = re.compile(r"([\u4e00-\u9fa5]{1,8}(?:省|自治区)[\u4e00-\u9fa5]{1,8}市)([\u4e00-\u9fa5]{1,8}(?:区|县)[\u4e00-\u9fa5A-Za-z0-9]{0,20}(?:路|街|道|号|栋|楼|室|村))")
PAT_ADDR1 = re.compile(r"([\u4e00-\u9fa5]{1,8}市)([\u4e00-\u9fa5]{1,8}(?:区|县)[\u4e00-\u9fa5A-Za-z0-9]{0,20}(?:路|街|道|号|栋|楼|室|村))")


def _luhn(digits):
    """银行卡号必过 Luhn 校验；证书号、订单号、URL 里的长数字基本过不了。"""
    if not digits.isdigit() or not (16 <= len(digits) <= 19):
        return False
    tot, alt = 0, False
    for ch in reversed(digits):
        n = int(ch)
        if alt:
            n *= 2
            if n > 9:
                n -= 9
        tot += n
        alt = not alt
    return tot % 10 == 0


def mask_text(s, log):
    """五类脱敏：手机/身份证/银行卡/邮箱 末6位→XXXXXX；详细地址只留到市级"""
    if not s:
        return s
    def rec(kind, orig, new):
        log.append((kind, orig, new))
        return new
    # 先挖掉链接，脱敏完再放回（链接里的数字／路径不能被当成卡号或地址）
    urls = []
    def _stash(m):
        urls.append(m.group(0))
        return "\u0000URL%d\u0000" % (len(urls) - 1)
    s = re.sub(r"(?:https?://|www\.)[^\s\u4e00-\u9fa5]+|[\w.-]+\.(?:cn|com|net|org|io|ai)/[^\s\u4e00-\u9fa5]*", _stash, s)
    s = PAT_ID.sub(lambda m: rec("身份证号", m.group(0), m.group(1) + "XXXXXX"), s)
    def _card(m):
        v = m.group(0)
        return rec("银行卡号", v, m.group(1) + "XXXXXX") if _luhn(v) else v
    s = PAT_CARD.sub(_card, s)
    s = PAT_PHONE.sub(lambda m: rec("手机号", m.group(0), m.group(1) + "XXXXXX"), s)
    def _mail(m):
        v = m.group(1)
        if "@" not in v:
            return v
        local, dom = v.split("@", 1)
        if len(local) <= 2:
            new = "*" * len(local) + "@" + dom
        else:
            new = local[:2] + "******" + "@" + dom
        return rec("邮箱", v, new)
    s = PAT_MAIL.sub(_mail, s)
    def _wx(m):
        v = m.group(1)
        return rec("微信号", v, v[:-6] + "XXXXXX") if len(v) > 8 else v
    s = PAT_WX.sub(_wx, s)
    def _qq(m):
        v = m.group(1)
        return rec("QQ号", v, v[:-6] + "XXXXXX") if len(v) > 7 else v
    s = PAT_QQ.sub(_qq, s)
    s = PAT_PLATE.sub(lambda m: rec("车牌号", m.group(0), m.group(0)[:2] + "XXXXXX"), s)
    s = PAT_ADDR2.sub(lambda m: rec("详细地址", m.group(0), m.group(1) + "XXXXXX"), s)
    s = PAT_ADDR1.sub(lambda m: rec("详细地址", m.group(0), m.group(1) + "XXXXXX"), s)
    for i, u in enumerate(urls):
        s = s.replace("\u0000URL%d\u0000" % i, u)
    return s


RISK_WORDS = ["炸掉", "炸死", "杀掉", "杀了", "颠覆政权", "暴恐", "恐怖袭击",
              "枪支弹药", "制毒", "贩毒", "报复社会", "危害国家安全"]


def risk_scan(items, span=60):
    """合规速查第一遍：只捞候选＋上下文，不做判断。
    第二遍由人/AI 看上下文判断：这是创作、推演、模拟，还是真实主张。"""
    hits = []
    for it in items:
        blob = (it["作者"] or "") + (it["AI"] or "")
        for w in RISK_WORDS:
            k = blob.find(w)
            if k >= 0:
                hits.append(dict(序号=it["序号"], 词=w,
                                 上下文=blob[max(0, k - span):k + len(w) + span]))
                break
    return hits


# ================= build =================
def cmd_build():
    outf = need("out_dir", "整理好的东西放到哪个文件夹？")
    out = os.path.join(outf, "_raw")
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out, exist_ok=True)
    assign = rcsv(os.path.join(WORK, "归属判定.csv"))
    if not assign:
        die("缺 work/归属判定.csv —— 请先把你判断的起止写成这张表（列：成品,编号,起,止,备注）")
    total = rcsv(os.path.join(WORK, "总表.csv"))
    path_of = {r["编号"]: r["路径"] for r in total}
    chat = CFG["chat_dir"]

    # 读索引到内存（只读一次）
    data = {}
    with open(IDX, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            data.setdefault((r["文件"], r["序号"]), r)

    # 清掉上一次可能残留的切片目录，避免新旧混在一起
    _old_cut = os.path.join(out, "01_整理好的对话_分段的")
    if os.path.isdir(_old_cut):
        shutil.rmtree(_old_cut)
    os.makedirs(os.path.join(out, "01_整理好的对话"), exist_ok=True)
    from collections import OrderedDict
    per = OrderedDict()
    for r in assign:
        per.setdefault(r["成品"].strip(), []).append(r)

    src_rows, det_rows, stats = [], [], []
    mlog_all, risk_all = {}, {}
    for fn, rs in per.items():
        # 按每条的真实时间排，避免跨文件乱序
        def key(r):
            rec = data.get((os.path.basename(path_of.get(r["编号"], "")), int(r["起"])))
            return (rec["时间"] if rec else "9999", r["编号"], int(r["起"]))
        rs.sort(key=key)
        items = []
        for r in rs:
            code = r["编号"].strip()
            fname = os.path.basename(path_of.get(code, ""))
            if not fname:
                print(f"  ! 编号不认识：{code}"); continue
            for seq in range(int(r["起"]), int(r["止"]) + 1):
                rec = data.get((fname, seq))
                if not rec:
                    continue
                items.append(rec)
        if not items:
            print(f"  ! {fn}：一条都没取到"); continue
        name = os.path.splitext(fn)[0][:60]
        mlog = []
        mlog_all[fn] = mlog
        masked = []
        for r in items:
            masked.append(dict(序号=r["序号"], 时间=r["时间"],
                               作者=mask_text(r["作者"], mlog),
                               AI思考=mask_text(r["AI思考"], mlog),
                               AI=mask_text(r["AI"], mlog),
                               原文件=r["文件"], 原序号=r["序号"]))
        for i, r in enumerate(masked, 1):
            r["序号"] = i
        with open(os.path.join(out, "01_整理好的对话", f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(masked, f, ensure_ascii=False, indent=1)
        for i, r in enumerate(items, 1):
            src_rows.append(dict(成品=fn, 序号=i, 时间=r["时间"], 原文件=r["文件"],
                                 原序号=r["序号"], 备注=""))
            det_rows.append(dict(成品=fn, 序号=i, 时间=r["时间"],
                                 作者字数=len(r["作者"]), AI思考字数=len(r["AI思考"]),
                                 AI字数=len(r["AI"]), 合计=len(r["作者"]) + len(r["AI思考"]) + len(r["AI"]),
                                 有AI思考="是" if r["AI思考"] else "否",
                                 原文件=r["文件"], 原序号=r["序号"]))
        dts = [datetime.strptime(ts_str(r["时间"])[:19], "%Y-%m-%d %H:%M:%S") for r in items if r["时间"]]
        span = (max(dts) - min(dts)).total_seconds() / 3600 if dts else 0
        def sess(thr):
            dd = sorted(dts); segs = []; s = pv = dd[0]
            for t in dd[1:]:
                if (t - pv).total_seconds() / 60 > thr:
                    segs.append((s, pv)); s = t
                pv = t
            segs.append((s, pv))
            return sum((b - a).total_seconds() / 3600 for a, b in segs), len(segs)
        wh, ns = sess(P.get("work_break_min", 60))
        risk_all[fn] = risk_scan(items)
        stats.append(dict(成品=fn, 条数=len(items), 文件数=len(set(r["文件"] for r in items)),
                          起点=items[0]["时间"], 终点=items[-1]["时间"],
                          跨度=span, 工时=wh, 段数=ns))
        print(f"  ✓ {fn}：{len(items)} 轮 / {len(set(r['文件'] for r in items))} 个文件")

    wcsv(os.path.join(out, "03_转译表.csv"), src_rows)
    wcsv(os.path.join(out, "04_字段表.csv"), det_rows)

    # ================= 02_治理报告.md =================
    S = ["# 治理报告\n"]
    S.append(f"生成时间：{datetime.now():%Y-%m-%d %H:%M:%S}\n")
    S.append("## 这是什么\n")
    S.append(f"把 {len(stats)} 份成品的创作过程，从聊天记录里整理出来的结果。全部原文照录，"
             "只对账号类信息做了遮蔽（见「脱敏」一节）。\n")
    S.append("| 文件 | 装什么 |\n|---|---|")
    S.append("| 01_整理好的对话/ | 每份成品一个文件，相关对话按时间排好 |")
    S.append("| 02_治理报告.md | 本文件：起止、取舍、脱敏、合规、能证到哪一步、核对，末尾附治理流程与参数 |")
    S.append("| 03_转译表.csv | 每一轮 ↔ 原始文件第几轮 |")
    S.append("| 04_字段表.csv | 每一轮的字数、时间、有没有 AI 思考 |")
    S.append("")
    S.append("## 总览\n")
    S.append("| 成品 | 轮数 | 来自几个文件 | 起点 | 终点 | 时间跨度 | 实际耗时 |")
    S.append("|---|---|---|---|---|---|---|")
    for s in stats:
        S.append(f"| {s['成品']} | {s['条数']} | {s['文件数']} | {s['起点']} | {s['终点']} | {s['跨度']:.1f} 小时 | {s['工时']:.1f} 小时 |")
    for s in stats:
        S += ["", f"## {s['成品']}\n"]
        S.append(f"共 {s['条数']} 轮，来自 {s['文件数']} 个聊天记录文件。")
        S.append(f"时间：{s['起点']} → {s['终点']}，跨度 {s['跨度']:.1f} 小时（{s['跨度']/24:.1f} 天）；"
                 f"实际耗时 {s['工时']:.1f} 小时，分 {s['段数']} 段会话（中断超 {P.get('work_break_min',60)} 分钟算断）。")
        S += ["", "### 取的范围\n", "| 文号 | 起 | 止 | 轮数 | 备注 |", "|---|---|---|---|---|"]
        for r in per[s['成品']]:
            S.append(f"| {r['编号']} | 第{r['起']}轮 | 第{r['止']}轮 | {int(r['止'])-int(r['起'])+1} | {r.get('备注','')} |")
        S += ["", "### 没有收的\n",
              "（执行人补：哪些对话没进来、为什么——只是评价、只是复贴、在讲别的事。可跑 locate 看覆盖率表逐条说明。）"]
        S += ["", "### 需要说明的\n"]
        empties = [x for x in det_rows if x["成品"] == s["成品"] and x["AI字数"] == 0]
        S.append(f"- AI 没有正文的：{len(empties)} 轮" +
                 ("（第 " + "、".join(str(e['序号']) for e in empties) + " 轮）" if empties else ""))
        S += ["", "### 脱敏\n"]
        if mlog_all.get(s['成品']):
            S.append("只处理账号类信息，规则：手机号／身份证／银行卡／邮箱／微信／QQ／车牌 → 末 6 位换成 XXXXXX；详细地址 → 只留到市级。\n")
            S.append("| 类型 | 原文 | 处理后 |\n|---|---|---|")
            seen = set()
            for kind, o, n in mlog_all[s['成品']]:
                if (kind, o) in seen: continue
                seen.add((kind, o))
                S.append(f"| {kind} | `{o}` | `{n}` |")
        else:
            S.append("扫过一遍，没有扫到需要遮蔽的账号类信息或详细地址。")
        S += ["", "### 合规\n"]
        rh = risk_all.get(s['成品']) or []
        if rh:
            S.append(f"第一遍扫出 {len(rh)} 条候选。**这是候选，不是结论**——请逐条看上下文，判断属于"
                     "创作情节、假设推演、模拟场景，还是真实主张；只有真实主张才需要处理，"
                     "创作和推演照留。\n")
            for h in rh:
                S.append(f"**第{h['序号']}轮〔{h['词']}〕**")
                S.append(f"> …{h['上下文']}…")
                S.append("")
                S.append("- 判断：☐创作情节 ☐假设推演 ☐模拟场景 ☐真实主张（需处理）")
                S.append("")
        else:
            S.append("扫过一遍，没有发现。")
        S += ["", "### 能证到哪一步\n",
              "（执行人补：成品与聊天记录能对上的最高程度、对不上的是什么、成品上的日期和实际时间是否一致。证明不了的照实写。）"]
    # 核对并进报告
    ok = True
    S += ["", "## 核对\n"]
    for s in stats:
        n1 = s["条数"]
        n2 = sum(1 for r in src_rows if r["成品"] == s["成品"])
        n3 = sum(1 for r in det_rows if r["成品"] == s["成品"])
        good = n1 == n2 == n3
        ok = ok and good
        S.append(f"- {s['成品']}：{n1} 轮 ＝ 转译表 {n2} 行 ＝ 字段表 {n3} 行 → {'✓' if good else '✗'}")
    S += ["", "### 文件指纹\n"]
    files = []
    for s in stats:
        fp = os.path.join(out, "01_整理好的对话", os.path.splitext(s["成品"])[0][:60] + ".json")
        if os.path.exists(fp):
            S.append(f"- {os.path.basename(fp)}  {md5_of(fp)}"); files.append(fp)
    for fn in ("03_转译表.csv", "04_字段表.csv"):
        fp = os.path.join(out, fn)
        if os.path.exists(fp):
            S.append(f"- {fn}  {md5_of(fp)}"); files.append(fp)
    h = hashlib.md5()
    for fp in sorted(files):
        h.update(open(fp, "rb").read())
    S.append(f"\n整包：{h.hexdigest()}（{len(files)} 个文件）")
    random.seed(P.get("random_seed", 20261207))
    S += ["", "### 抽查\n"]
    for s in stats:
        k = 2 if s["条数"] <= 100 else (5 if s["条数"] <= 1000 else max(1, s["条数"] // 9))
        picks = sorted(random.sample(range(1, s["条数"] + 1), min(k, s["条数"])))
        S.append(f"- {s['成品']}（{s['条数']} 轮）抽 {len(picks)} 轮：第 " + "、".join(map(str, picks)) + " 轮")
    S.append(f"\n**核对{'通过' if ok else '未通过'}。**")
    open(os.path.join(out, "02_治理报告.md"), "w", encoding="utf-8").write("\n".join(S))

    # ================= 报告最后一节：治理流程与参数 =================
    S += ["", "---", "", "## 治理流程与参数", ""]
    S.append("### 参数")
    S.append("```json")
    S.append(json.dumps(P, ensure_ascii=False, indent=2))
    S.append("```")
    S += ["", "### 这次做了什么"]
    S.append("1. **建索引**：把聊天记录全部读一遍，给每个文件编号、算出每一轮的字数与时间（原始文件只读，未改名、未移动、未写入）。")
    S.append("2. **定位**：拿成品与每一轮比对覆盖率；先看位置（AI 写的 / 作者贴出来的），再看覆盖率怎么涨。")
    S.append("3. **找起点**：用成品里最独特的词在全部聊天记录里搜，取最早出现的那一轮；再沿时间往前查几个相邻会话，确认没有更早的。")
    S.append("4. **定成稿**：对覆盖率最高的几轮做逐块比对，看成品多了什么、少了什么。")
    S.append("5. **定终点**：把「成品有、成稿轮没有」的每一块取短语回库搜；出现在成稿之后的，就是后来补进去的，终点延到那一轮；再沿时间往后查几个相邻会话，确认没有新增。")
    S.append("6. **生成**：按判断表抽取、脱敏、算工时、写报告与两张表。")
    S += ["", "### 投入与时段"]
    S.append("| 成品 | 轮数 | 跨几个文件 | 时间跨度(小时) | 实际耗时(小时) | 会话段数 | 每天轮数 | AI 思考占比 |")
    S.append("|---|---|---|---|---|---|---|---|")
    for s in stats:
        rows_w = [x for x in det_rows if x["成品"] == s["成品"]]
        tri = sum(1 for x in rows_w if x["有AI思考"] == "是")
        ratio = f"{tri/len(rows_w)*100:.0f}%" if rows_w else "—"
        days = {}
        for x in rows_w:
            d = str(x["时间"])[:10]
            days[d] = days.get(d, 0) + 1
        daytxt = "；".join(f"{k} {v} 轮" for k, v in sorted(days.items())) or "—"
        S.append(f"| {s['成品']} | {s['条数']} | {s['文件数']} | {s['跨度']:.1f} | {s['工时']:.1f} | {s['段数']} | {daytxt} | {ratio} |")
    S += ["", "### 可复现"]
    S.append("参数见上；同一个索引重跑，条数与轮次应完全一致（抽查用固定随机种子）。")
    open(os.path.join(out, "02_治理报告.md"), "w", encoding="utf-8").write("\n".join(S))

    # ---------- 排版：单份 / 多份 两套目录 ----------
    arrange_output(outf, out, stats, P)
    shutil.rmtree(out, ignore_errors=True)

    print(f"\n{'✓' if ok else '✗'} 核对{'通过' if ok else '未通过'} → {outf}")
    big = [s for s in stats if s["条数"] > 100]
    if big:
        print(f"超过 100 轮的 {len(big)} 份已自动切片，见待标注目录。")


# ================= arrange =================
def arrange_output(outf, raw, stats, P):
    """把 _raw 里的平铺结果排成最终目录：
    1 份 → 简单目录；2 份及以上 → 合集目录。"""
    raw_data = os.path.join(raw, "01_整理好的对话")

    def parse_name(name):
        """从成品名里取出 作品编号 和 干净标题：17.《超级城市计划…》(2) → (17, 超级城市计划…)"""
        import re as _re
        m = _re.match(r"^\s*(\d+)\s*[\.．、\-—]?\s*(.*)$", name)
        if m:
            num = int(m.group(1)); title = m.group(2)
        else:
            num = 0; title = name
        title = title.strip()
        if title.startswith("《") and "》" in title:
            title = title[1:title.index("》")]
        title = _re.sub(r"\s*\(\d+\)\s*$", "", title).strip()
        return num, title

    works = []
    for fn in sorted(os.listdir(raw_data)):
        if not fn.endswith(".json"):
            continue
        name = fn[:-5]
        items = json.load(open(os.path.join(raw_data, fn), encoding="utf-8"))
        num, title = parse_name(name)
        works.append((num, title, name, items))
    works.sort(key=lambda x: (x[0] if x[0] else 999, x[1]))

    def rd(p):
        if not os.path.exists(p):
            return []
        return rcsv(p)

    src_rows = rd(os.path.join(raw, "03_转译表.csv"))
    det_rows = rd(os.path.join(raw, "04_字段表.csv"))
    report = ""
    rp = os.path.join(raw, "02_治理报告.md")
    if os.path.exists(rp):
        report = io.open(rp, encoding="utf-8").read()

    def write(p, txt):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        io.open(p, "w", encoding="utf-8").write(txt)

    def slices_of(items):
        if len(items) <= 100:
            return None
        packs, pack = [], []
        blocks, cur, cf = [], [], None
        for it in items:
            f = it.get("原文件", "")
            if cur and f != cf:
                blocks.append(cur); cur = []
            cur.append(it); cf = f
        if cur:
            blocks.append(cur)
        for b in blocks:
            if len(b) > 100:
                if pack: packs.append(pack); pack = []
                for k in range(0, len(b), 100):
                    ch = b[k:k + 100]
                    if len(ch) == 100: packs.append(ch)
                    else: pack = ch
                continue
            if len(pack) + len(b) > 100:
                packs.append(pack); pack = []
            pack = pack + b
        if pack: packs.append(pack)
        return packs

    def put_doc(src_doc, dst_dir):
        if not src_doc or not os.path.exists(src_doc):
            return False
        os.makedirs(dst_dir, exist_ok=True)
        shutil.copy(src_doc, os.path.join(dst_dir, os.path.basename(src_doc)))
        return True

    doc_of = {}
    fins = CFG.get("final_dir") or ""
    for _num, _title, name, _items in works:
        for ext in (".docx", ".md", ".txt"):
            c = os.path.join(fins, name + ext)
            if os.path.exists(c):
                doc_of[name] = c
                break

    if len(works) == 1:
        num, title, name, items = works[0]
        tag = "作品%02d_%s" % (num, title) if num else title
        base = os.path.join(outf, "01_治理后数据")
        os.makedirs(os.path.join(base, "定稿"), exist_ok=True)
        json.dump(items, open(os.path.join(base, tag + "_完整创作过程.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        put_doc(doc_of.get(name), os.path.join(base, "定稿"))
        wcsv(os.path.join(outf, "03_转译表.csv"),
             [r for r in src_rows if r["成品"] == name + os.path.splitext(name)[1]] or src_rows)
        wcsv(os.path.join(outf, "04_字段表.csv"),
             [r for r in det_rows if r["成品"] == name + os.path.splitext(name)[1]] or det_rows)
        write(os.path.join(outf, "02_治理报告.md"), report)
        box = os.path.join(outf, "05_待标注")
        os.makedirs(box, exist_ok=True)
        packs = slices_of(items)
        if packs:
            # 超过 100 轮：完整版 + 切片版 两份都给
            json.dump(items, open(os.path.join(box, tag + "_待标注（完整版）.json"), "w",
                                  encoding="utf-8"), ensure_ascii=False, indent=1)
            sub = os.path.join(box, tag + "_待标注（已完成切片）")
            os.makedirs(sub, exist_ok=True)
            for k, part in enumerate(packs, 1):
                json.dump(part, open(os.path.join(sub, "段%d.json" % k), "w", encoding="utf-8"),
                          ensure_ascii=False, indent=1)
            flag = "完整版＋切片版（%d 片）" % len(packs)
        else:
            json.dump(items, open(os.path.join(box, tag + "_待标注（完整版无需切片）.json"), "w",
                                  encoding="utf-8"), ensure_ascii=False, indent=1)
            flag = "完整版无需切片"
        put_doc(doc_of.get(name), os.path.join(box, "定稿"))
        write(os.path.join(outf, "00_索引.md"), index_text([(tag, len(items), flag,
              items[0]["时间"], items[-1]["时间"])], single=True))
        return

    # ---------- 多份：合集目录 ----------
    write(os.path.join(outf, "1_索引与总报告", "01_治理报告_总.md"), report)
    idx = []
    for k, (num, title, name, items) in enumerate(works, 1):
        wno = num if num else k
        tag = "作品%02d_%s" % (wno, title)
        wdir = os.path.join(outf, "2_治理后数据", tag)
        os.makedirs(wdir, exist_ok=True)
        json.dump(items, open(os.path.join(wdir, tag + "_完整创作过程.json"), "w",
                              encoding="utf-8"), ensure_ascii=False, indent=1)
        put_doc(doc_of.get(name), os.path.join(wdir, "定稿"))
        wcsv(os.path.join(wdir, tag + "_转译表.csv"), [r for r in src_rows if r["成品"].startswith(name)])
        wcsv(os.path.join(wdir, tag + "_字段表.csv"), [r for r in det_rows if r["成品"].startswith(name)])
        st = next((s for s in stats if s["成品"].startswith(name)), None)
        little = ["# 治理报告 · %s\n" % tag, "| 项 | 值 |", "|---|---|"]
        if st:
            little += ["| 轮数 | %d |" % st["条数"], "| 起点 | %s |" % st["起点"],
                       "| 终点 | %s |" % st["终点"], "| 来自文件 | %d 个 |" % st["文件数"]]
        little.append("| 定稿 | 是 |")
        little += ["", "## 取的范围\n", "| 文号 | 起 | 止 |", "|---|---|---|"]
        for r in [x for x in rcsv(os.path.join(WORK, "归属判定.csv")) if x["成品"].startswith(name)]:
            little.append("| %s | 第%s轮 | 第%s轮 |" % (r["编号"], r["起"], r["止"]))
        little += ["", "全文说明见 `1_索引与总报告/01_治理报告_总.md`。"]
        write(os.path.join(wdir, tag + "_治理报告.md"), "\n".join(little))

        # 待标注
        box = os.path.join(outf, "4_待标注（适配人机协同创作过程数据语义标注工具 skills）",
                           tag + "_待标注")
        os.makedirs(box, exist_ok=True)
        packs = slices_of(items)
        if packs:
            # 超过 100 轮：完整版 + 切片版 两份都给
            json.dump(items, open(os.path.join(box, tag + "_待标注（完整版）.json"), "w",
                                  encoding="utf-8"), ensure_ascii=False, indent=1)
            sub = os.path.join(box, tag + "_待标注（已完成切片）")
            os.makedirs(sub, exist_ok=True)
            for q, part in enumerate(packs, 1):
                json.dump(part, open(os.path.join(sub, "W%02d-%d.json" % (wno, q)), "w",
                                     encoding="utf-8"), ensure_ascii=False, indent=1)
            flag = "完整版＋切片版（%d 片）" % len(packs)
        else:
            json.dump(items, open(os.path.join(box, tag + "_待标注（完整版无需切片）.json"),
                                  "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            flag = "完整版无需切片"
        put_doc(doc_of.get(name), os.path.join(box, "定稿"))
        idx.append((tag, len(items), flag, items[0]["时间"], items[-1]["时间"]))

    wcsv(os.path.join(outf, "3_字段转译总表", "01_转译表_总.csv"), src_rows)
    wcsv(os.path.join(outf, "3_字段转译总表", "02_字段表_总.csv"), det_rows)
    # ---------- 5_母本数据治理版 ----------
    base5 = os.path.join(outf, "5_母本数据治理版")
    raw5 = os.path.join(base5, "全量母本数据")
    os.makedirs(raw5, exist_ok=True)
    total = rcsv(os.path.join(WORK, "总表.csv"))
    agg = {}
    if os.path.exists(IDX):
        with open(IDX, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                a = agg.setdefault(r["文件"], {"字数": 0, "有思考": 0, "轮": 0})
                a["字数"] += len(r["作者"]) + len(r["AI思考"]) + len(r["AI"])
                if (r["AI思考"] or "").strip():
                    a["有思考"] += 1
                a["轮"] += 1
    m_rows, mf_rows = [], []
    for i0, r in enumerate(total, 1):
        xid = "X%d" % i0
        m_rows.append(dict(窗口编号=xid, 文件=r["文件"], 路径=r.get("路径", ""), 轮数=r["轮数"],
                           起时间=r.get("起点", ""), 止时间=r.get("终点", ""),
                           时间戳数=r["轮数"]))
        a = agg.get(r["文件"], {"字数": 0, "有思考": 0, "轮": 0})
        mf_rows.append(dict(窗口编号=xid, 文件=r["文件"], 轮数=r["轮数"], 字数=a["字数"],
                            有AI思考轮数=a["有思考"], 起时间=r.get("起点", ""), 止时间=r.get("终点", "")))
        src = os.path.join(CFG.get("chat_dir") or "", r.get("路径", ""))
        if os.path.exists(src):
            shutil.copy(src, os.path.join(raw5, "%s_%s" % (xid, r["文件"])))
    wcsv(os.path.join(base5, "6_母本_转译表_总.csv"), m_rows)
    wcsv(os.path.join(base5, "6_母本_字段表_总.csv"), mf_rows)
    mrep = ["# 母本数据治理报告\n",
            "原始聊天记录的全量母本，共 **%d 个会话窗口、%s 轮**。\n" % (
                len(m_rows), format(sum(int(x["轮数"]) for x in m_rows), ",")),
            "治理只做两步：按每个窗口「首轮开始时间」排序编号 X1–X%d；记录窗口与原文件的对应。**内容一个字没改。**\n" % len(m_rows),
            "## 目录\n", "```", "5_母本数据治理版/",
            "├── 全量母本数据/        X1_原文件名.json … X%d_原文件名.json" % len(m_rows),
            "├── 6_母本_转译表_总.csv  窗口编号 ↔ 原文件、轮数、起止",
            "├── 6_母本_字段表_总.csv  每个窗口的字数、有思考轮数、跨度",
            "└── 6_母本_治理报告.md", "```",
            "\n## 编号规则\n按每窗首轮起点时间从早到晚排序，最早的为 X1。\n",
            "## 说明\n- 母本只做窗口级编号与转移，不做作品归属（归属见 2–4 号）；\n- 本目录是副本，原始母库未做任何改动。"]
    write(os.path.join(base5, "6_母本_治理报告.md"), "\n".join(mrep))

    write(os.path.join(outf, "1_索引与总报告", "00_索引.md"), index_text(idx, single=False))


def index_text(rows, single):
    L = ["# 本次治理索引\n"]
    if single:
        name, n, flag, t0, t1 = rows[0]
        L += ["| 作品 | 轮数 | 起点 | 终点 | 是否切片 |", "|---|---|---|---|---|",
              "| %s | %d | %s | %s | %s |" % (name, n, t0[:19], t1[:19], flag)]
    else:
        L += ["| 作品 | 轮数 | 起点 | 终点 | 是否切片 |", "|---|---|---|---|---|"]
        for name, n, flag, t0, t1 in rows:
            L.append("| %s | %d | %s | %s | %s |" % (name, n, t0[:19], t1[:19], flag))
    L += ["", "## 产出清单", "", "| 目录／文件 | 装什么 |", "|---|---|"]
    if single:
        L += ["| 01_治理后数据/ | 完整创作过程 + 定稿 |",
              "| 02_治理报告.md | 起止、取舍、脱敏、合规、可证上限、核对，末尾附流程与参数 |",
              "| 03_转译表.csv | 每一轮 ↔ 原始文件第几轮 |",
              "| 04_字段表.csv | 每一轮的字数、时间、有无 AI 思考 |",
              "| 05_待标注/ | 完整版无需切片；超过 100 轮再给一份切片版 ＋ 定稿 |"]
    else:
        L += ["| 1_索引与总报告/ | 本索引 + 总报告 |",
              "| 2_治理后数据/ | 每件作品一个文件夹：完整过程、定稿、报告、转译表、字段表 |",
              "| 3_字段转译总表/ | 转译表、字段表合订 |",
              "| 4_待标注…/ | 每件作品：完整版（超过 100 轮再加切片版）＋ 定稿 |"]
    return "\n".join(L) + "\n"


# ================= split =================
def cmd_split():
    """保留入口，但不再单独切分：build 会按成品数量自动排版并自动切片。"""
    print("已经不需要单独切分了——build 会自动判断：不超过 100 轮不切，超过 100 轮自动切，")
    print("切好的放在待标注目录里（完整版同时保留）。直接跑 build 就行。")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    {
        "index": cmd_index, "locate": cmd_locate, "find": cmd_find, "show": cmd_show,
        "diff": cmd_diff, "build": cmd_build, "split": cmd_split,
    }.get(mode, lambda: die(
        "用法: run.py index|locate|find|show|diff|build|split"))()
