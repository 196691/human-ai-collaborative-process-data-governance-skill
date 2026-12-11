# -*- coding: utf-8 -*-
"""lib_common.py —— 纯净读库层（所有脚本共用）
铁律：
  1) 一律 utf-8 读取，读不了再回退 utf-8-sig / gbk
  2) 只读母库，绝不改名/移动/写入原始目录
  3) 窗口 ID 与文件名无关：用「序号 + 文件名 stem + chatGroupId」，不解析数字前缀
"""
import os, json, re, hashlib, glob

# ---------- 编码安全的读 JSON ----------
def load_json(path):
    for enc in ("utf-8", "utf-8-sig", "gbk", "latin-1"):
        try:
            with open(path, "r", encoding=enc) as f:
                return json.load(f)
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        except Exception:
            break
    raise RuntimeError(f"无法解析: {path}")

def ts_str(v):
    """把各种时间戳统一成 'YYYY-MM-DD HH:MM:SS'。
    支持: 字符串 / epoch 秒 / epoch 毫秒"""
    if v is None or v == "":
        return ""
    if isinstance(v, str):
        return v[:19]
    try:
        n = float(v)
    except Exception:
        return str(v)
    if n > 1e11:      # 毫秒
        n = n / 1000.0
    try:
        from datetime import datetime
        return datetime.fromtimestamp(n).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(v)
# ---------- 消息归一化 ----------
def msg_parts(m):
    """返回 (role, text, thinking)"""
    role = (m.get("role") or "").lower()
    texts, thinks = [], []
    for c in (m.get("contents") or []):
        if not isinstance(c, dict):
            continue
        t = (c.get("type") or "").lower()
        v = c.get("content") or ""
        if t == "text":
            texts.append(v)
        elif t in ("thinking", "reasoning", "thought"):
            thinks.append(v)
    return role, "".join(texts), "".join(thinks)

def norm(s):
    """归一化：去 Markdown 标记与空白（指纹比对前必须调用）"""
    if not s:
        return ""
    s = re.sub(r"[#*>`\-—·|]+", "", s)
    return re.sub(r"\s+", "", s)

def fingerprints(s, n=25, step=1):
    if not s or len(s) < n:
        return set()
    return set(s[i:i + n] for i in range(0, len(s) - n + 1, step))

# ---------- 定稿文本抽取（docx 无 python-docx 时降级） ----------
def draft_text(path):
    low = path.lower()
    if low.endswith(".docx"):
        try:
            from docx import Document
            parts = [p.text for p in Document(path).paragraphs]
            for tb in Document(path).tables:
                for row in tb.rows:
                    for cell in row.cells:
                        parts.append(cell.text)
            return "\n".join(parts)
        except Exception:
            # 降级：直接从 docx 的 XML 里抽文本
            import zipfile
            try:
                with zipfile.ZipFile(path) as z:
                    xml = z.read("word/document.xml").decode("utf-8", "ignore")
                xml = re.sub(r"</w:p>", "\n", xml)
                return re.sub(r"<[^>]+>", "", xml)
            except Exception as e:
                raise RuntimeError(f"docx 抽取失败 {os.path.basename(path)}: {e}")
    for enc in ("utf-8", "utf-8-sig", "gbk"):
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"定稿无法读取: {path}")

# ---------- 轮次化（1 轮 = 1 组人类 + 紧随 1 组 AI） ----------
def to_rounds(messages):
    """返回 (rounds, no_reply_msgs, role_other)
    rounds: [{round, user_text, ai_text, ai_thinking, t_start, t_end, user_msgs, ai_msgs, triple}]"""
    groups = []
    for m in messages:
        role, txt, thk = msg_parts(m)
        if role not in ("user", "assistant"):
            groups.append([role, txt, thk, 1, ts_str(m.get("created_at"))])
            continue
        if groups and groups[-1][0] == role:
            groups[-1][1] += txt
            groups[-1][2] += thk
            groups[-1][3] += 1
            if not groups[-1][4]:
                groups[-1][4] = m.get("created_at", "")
        else:
            groups.append([role, txt, thk, 1, ts_str(m.get("created_at"))])
    rounds, no_reply, role_other = [], 0, set()
    i = 0
    r = 0
    while i < len(groups):
        g = groups[i]
        if g[0] != "user":
            if g[0] not in ("user", "assistant"):
                role_other.add(g[0])
            i += 1
            continue
        if i + 1 < len(groups) and groups[i + 1][0] == "assistant":
            a = groups[i + 1]
            r += 1
            rounds.append(dict(round=r, user_text=g[1], ai_text=a[1], ai_thinking=a[2],
                               t_start=g[4], t_end=a[4], user_msgs=g[3], ai_msgs=a[3],
                               triple=bool(a[2])))
            i += 2
        else:
            no_reply += g[3]
            i += 1
    return rounds, no_reply, role_other

# ---------- 遍历母库，建总库（只读） ----------
def iter_raw_files(raw_dir):
    """递归列出全部 json，但跳过明显的备份/重复目录（可配置）"""
    skip_dir_kw = ("_原始备份", "__pycache__")
    out = []
    for root, dirs, files in os.walk(raw_dir):
        dirs[:] = [d for d in dirs if not any(k in d for k in skip_dir_kw)]
        for fn in files:
            if fn.lower().endswith(".json"):
                out.append(os.path.join(root, fn))
    return sorted(out)

def build_source_index(raw_dir):
    """总库表：一行一窗口。编号按起止时间排序后 W001.. 自编，不改文件名。"""
    rows = []
    for fp in iter_raw_files(raw_dir):
        try:
            d = load_json(fp)
        except Exception as e:
            rows.append(dict(来源文件=os.path.basename(fp), chatGroupId="", 消息数=0,
                             轮数=0, 起点="", 终点="", 错误=str(e)[:80]))
            continue
        msgs = d if isinstance(d, list) else d.get("messages", d)
        if not isinstance(msgs, list):
            msgs = []
        rds, no_reply, role_other = to_rounds(msgs)
        cgid = ""
        for m in msgs[:3]:
            if isinstance(m, dict) and m.get("chatGroupId"):
                cgid = m["chatGroupId"]; break
        times = [ts_str(m.get("created_at")) for m in msgs if isinstance(m, dict) and m.get("created_at")]
        rows.append(dict(来源文件=os.path.basename(fp),
                         相对路径=os.path.relpath(fp, raw_dir),
                         chatGroupId=cgid,
                         消息数=len(msgs), 轮数=len(rds),
                         无回复条数=no_reply,
                         三元组轮数=sum(1 for r in rds if r["triple"]),
                         起点=min(times) if times else "",
                         终点=max(times) if times else ""))
    rows.sort(key=lambda x: (str(x.get("起点") or "9999"), str(x.get("来源文件") or "")))
    for i, r in enumerate(rows, 1):
        r["总库编号"] = "W%03d" % i
    return rows

def md5_of(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()
