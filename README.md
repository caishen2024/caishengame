# caishengame
关于中华财神民俗文化

## 五行棋自动化运维（2026-12-28）
- `.github/workflows/wxq-ci.yml`：push / PR / 手动触发，校验脚本语法、线上 H5 入口与公开仓敏感串。
- `.github/workflows/wxq-health.yml`：每 6 小时巡检官方短链 `/wxq`、7 条人群短链与线上 H5，异常时任务失败并在 Job Summary 给出明细；支持手动触发。
- `scripts/wxq_check.py`：纯标准库脚本，不含任何口令、后台入口或云令牌。
