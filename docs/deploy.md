# 部署与运维

## Docker

```bash
docker build -f deploy/docker/Dockerfile -t promptlens:1.0.0 .
docker run --rm -p 8765:8765 -v $(pwd)/reports:/app/reports promptlens:1.0.0
```

## K8s

```bash
kubectl apply -f deploy/k8s/
kubectl get deployment promptlens
```

## Helm

```bash
helm install promptlens deploy/helm --set image.tag=1.0.0
```

## systemd

```bash
sudo cp deploy/systemd/promptlens.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now promptlens
```

## nginx

```bash
sudo cp deploy/nginx/promptlens.conf /etc/nginx/conf.d/
sudo nginx -t && sudo nginx -s reload
```

## 定时漂移检查

```bash
# crontab: 每天 9 点做一次校准与漂移对比
0 9 * * * cd /opt/promptlens && python scripts/daily_check.sh
```

`scripts/daily_check.sh` 会把当天报告写到 reports/ 并输出漂移级别，
非 ok 时 exit 2 便于告警。
