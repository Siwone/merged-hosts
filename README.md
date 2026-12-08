# Merged Hosts

自动合并多个常用 hosts 配置源，输出统一 hosts 文件，供 [SwitchHosts](https://github.com/oldj/SwitchHosts) 导入使用。

## 包含源

| 源 | 类型 | 说明 |
|---|---|---|
| [GitHub520](https://github.com/521xueweihan/GitHub520) | 加速 | GitHub 全域名加速 |
| [CheckTMDB](https://github.com/cnwikee/CheckTMDB) | 加速 | TMDB 影视数据库加速 |
| [AdAway](https://adaway.org/hosts.txt) | 屏蔽 | 广告域名屏蔽 |
| [Yoyo](https://pgl.yoyo.org/adservers/) | 屏蔽 | 广告与跟踪器屏蔽 |
| [StevenBlack](https://github.com/StevenBlack/hosts) | 屏蔽 | 综合去广告+隐私保护 |

## 合并规则

- 加速源（GitHub520、CheckTMDB）条目优先于屏蔽源
- 同一域名若同时出现在加速源和屏蔽源中，保留加速 IP（访问优先于屏蔽）
- 屏蔽源之间重复的域名只保留一条

## 使用方法

### SwitchHosts 导入

1. 打开 SwitchHosts → 点击 **"+"** 新建配置
2. 类型选 **远程（Remote）**
3. URL 填写：

```
https://raw.githubusercontent.com/{你的用户名}/merged-hosts/main/merged_hosts
```

4. 自动刷新设为 **6 小时**
5. 保存后启用

### 注意

- 如果 GitHub 本身不通，需先添加 [GitHub520](https://raw.hellogithub.com/hosts) 源
- 加速源和屏蔽源已自动处理冲突，无需手动干预

## 自动更新

通过 GitHub Actions 每天自动运行合并脚本，更新 `merged_hosts` 文件。

手动触发：Actions → Update Merged Hosts → Run workflow
