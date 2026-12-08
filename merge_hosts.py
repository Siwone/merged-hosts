#!/usr/bin/env python3
"""
hosts 配置源合并脚本

从多个远程 hosts 源并发抓取内容，解析、去重、合并后输出统一 hosts 文件。
合并规则：
  - 加速源（GitHub520、CheckTMDB）的条目优先于屏蔽源（AdAway、Yoyo、StevenBlack）
  - 同一域名若同时出现在加速源和屏蔽源中，保留加速 IP（我们要访问它而不是屏蔽它）
  - 屏蔽源之间重复的域名只保留一条
"""

import re
import sys
import json
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# ── 配置 ──────────────────────────────────────────────
SOURCES = [
    {
        "name": "GitHub520",
        "url": "https://raw.hellogithub.com/hosts",
        "type": "accel",   # 加速源
    },
    {
        "name": "CheckTMDB (IPv4)",
        "url": "https://raw.githubusercontent.com/cnwikee/CheckTMDB/refs/heads/main/Tmdb_host_ipv4",
        "type": "accel",
    },
    {
        "name": "AdAway",
        "url": "https://adaway.org/hosts.txt",
        "type": "block",   # 屏蔽源
    },
    {
        "name": "Yoyo",
        "url": "https://pgl.yoyo.org/adservers/serverlist.php?hostformat=hosts&showintro=0&mimetype=plaintext",
        "type": "block",
    },
    {
        "name": "StevenBlack",
        "url": "https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts",
        "type": "block",
    },
]

# 输出文件名
OUTPUT_FILE = "merged_hosts"

# 请求超时（秒）
TIMEOUT = 15

# 最大并发数
MAX_WORKERS = 5

# ── 工具函数 ──────────────────────────────────────────

# 匹配 hosts 行：IP 域名（支持多空格/制表符）
HOST_LINE_RE = re.compile(r"^\s*(\d{1,3}(?:\.\d{1,3}){3})\s+(\S+)(?:\s+#.*)?$")
# 匹配 IPv6 行（简化匹配，跳过复杂写法）
HOST_LINE_RE_V6 = re.compile(r"^\s*([0-9a-fA-F:]+:+[0-9a-fA-F:]+)\s+(\S+)(?:\s+#.*)?$")


def fetch_url(url: str) -> str:
    """抓取远程 URL 内容"""
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (merged-hosts-bot)"})
    try:
        with urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except (URLError, HTTPError, TimeoutError) as e:
        print(f"  [ERROR] {url}: {e}", file=sys.stderr)
        return ""


def parse_hosts(text: str) -> dict:
    """解析 hosts 文本，返回 {域名: IP} 字典"""
    entries = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # 跳过无效行
        m = HOST_LINE_RE.match(line)
        if m:
            ip, domain = m.group(1), m.group(2).lower()
            if domain in ("localhost", "ip6-localhost", "ip6-loopback", "broadcasthost"):
                continue
            entries[domain] = ip
            continue
        # IPv6 行（简单匹配）
        m = HOST_LINE_RE_V6.match(line)
        if m:
            ip, domain = m.group(1), m.group(2).lower()
            if domain in ("localhost", "ip6-localhost", "ip6-loopback", "broadcasthost"):
                continue
            entries[domain] = ip
    return entries


def fetch_and_parse(src: dict) -> tuple:
    """抓取并解析单个源，返回 (src, entries_dict)"""
    name = src["name"]
    url = src["url"]
    print(f"  抓取 {name}...")
    text = fetch_url(url)
    if not text:
        print(f"  [WARN] {name} 抓取为空，跳过")
        return src, {}
    entries = parse_hosts(text)
    print(f"  {name}: {len(entries)} 条有效记录")
    return src, entries


def merge_sources(sources: list) -> dict:
    """
    并发抓取并合并多源 hosts。
    返回 {域名: IP} 字典。
    规则：加速源覆盖屏蔽源；屏蔽源之间去重。
    """
    accel_entries = {}   # 加速域名 -> IP
    block_entries = {}   # 屏蔽域名 -> IP

    # 并发抓取所有源
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(fetch_and_parse, src): src for src in sources}
        for future in as_completed(futures):
            src, entries = future.result()
            stype = src["type"]
            if stype == "accel":
                for d, ip in entries.items():
                    accel_entries[d] = ip
            else:
                for d, ip in entries.items():
                    block_entries[d] = ip

    # 合并：加速源优先
    merged = {}
    # 先放屏蔽源
    for d, ip in block_entries.items():
        merged[d] = ip
    # 再覆盖加速源（加速 IP 优先）
    for d, ip in accel_entries.items():
        merged[d] = ip

    return merged


def format_output(merged: dict, sources: list) -> str:
    """格式化输出 hosts 文件内容"""
    now = datetime.now(timezone.utc).astimezone()
    lines = []
    lines.append("# ============================================================")
    lines.append(f"# 合并 Hosts 文件")
    lines.append(f"# 生成时间: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    lines.append(f"# 生成方式: merge_hosts.py (GitHub Actions)")
    lines.append(f"# 源:")
    for s in sources:
        lines.append(f"#   - [{s['type']}] {s['name']}: {s['url']}")
    lines.append("# 规则: 加速源条目优先于屏蔽源；同域名冲突时保留加速 IP")
    lines.append("# ============================================================")
    lines.append("")

    # 按域名排序输出
    for domain in sorted(merged.keys()):
        lines.append(f"{merged[domain]}  {domain}")

    lines.append("")
    lines.append(f"# 共 {len(merged)} 条记录")
    lines.append("# ============================================================")
    return "\n".join(lines)


def main():
    print("=" * 50)
    print("Hosts 合并脚本启动")
    print("=" * 50)

    merged = merge_sources(SOURCES)

    # 统计加速/屏蔽域名数
    accel_domains = set()
    block_domains = set()
    for src in SOURCES:
        # 重新统计（不需要重新抓取，从 merged 中无法直接区分）
        # 简化：直接输出总数
        pass

    print(f"\n合并完成: {len(merged)} 条唯一域名记录")

    output = format_output(merged, SOURCES)

    # 写文件
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(output)
    print(f"输出文件已写入: {OUTPUT_FILE}")

    # 统计信息输出到 stdout（供 GitHub Actions 使用）
    stats = {
        "total": len(merged),
        "sources": len(SOURCES),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
