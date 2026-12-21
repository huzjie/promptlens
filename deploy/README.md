# 部署配置

五套部署方式，按需选一套：

| 目录 | 用途 |
|---|---|
| `docker/` | Dockerfile + docker-compose |
| `k8s/` | Deployment / Service / ConfigMap / Ingress |
| `helm/` | Helm chart（values 可调副本数/镜像/资源） |
| `systemd/` | 裸机 systemd 服务 |
| `nginx/` | 反向代理 + 只读方法限制 |

服务本身是**只读**的：只有 GET 端点，无写接口。
