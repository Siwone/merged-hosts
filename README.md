<div align="center">

# 🔀 Merged Hosts

**自动合并多个常用 hosts 配置源，每日定时更新**

[![Update Status](https://img.shields.io/github/actions/workflow/status/Siwone/merged-hosts/update.yml?branch=main&label=Actions)](https://github.com/Siwone/merged-hosts/actions)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Records](https://img.shields.io/badge/hosts记录-80%2B%20k-orange)](merged_hosts)

</div>

---

## 📋 简介

本项目通过 GitHub Actions 每天自动抓取以下 5 个 hosts 源，解析、去重、合并后输出统一的 `merged_hosts` 文件，供 [SwitchHosts](https://github.com/oldj/SwitchHosts) 等工具直接导入使用。

### 合并规则

| 规则 | 说明 |
|:-----|:-----|
| 加速优先 | 加速源（GitHub520、CheckTMDB）条目覆盖屏蔽源 |
| 去重 | 屏蔽源之间重复的域名只保留一条 |
| 冲突保留 | 同域名同时出现在加速源和屏蔽源时，保留加速 IP |

---

## 📦 包含源

<div align="center">

| 源 | 类型 | 仓库 | Stars | 用途 |
|:--:|:--:|:--|:--:|:--|
| 🟢 GitHub520 | 加速 | [521xueweihan/GitHub520](https://github.com/521xueweihan/GitHub520) | 30.4k | GitHub 全域名加速 |
| 🟢 CheckTMDB | 加速 | [cnwikee/CheckTMDB](https://github.com/cnwikee/CheckTMDB) | 650 | TMDB 影视数据库加速 |
| 🔴 AdAway | 屏蔽 | [AdAway/hosts.txt](https://adaway.org/hosts.txt) | — | 广告域名屏蔽 |
| 🔴 Yoyo | 屏蔽 | [pgl.yoyo.org](https://pgl.yoyo.org/adservers/) | — | 广告与跟踪器屏蔽 |
| 🔴 StevenBlack | 屏蔽 | [StevenBlack/hosts](https://github.com/StevenBlack/hosts) | 30k+ | 综合去广告+隐私保护 |

</div>

> ⚠️ **本仓库为独立项目**，非上述任何仓库的 fork。合并脚本由本项目原创编写，仅引用了上述源的 hosts 数据。

---

## 🚀 使用方法

### SwitchHosts 导入

1. 打开 SwitchHosts → 点击左侧 **"+"**
2. 类型选择 **远程（Remote）**
3. URL 填写：

```
https://raw.githubusercontent.com/Siwone/merged-hosts/main/merged_hosts
```

4. 自动刷新设为 **6 小时**
5. 保存并启用

### ⚠️ 注意事项

- 如果 GitHub 本身不通，需先添加 [GitHub520](https://raw.hellogithub.com/hosts) 源才能获取本合并文件
- 加速源和屏蔽源已自动处理冲突，无需手动干预

---

## 📅 更新记录

<div align="center">

| # | 触发方式 | 更新时间 (UTC) | 状态 | 耗时 |
|:--:|:--------:|:--------------|:----:|:----:|
| #4 | 定时 | 2026-12-09 14:17 | ✅ 成功 | 11s |
| #3 | 手动 | 2026-12-08 09:58 | ✅ 成功 | 11s |
| #2 | 手动 | 2026-12-08 09:55 | ❌ 失败 | 11s |
| #1 | 手动 | 2026-12-08 09:47 | 🚫 取消 | 6m 43s |

</div>

> 定时任务：每天凌晨 2:00 UTC（国内约 10:00）自动运行  
> 手动触发：Actions → Update Merged Hosts → Run workflow

---

## 📊 统计

| 指标 | 数值 |
|:-----|:-----|
| 合并记录总数 | ~80,735 条 |
| 加速源域名 | ~100+ 条 |
| 屏蔽源域名 | ~80,600+ 条 |
| 运行耗时 | ~11 秒 |

---

## 🛠️ 技术栈

- **语言**：Python 3.12
- **CI/CD**：GitHub Actions
- **并发下载**：ThreadPoolExecutor（5 并发，15s 超时）
- **输出格式**：标准 hosts 文件

---

## 📄 许可证

MIT License

---

<div align="center">

**本项目数据来源于以下开源项目，感谢它们的维护与分享：**

[![GitHub520](https://img.shields.io/badge/GitHub520-30.4k%20stars-24292e)](https://github.com/521xueweihan/GitHub520)
[![CheckTMDB](https://img.shields.io/badge/CheckTMDB-650%20stars-00b894)](https://github.com/cnwikee/CheckTMDB)
[![AdAway](https://img.shields.io/badge/AdAway-adblock-red)](https://adaway.org/hosts.txt)
[![Yoyo](https://img.shields.io/badge/Yoyo-adblock-orange)](https://pgl.yoyo.org/adservers/)
[![StevenBlack](https://img.shields.io/badge/StevenBlack-30k%2B%20stars-6c5ce7)](https://github.com/StevenBlack/hosts)

</div>
