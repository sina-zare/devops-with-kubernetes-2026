# Ping-Pong Application

A simple web application built with Python and FastAPI for the University of Helsinki's **DevOps with Kubernetes** course.

The application exposes HTTP endpoints for incrementing and retrieving a request counter.

The counter is persisted to a file on a Kubernetes PersistentVolumeClaim, allowing it to survive application Pod restarts.

## Application

- `app.py` - Starts the FastAPI web server and implements the application endpoints.
- `requirements.txt` - Lists the Python dependencies.
- `Dockerfile` - Builds the application image.
- `k8s/deployment.yml` - Defines the Kubernetes Deployment.
- `k8s/service.yml` - Defines the Kubernetes ClusterIP Service.

### Endpoints

| Endpoint | Description |
|---|---|
| `GET /pingpong` | Returns `pong` followed by the current counter and increments the counter. |
| `GET /pongs` | Returns the current counter as JSON without incrementing it. |

Example responses from consecutive `/pingpong` requests:

```text
pong 0
pong 1
pong 2
pong 3
```

Example response from `GET /pongs`:

```json
{
  "pongs": 4
}
```

### Counter persistence

The request counter is stored in `/data/pingpong.txt` on a PersistentVolumeClaim instead of relying exclusively on application memory.

On each `/pingpong` request, the application:

1. Reads the current counter from application memory.
2. Returns the current counter in the response.
3. Increments the counter.
4. Writes the updated value to the persistent file.

The counter is initialized from the persistent file when the application starts.

Unlike an in-memory-only counter, the persisted counter survives Pod recreation and application restarts, provided the underlying persistent storage remains available.

## Build the Docker image

From the repository root:

```bash
docker build -t ping_pong:1.1 ./ping_pong
```

## Deploy to Kubernetes

Import the image into your k3d cluster. Replace `YOUR_CLUSTER_NAME` with your cluster name:

```bash
k3d image import ping_pong:1.1 -c YOUR_CLUSTER_NAME
```

Apply the Deployment and Service:

```bash
kubectl apply -f ping_pong/k8s/deployment.yml
kubectl apply -f ping_pong/k8s/service.yml
```

The Deployment runs one replica of the application:

- Container image: `ping_pong:1.1`
- Container port: `8181`
- Image pull policy: `Never`

The Service exposes port `80` internally and forwards traffic to container port `8181`.

## Inter-application communication

Starting with Exercise 2.1, the Ping-Pong application provides an HTTP endpoint that allows the Log Output application to retrieve its current request counter.

The Log Output Server sends an HTTP GET request to:

```http
GET http://ping-pong-svc:80/pongs
```

The `ping-pong-svc` hostname is resolved through Kubernetes internal DNS. The ClusterIP Service forwards the request to the Ping-Pong Pod.

The endpoint returns the current counter without incrementing it.

This replaces the previous implementation in which both applications mounted the same PersistentVolumeClaim and accessed the counter through a shared file.

The Ping-Pong application continues to use its own persistent storage, but the two applications no longer share a volume.

### Networking overview

The internal communication flow is:

```text
Log Output Pod
      |
      | HTTP GET /pongs
      | ping-pong-svc:80
      |
      v
Ping-Pong ClusterIP Service
      |
      | Port 80 -> 8181
      |
      v
Ping-Pong Pod
      |
      v
FastAPI Application
      |
      v
Returns current counter as JSON
```

## Ingress configuration

The Ping-Pong application shares the existing general Ingress with the Log Output application.

The Ingress routes requests based on their URL paths:

| Path | Backend Service |
|---|---|
| `/` | `log-output-svc:80` |
| `/pingpong` | `ping-pong-svc:80` |
| `/pongs` | `ping-pong-svc:80` |

The `/pingpong` and `/pongs` paths are routed to the Ping-Pong application, while `/` is handled by the Log Output application.

The existing Ingress is updated to include the Ping-Pong routing rules. No separate Ingress resource is required.

Apply the updated shared Ingress manifest:

```bash
kubectl apply -f ingress/ingress.yml
```

## Access the application

With the k3d host port mapped to `8081`, access the Ping-Pong endpoints through the shared Ingress:

Increment the counter:

```text
http://localhost:8081/pingpong
```

Retrieve the current counter:

```text
http://localhost:8081/pongs
```

Send multiple requests to `/pingpong` and use `/pongs` to retrieve the current counter without incrementing it.

## Persistent storage

The Ping-Pong application uses a Kubernetes PersistentVolumeClaim (`shared-pvc`) to store its request counter.

The PVC is mounted inside the container at `/data`, and the application stores its counter in:

```text
/data/pingpong.txt
```

The PersistentVolume and PersistentVolumeClaim are defined separately from the application Deployment.

- **PersistentVolume (`shared-pv`):** Provides the underlying local storage.
- **PersistentVolumeClaim (`shared-pvc`):** Requests and binds to the available PersistentVolume.

The volume is independent of the application Pod lifecycle. However, this implementation uses local node storage, so it does not provide automatic storage failover if the Kubernetes node becomes unavailable.

Unlike the previous implementation, the PersistentVolumeClaim is no longer shared with the Log Output application.

## Exercises

- Course: DevOps with Kubernetes 2026
- Exercise 1.9 - Ping Pong
- Exercise 1.11 - Persisting data
- Exercise 2.1 - Connecting pods
