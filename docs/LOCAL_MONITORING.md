# Inspect local service health in Grafana

The local kind cluster runs Prometheus, an HTTP probe sidecar and a read-only Grafana dashboard. Every 15 seconds it requests `/healthz` and `/hello/probe` from the demo service. Each probe checks the HTTP status and response body. The four panels show probe success, response code, end-to-end probe duration and failed probes over five minutes. The probes only read from the service.

All images are pinned by digest. The pods have CPU and memory limits, run without Kubernetes API credentials and use ephemeral storage. Prometheus retains at most 24 hours of samples with a 64 MB retention target. Grafana and Prometheus have ClusterIP services. The generic probe endpoint listens on loopback inside its pod. Grafana allows read-only local viewing.

## Run on the project cluster

From the platform repository in Ubuntu or WSL, after installing the local demo:

```bash
export KUBECONFIG="$HOME/.kube/paved-road.yaml"
kubectl --context kind-paved-road apply -k kubernetes/observability
python3 scripts/check_observability.py
kubectl --context kind-paved-road -n paved-road-observability port-forward --address=127.0.0.1 svc/grafana 13000:3000
```

Open the [local service dashboard](http://127.0.0.1:13000/d/paved-service). Ctrl+C closes the tunnel. The verifier reads the dashboard through Grafana and queries both probe series through its configured Prometheus datasource.

## Investigate a failed probe

A response with the wrong body fails even when the server returned HTTP 200. After a minute of consecutive failures the Prometheus alert moves to firing. Check the probe's response code and the service's ready endpoints, then inspect the demo pod logs. Local rule evaluation and the AWS SNS alarm are independent. The AWS service uses application request events for its [SLO calculation](SLO.md).

Run the packaged rule regression on the same Prometheus version as the cluster:

```bash
kubectl --context kind-paved-road -n paved-road-observability exec -i deploy/prometheus -c prometheus -- env TMPDIR=/prometheus /bin/promtool test rules /dev/stdin < kubernetes/observability/probe-rule-test.yml
```

To remove this optional local monitoring stack and its temporary samples, delete only its dedicated namespace. The demo service, Argo CD and AWS resources have separate lifecycles.
