# TrendRadar｜个人热点与财经资讯雷达

这是 [`sansan0/TrendRadar`](https://github.com/sansan0/TrendRadar) 的个人部署版本，当前由 GitHub Actions 每天抓取中文热榜、财经和国际商业资讯，按关键词筛选后生成 HTML 报告并发送邮件。

本 README 以仓库中的实际代码和配置为准，不代表上游项目的全部能力。当前版本为 **6.10.0**。

## 当前部署状态

| 项目 | 当前实际设置 |
|---|---|
| 自动运行 | 每天北京时间 **05:33** 主触发，**06:17、07:11** 备用触发 |
| 手动运行 | 支持 `workflow_dispatch` |
| 报告模式 | `current`，展示当前榜单 |
| 筛选方式 | `keyword`，使用 `config/frequency_words.txt` |
| 热榜来源 | 8 个，全部启用 |
| RSS/财经来源 | 6 个，全部启用 |
| RSS 新鲜度 | 只推送最近 1 天内容；旧记录仍保存到数据库 |
| 报告输出 | SQLite + HTML；TXT 关闭 |
| 通知方式 | 邮件已接入；代码也支持其他通知渠道 |
| 远程存储 | Cloudflare R2 已通过 S3 兼容接口接入 |
| 重复通知保护 | 当天首次成功发送后写入 R2 状态锁，备用触发不重复通知 |
| AI 分析 | 配置开关已开启，但只有设置 `AI_API_KEY` 后才会实际运行 |
| AI 翻译 | RSS 标题翻译开关已开启，同样依赖 `AI_API_KEY` |
| Cloudflare Pages | 可选；只有配置 3 个 Pages Secrets 才部署 |
| 七天签到限制 | **已移除**，没有 Check In 工作流和七天停用限制 |

最近一次完整验证运行：

- 8 个热榜来源全部成功；
- 6 个 RSS/财经来源全部成功，共抓取 172 条；
- 关键词筛选后推送 50 条；
- R2 数据上传验证成功；
- 邮件发送成功。

[查看验证运行 #30992370138](https://github.com/RayeRuixinZhang/TrendRadar/actions/runs/30992370138)

## 工作流程

```mermaid
flowchart LR
    A["中文热榜 / NewsNow"] --> C["抓取与链接校验"]
    B["财经及国际 RSS / 搜狐适配器"] --> C
    C --> D["关键词筛选与去重"]
    D --> E["SQLite 数据库"]
    D --> F["HTML 报告"]
    D --> G["可选 AI 分析与翻译"]
    E --> H["Cloudflare R2"]
    F --> I["邮件"]
    F --> J["可选 Cloudflare Pages"]
```

程序在单个来源失败时会记录错误并继续处理其他来源。RSS 抓取成功不等于一定出现在邮件中：条目还要通过时间和关键词筛选。三个定时触发共享 R2 中当天的投递记录；后续触发仍抓取并持久化数据，但会跳过重复的报告分析、AI、翻译和通知。

## 当前数据来源

### 1. 中文热榜

热榜通过 [NewsNow](https://github.com/ourongxing/newsnow) 聚合接口获取，并对返回链接执行 HTTPS 和预期域名校验。

| ID | 显示名称 | 域名校验 |
|---|---|---|
| `toutiao` | 今日头条 | `toutiao.com` |
| `wallstreetcn-hot` | 华尔街见闻 | `wallstreetcn.com` |
| `thepaper` | 澎湃新闻 | `thepaper.cn` |
| `bilibili-hot-search` | Bilibili 热搜 | `bilibili.com` |
| `cls-hot` | 财联社热门 | `cls.cn` |
| `ifeng` | 凤凰网 | `ifeng.com` |
| `weibo` | 微博 | `weibo.com` |
| `douyin` | 抖音 | `douyin.com` |

已从个人配置移除：百度热搜 `baidu`、百度贴吧 `tieba`、知乎 `zhihu`。

### 2. 财经、商业与科技资讯

| ID | 来源 | 接入方式 | 主要覆盖 |
|---|---|---|---|
| `hacker-news` | Hacker News | RSS | 科技与创业 |
| `yahoo-finance` | Yahoo Finance | RSS | 全球市场与公司新闻 |
| `sohu-finance` | 搜狐财经 | 公开页面结构化数据适配器 | 中国公司、产业和资本市场 |
| `bbc-business` | BBC Business | 官方 RSS | 英国及全球商业、宏观经济 |
| `cna-business` | CNA Business | 官方 RSS | 亚洲商业、市场与全球经济 |
| `lemonde-world-economy` | Le Monde World Economy | 官方 RSS | 欧洲及世界经济 |

`ruanyifeng` 仍保留为配置示例，但当前为禁用状态。

搜狐财经的官方产经 RSS 最新内容停留在 2016 年，因此本仓库新增了 `sohu_media` 适配器，从搜狐财经公开作者页读取结构化的标题、摘要、发布时间和原文链接，不抓取或保存正文和图片。页面结构发生变化时，该来源可能需要更新适配器。

完整说明见 [`docs/CURRENT_SOURCES.md`](docs/CURRENT_SOURCES.md)。

## 当前筛选与报告规则

实际设置位于 [`config/config.yaml`](config/config.yaml)：

- 报告模式：`current`；
- 分组方式：按关键词分组；
- 筛选方式：`keyword`，当前不使用 AI 做第一层筛选；
- 关键词文件：[`config/frequency_words.txt`](config/frequency_words.txt)；
- RSS 最大文章年龄：1 天；
- 展示区域：热榜、RSS、AI 分析；
- “新增内容”和“独立展示区”当前关闭；
- `wallstreetcn-hot` 已写入独立展示配置，但因为独立展示区关闭，目前不会以独立板块出现；
- AI 分析最多输入 150 条热榜新闻，当前 `include_rss: false`，所以 RSS 不进入 AI 总结；
- RSS 标题翻译已开启，目标语言为中文，但必须提供 AI Key。

关键词支持普通词、正则表达式、必须词、排除词、组别名和数量限制。例如：

```text
[人工智能]
/DeepSeek|OpenAI|ChatGPT|Claude/i
!招聘
@10
```

修改关注范围时，优先编辑 `config/frequency_words.txt`，不要把个人密钥写入配置文件。

## GitHub Actions 部署

### 1. 工作流

主工作流为 [`.github/workflows/crawler.yml`](.github/workflows/crawler.yml)：

```yaml
on:
  schedule:
    - cron: "33 21 * * *"
    - cron: "17 22 * * *"
    - cron: "11 23 * * *"
  workflow_dispatch:
```

GitHub Actions 的 cron 使用 UTC，三个触发分别对应北京时间 05:33、06:17 和 07:11。备用时间用于应对 GitHub 定时事件延迟或被丢弃；`concurrency.cancel-in-progress: false` 保证备用任务不会取消正在执行的主任务。

#### 每日 R2 投递锁

`notification.daily_dedup.enabled: true` 时，通知发送成功后会向当天 SQLite 的 `period_executions` 表写入 `daily_notification/push` 记录。GitHub Actions 使用远程存储，因此该记录随 `news/YYYY-MM-DD.db` 上传到 R2。

同一天的后续触发会先完成热榜和 RSS 采集及 R2 保存，再检查投递记录：

- 已成功发送：跳过报告分析、AI、翻译和通知；
- 尚未发送：正常生成报告并尝试通知；
- 所有通知渠道均失败：不写锁，后续备用触发继续重试；
- 通知成功但 R2 锁写入失败：日志明确警告，后续触发存在重复风险。

手动运行方法：

1. 打开仓库的 **Actions**；
2. 选择 **Get Hot News**；
3. 点击 **Run workflow → Run workflow**。

### 2. 邮件 Secrets

进入 **Settings → Secrets and variables → Actions**，至少配置：

| Secret | 用途 |
|---|---|
| `EMAIL_FROM` | 发件邮箱 |
| `EMAIL_PASSWORD` | SMTP 授权码，不是网页登录密码 |
| `EMAIL_TO` | 收件邮箱；多个地址用英文逗号分隔 |
| `EMAIL_SMTP_SERVER` | 可选；留空时尝试自动识别 |
| `EMAIL_SMTP_PORT` | 可选；留空时尝试自动识别 |

### 3. Cloudflare R2 Secrets

当前存储后端是 `auto`：GitHub Actions 中配置完整 S3 参数时使用远程存储，否则退回本地存储。

| Secret | 用途 |
|---|---|
| `S3_BUCKET_NAME` | R2 Bucket 名称 |
| `S3_ACCESS_KEY_ID` | R2 API Token 的 Access Key ID |
| `S3_SECRET_ACCESS_KEY` | R2 API Token 的 Secret Access Key |
| `S3_ENDPOINT_URL` | `https://<ACCOUNT_ID>.r2.cloudflarestorage.com` |
| `S3_REGION` | 可选；R2 通常可留空或填写 `auto` |

R2 中主要保存：

```text
news/YYYY-MM-DD.db
rss/YYYY-MM-DD.db
```

SQLite 是主存储格式。每日投递状态位于当天 `news` 数据库的 `period_executions` 表中，不需要新增 Secret 或单独的 R2 对象。远程存储失败会直接影响跨次运行的历史连续性和通知去重，应优先检查 Endpoint、Bucket 名称和 Token 权限。

### 4. AI Secrets（可选）

AI 分析、AI 翻译和 AI 筛选共用同一模型配置：

| Secret | 用途 |
|---|---|
| `AI_API_KEY` | 模型服务商 API Key |
| `AI_MODEL` | LiteLLM 格式的模型名；留空则使用配置文件默认值 |
| `AI_API_BASE` | 可选，自定义兼容接口地址 |
| `AI_ANALYSIS_ENABLED` | 可选，用 `true`/`false` 覆盖分析开关 |

没有 `AI_API_KEY` 时，抓取、关键词筛选、R2 存储和邮件仍会继续，只跳过 AI 分析与翻译。

### 5. Cloudflare Pages Secrets（可选）

如果需要把生成的 `index.html` 发布为网页，再配置：

| Secret | 用途 |
|---|---|
| `CLOUDFLARE_API_TOKEN` | 具有 Cloudflare Pages 编辑权限的 Token |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare Account ID |
| `CLOUDFLARE_PROJECT_NAME` | 已创建的 Pages 项目名称 |

三个值必须同时存在；缺少任意一个时，Pages 步骤会自动跳过，不影响邮件和 R2。

### 6. 其他可选通知渠道

代码还支持飞书、钉钉、企业微信、Telegram、ntfy、Bark、Slack 和通用 Webhook。对应变量可直接从 `crawler.yml` 与 `config/config.yaml` 查看。本个人部署当前主要使用邮件。

## 本地运行

要求：Python 3.12+、[uv](https://docs.astral.sh/uv/)。

```powershell
git clone https://github.com/RayeRuixinZhang/TrendRadar.git
cd TrendRadar
uv sync --frozen --no-dev
uv run python -m trendradar --doctor
uv run python -m trendradar --test-notification
uv run python -m trendradar
```

可用命令：

| 命令 | 作用 |
|---|---|
| `python -m trendradar` | 执行一次完整抓取与推送 |
| `python -m trendradar --doctor` | 检查配置、存储、AI 和通知渠道 |
| `python -m trendradar --test-notification` | 发送测试通知，不执行完整抓取 |
| `python -m trendradar --show-schedule` | 显示调度状态 |

当前 `schedule.enabled: false`。也就是说，程序内部时间线调度未启用，实际执行频率由 GitHub Actions 的三个每日 cron 控制；R2 投递锁保证每天最多成功通知一次。

## 主要文件

```text
TrendRadar/
├─ .github/workflows/crawler.yml   # 每日抓取、邮件、R2、可选 Pages
├─ config/config.yaml              # 当前中文主配置
├─ config/config.en.yaml           # 英文配置副本
├─ config/frequency_words.txt      # 关键词与过滤规则
├─ config/timeline.yaml            # 可选内部时间线调度
├─ docs/CURRENT_SOURCES.md         # 当前来源与接入说明
├─ trendradar/crawler/             # 热榜、RSS 与搜狐适配器
├─ trendradar/storage/             # SQLite、本地与 S3 兼容存储
├─ trendradar/notification/        # 邮件及其他通知渠道
├─ trendradar/ai/                  # AI 分析、翻译、筛选
├─ tests/                          # 本仓库新增适配器测试
└─ index.html                      # 最近生成的本地 HTML 报告
```

`docker.yml` 和 MCP 相关代码来自上游并保留在仓库中，但不是当前个人 GitHub Actions 邮件部署的主要路径。

## 验证与排查

本地基础检查：

```powershell
uv run python -m unittest discover -s tests
uv run python -m trendradar --doctor
```

常见现象：

- **来源抓取成功但邮件里没有内容**：通常是超过 1 天新鲜度，或没有匹配关键词；
- **有邮件但没有 AI 分析/翻译**：检查 `AI_API_KEY`、`AI_MODEL` 和 API 余额；
- **R2 失败**：检查 S3 Endpoint、Bucket 名称、Access Key 和写入权限；
- **Pages 被跳过**：检查 3 个 `CLOUDFLARE_*` Secrets 是否同时存在；
- **定时任务没有准点出现**：GitHub Actions cron 可能延迟，可先手动运行验证；
- **搜狐财经为空**：公开页面可能近期无新文章，或页面结构已经变化。

不要在 Issue、README、日志截图或配置文件中公开邮箱授权码、AI Key、R2 Secret 和 Webhook。

## 与上游项目的关系

本仓库基于以下开源项目进行个人化配置与扩展：

- 上游项目：[`sansan0/TrendRadar`](https://github.com/sansan0/TrendRadar)
- 热榜聚合：[`ourongxing/newsnow`](https://github.com/ourongxing/newsnow)

个人版本主要变更包括：

- 调整为每天北京时间 05:33 运行；
- 移除七天签到限制；
- 调整中文热榜来源；
- 增加搜狐财经公开页面适配器；
- 增加 BBC Business、CNA Business 和 Le Monde World Economy；
- 使用个人邮件和 Cloudflare R2 完成持久化推送。

## 许可证

本项目继续遵循 [GNU General Public License v3.0](LICENSE)。二次分发或修改时请保留许可证、上游版权和来源说明。
