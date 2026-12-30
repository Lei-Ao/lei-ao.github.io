# LA 的小站

[lei-ao.github.io](https://lei-ao.github.io/) 的静态站点源码，包含个人首页、[博客](https://lei-ao.github.io/#blog)与 Arena Agent 脱敏用量统计页。

## 博客同步

GitHub Actions 每小时第 17 分钟检查一次 [lei_LA 的 CSDN 订阅源](https://blog.csdn.net/lei_LA/rss/list)，按发布时间倒序显示最新 3 篇博文。只有列表变化时才会自动提交首页并请求 GitHub Pages 重新发布。读取失败时保留上次的列表。

在 [同步 CSDN 博客](https://github.com/Lei-Ao/lei-ao.github.io/actions/workflows/sync-csdn.yml) 中选择 **Run workflow** 可立即同步并重新发布。若 GitHub 因仓库长期无活动暂停定时任务，可在此页面重新启用。

本地可用 Python 3.10 或以上版本执行 `python3 .github/scripts/sync_csdn.py`。脚本只替换 `index.html` 中 `<!-- csdn:start -->` 与 `<!-- csdn:end -->` 之间的列表项。
