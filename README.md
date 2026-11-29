# Seller Radar 卖家雷达

参考 AIHOT 思路的独立静态信息聚合工具。部署：Settings → Pages → Build and deployment → Source → GitHub Actions，然后在 Actions 中手动执行 Collect and publish Seller Radar。定时运行 UTC 00:17（北京时间08:17，GitHub Actions 可能延迟）。首次运行需检查 Actions 日志及 Pages 发布结果。

- index.html：搜索、筛选、主题、简报、收藏及本机导入导出。
- data.json：共享公开历史样本及采集状态。
- sources.json：11 个信源配置。
- collect.py：仅启用的公开 RSS 定时更新，记录访问错误与新增数。核心论坛默认人工或授权导入，尚未接通自动采集。
- 手动导入与收藏仅保存在浏览器，不上传；公共仓库及网站不可存放内部数据。
- 采集目标不等于实际样本量；样本不代表行业整体。

## V0.3 信源接入
- 启用 Shopify Changelog、Shopify Developer Changelog 和 Shopify Community 候选 RSS，最大 16 MiB，最多最近 7 天的 100 条/源。仅保存标题、链接和日期；社区标题不是核实的卖家原声。未知日期不作为新记录。
- 核心论坛自动采集需许可：Amazon BSA https://sellercentral.amazon.com/help/hub/reference/external/G1791 ，知无不言 https://www.wearesellers.com/page/terms ，Reddit https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy 。不尝试绕过限制。当前未获授权，不请求 Reddit 数据 API。
- 每日 ChatGPT 日报可整理为 JSON 数组，在网页「导入 JSON」导入至本机浏览器；示例结构见 import-example.json。仅导入有权使用的材料；不得将内部数据、个人信息或未经许可的原文上传公开仓库。当前未实现从 ChatGPT 到 GitHub 的自动同步。
- Actions 每次执行单元测试，信源管理显示实际新增与失败原因。RSS 候选连接仍需查看云端运行结果。
