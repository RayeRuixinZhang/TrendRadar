# 当前数据来源（个人部署）

本文记录 `RayeRuixinZhang/TrendRadar` 当前实际启用的数据源，便于后续增删和故障排查。

## 热榜平台

热榜通过 NewsNow 聚合接口获取，当前启用：今日头条、华尔街见闻、澎湃新闻、
bilibili 热搜、财联社热门、凤凰网、微博、抖音。

已按个人需求移除：百度热搜、百度贴吧、知乎。华尔街见闻虽保留在独立展示配置中，
但当前 `display.regions.standalone: false`，因此仍只通过普通热榜区域按关键词筛选展示。

## 财经与国际新闻订阅

| ID | 来源 | 接入方式 | 关注范围 |
|---|---|---|---|
| `sohu-finance` | 搜狐财经 | 搜狐财经公开作者页适配器 | 中国公司、产业和资本市场 |
| `yahoo-finance` | Yahoo Finance | RSS | 全球市场与公司新闻 |
| `bbc-business` | BBC Business | 官方 RSS | 英国及全球商业、宏观经济 |
| `cna-business` | CNA Business | 官方 RSS | 亚洲商业、市场与全球经济 |
| `lemonde-world-economy` | Le Monde World Economy | 官方 RSS | 欧洲及世界经济 |
| `hacker-news` | Hacker News | RSS | 科技与创业 |

阮一峰的网络日志仍保留在配置中，但处于禁用状态。

## 搜狐财经接入说明

搜狐官方产经 RSS `https://rss.news.sohu.com/rss/business.xml` 虽可访问，
但最新记录停留在 2016 年。NewsNow 当前也没有搜狐数据源，因此本部署从
搜狐财经公开作者页读取结构化的标题、原文链接、摘要和发布时间，不抓取或保存正文与图片。
该页面结构如果发生变化，单源会报告失败，其余来源仍可继续运行。

## 筛选和展示注意事项

- RSS 和搜狐财经条目仍受 `config/frequency_words.txt` 关键词筛选与 1 天新鲜度限制。
- 英文 RSS 标题会进入现有翻译流程；AI 分析当前设置为不纳入 RSS。
- 来源被抓取成功不等于每条都会进入邮件，只有匹配关键词的内容才会推送。
- RSS 使用应遵守各来源的使用条款；本部署仅保存标题、摘要、时间和原文链接。
