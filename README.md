# ZT-FaaSGuard Experiment Pipeline

本仓库实验主链路固定为：
- Azure Functions Dataset 2019（workload）
- EUA Melbourne CBD（edge topology）
- CICIoT2023（risk modeling）
- Knative/Istio/OPA/OAuth/Prometheus/session logs（prototype measurement）

详细数据链接见 `experiments/datasets.md`。

## 真实数据模式（默认）
```bash
python3 experiments/run_all.py \
  --azure-invocations data/azure/invocations_per_function_md.anon.d01.csv \
  --azure-durations data/azure/function_durations_percentiles.anon.d01.csv \
  --azure-memory data/azure/app_memory_percentiles.anon.d01.csv \
  --eua-servers data/eua/site-optus-melbCBD.csv \
  --eua-users data/eua/users-melbcbd-generated.csv \
  --ciciot data/ciciot/ciciot2023.csv \
  --prototype-measurements data/prototype/component_latency.csv \
  --prometheus-metrics data/prototype/prometheus_metrics.csv \
  --session-logs data/prototype/session_logs.csv
```

## 演示模式（仅用于无数据时本地冒烟）
```bash
python3 experiments/run_all.py --demo
```

## 输出
- `outputs/data/latency_by_baseline.csv`
- `outputs/tables/Table4.csv`
- `outputs/tables/Table5.csv`
- `outputs/tables/Table6.csv`
- `outputs/figures/manifest.json`
