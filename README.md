# 竞品更新日志每周追踪工具

该工具用于每周定时抓取竞品更新日志，判断本周是否有新增或内容变更，并在 ONES Wiki 创建页面。

## 已实现能力

- 每周任务模型：支持 cron 每周五 15:00 触发。
- 抓取竞品更新日志（当前内置 Pingcode 示例，可扩展多个竞品）。
- 更新判断：
  - 链接新增检测；
  - 链接不变但正文变化检测（正文 hash）。
- 本周汇总：按本周范围（周一到周日）统计所有新增/变更日志。
- AI 总结：调用 OpenAI 模型生成中文总结。
- ONES 发布：通过 MCP 桥接命令创建 Wiki 页面。

## 安装

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## 配置

首次运行会自动生成 `config.json`，可按需扩展竞品：

```json
{
  "timezone": "Asia/Shanghai",
  "wiki_group": "Wiki组",
  "ones_parent_page_id": "ERq53tWT",
  "openai_model": "gpt-4.1",
  "competitors": [
    {
      "name": "Pingcode",
      "changelog_url": "https://blog.pingcode.com/tag/features/",
      "list_item_selector": "article, .post-item, .content-area article",
      "link_selector": "a",
      "title_selector": "h2, h3, .entry-title",
      "time_selector": "time",
      "content_selector": "article, .entry-content, .post-content"
    }
  ]
}
```

环境变量：

- `OPENAI_API_KEY`：OpenAI API Key（仅在检测到更新并需要 AI 总结时使用）。
- `ONES_MCP_COMMAND`：MCP 桥接命令（脚本会把创建页面 payload 作为 JSON 参数传入该命令）。

## 运行

手动测试（推荐先 dry run）：

```bash
python -m competitor_tracker.main --dry-run
```

正式运行：

```bash
python -m competitor_tracker.main
```

## 关键行为说明（重要）

### 1) 未配置 OpenAI Key 会怎样？

- 工具仍可运行并判断是否更新；
- 但在“有更新”场景下不会调用 OpenAI，而是写入占位文案：`（未生成 AI 总结：请配置 OPENAI_API_KEY）`；
- 配置好 `OPENAI_API_KEY` 后会自动启用 AI 总结。

### 2) 未配置 ONES MCP 会怎样？

- `--dry-run`：允许运行，仅打印将要写入的页面内容；
- 正式运行（不带 `--dry-run`）：会直接报错并退出，提示必须配置 `ONES_MCP_COMMAND`。

## cron 定时任务（每周五 15:00）

```cron
0 15 * * 5 cd /workspace/Codex-Test && /workspace/Codex-Test/.venv/bin/python -m competitor_tracker.main >> /workspace/Codex-Test/logs/weekly.log 2>&1
```

## ONES 页面格式

- 标题：`竞品更新日志-YYYY/MM/DD`（周区间结束日，即周日）
- 有更新：
  - `# 竞品名`
  - `有更新，更新日志：` + 本周新增/变更日志链接列表
  - `更新内容如下：` + AI 总结（未配置 Key 时为占位提示）
- 无更新：
  - `# 竞品名`
  - `本周无更新`

## MCP 桥接说明

本仓库不绑定特定 ONES MCP 实现，而是通过 `ONES_MCP_COMMAND` 调用外部桥接程序。
桥接程序需接收一个 JSON 参数并执行 ONES Wiki 创建。
JSON 结构如下：

```json
{
  "action": "create_wiki_page",
  "title": "竞品更新日志-2025/12/21",
  "content": "...",
  "wiki_group": "Wiki组",
  "parent_page_id": "ERq53tWT"
}
```
