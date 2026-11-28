# Seller Radar 卖家雷达

参考 AIHOT 思路的独立静态信息聚合工具。部署：Settings → Pages → Build and deployment → Source → GitHub Actions，然后在 Actions 中手动执行 Collect and publish Seller Radar。定时运行 UTC 00:17（北京时间08:17，GitHub Actions 可能延迟）。首次运行需检查 Actions 日志及 Pages 发布结果。

- index.html：搜索、筛选、主题、简报、收藏及本机导入导出。
- data.json：共享公开历史样本及采集状态。
- sources.json：11 个信源配置。
- collect.py：仅启用的公开 RSS 定时更新，记录访问错误与新增数。核心论坛默认人工或授权导入，尚未接通自动采集。
- 手动导入与收藏仅保存在浏览器，不上传；公共仓库及网站不可存放内部数据。
- 采集目标不等于实际样本量；样本不代表行业整体。
