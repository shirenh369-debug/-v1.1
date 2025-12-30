# Epoint 项目交接指南（SOP）

## 架构图解
- Redis（Bloom 去重） + Cookie 池（Scheduler） → Spider（TLS 指纹旋转） → Doris（Stream Load）
- 种子推送：`tools/push_seeds.py` 将页级任务写入 Redis 队列（`{site}:start_urls`）
- 抓取与规范化：各站点 Spider 读取种子，提取并映射标题、日期、URL、行业、子类型
- 入库：`crawler/pipelines/doris_pipeline.py` 批量写入 `crawler_dev.unified_announcements`

## 环境部署
- `pip install -r requirements.txt`
- `playwright install chromium`
- 如需低延迟验证，将 `DORIS_PIPELINE_BUFFER` 设为 10（`run_probe.py` / `tools/run_jiangsu.py`）

## 如何启动
- 窗口 1：`python tools/scheduler.py`（定时刷新 Cookie）
- 窗口 2：`python tools/monitor.py`（Redis 队列与 Doris 行数监控）
- 窗口 3：`python tools/push_seeds.py`（推送种子）
- 窗口 4：`python run_probe.py`（爬取与入库）

## 新站点开发（使用脚手架）
- 生成 Spider：`python tools/create_site.py --site_id hebei --name hebei_ggzy`
- 完善解析：
  - 在 `crawler/spiders/{site}_spider.py` 的 `parse` 中解析 JSON 并定位列表字段（`custom.infodata`、`pageInfoList`、`list`、`rows`、`datas`、`data`）
  - 映射 `title`、`publish_date`、`url`，修正相对链接；可使用 `detect_sub_type`
- 添加配置：
  - 将脚手架打印的配置模板加入 `tools/push_seeds.py` 的 `SITES_CONFIG`，必要时设置 `default_max_pages`
- 验证：
  - 运行推送与探针，使用 `tools/monitor.py` 验证队列与入库增长

## 数据模型
- 统一表：`crawler_dev.unified_announcements`
- 字段建议：
  - `id`（`site_id|url`），`site_id`，`title`，`publish_date`，`url`，`create_time`
  - `sub_type`（`tender_notice`/`win_notice`/`change_notice`/`unknown`）
  - `industry`（由 `CATEGORY_MAP` 映射），`location`（可选），`source_seed`（原始种子 JSON）
