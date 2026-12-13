# Log Output

This application was created for the University of Helsinki **DevOps with Kubernetes 2026** course.

## Description

The Log Output application consists of two containers running inside a single Kubernetes Pod.

The containers have separate responsibilities:

1. **Generator:** Generates a random string at startup and appends a line containing the random string and a UTC timestamp to a shared file every five seconds.
2. **Server:** Reads the shared log file and exposes its contents through an HTTP GET endpoint using **FastAPI** and **Uvicorn**. It also retrieves the current Ping-Pong counter through an HTTP request to the Ping-Pong application.

The application uses a Kubernetes `emptyDir` volume for communication between the Generator and Server containers.

### Storage architecture

- **`emptyDir` (`/shared`):** Shared between the Generator and Server containers inside the same Pod. It allows them to exchange data through the filesystem. Its contents exist for the lifetime of the Pod.
- **PersistentVolumeClaim (`/data`):** No longer mounted by Log Output. The Ping-Pong application independently uses persistent storage for its request counter.

The `emptyDir` volume is tied to the Log Output Pod lifecycle. The Ping-Pong application's persistent storage is managed independently.

### Generator

The generator creates a random string at startup. The string remains unchanged while the container is running.

Every five seconds, it appends a new line to `/shared/log.txt` containing the current UTC timestamp and the generated random string.

Example file content:

```text
2026-11-15T05:35:52.423Z: ucnl-0c5b-batg
2026-11-15T05:35:57.424Z: ucnl-0c5b-batg
2026-11-15T05:36:02.424Z: ucnl-0c5b-batg
```

### Server

The server reads the contents of `/shared/log.txt` and returns them through:

```http
GET /
```

It also retrieves the current Ping-Pong counter using an HTTP GET request to:

```http
GET http://ping-pong-svc:80/pongs
```

The `ping-pong-svc` hostname is resolved through Kubernetes internal DNS. The request is routed through the Ping-Pong ClusterIP Service to the Ping-Pong Pod.

Example response:

```json
{
  "logs": [
    "2026-11-15T05:35:52.423Z: ucnl-0c5b-batg\n",
    "2026-11-15T05:35:57.424Z: ucnl-0c5b-batg\n",
    "2026-11-15T05:36:02.424Z: ucnl-0c5b-batg\n"
  ],
  "counter": "Ping / Pongs: 3"
}
```

The HTTP server listens on port `8787`.

### Inter-application communication

Starting with Exercise 2.1, Log Output no longer reads the Ping-Pong counter from a shared file.

Instead, the Server container sends an HTTP GET request to the Ping-Pong application's `/pongs` endpoint.

The communication flow is:

```text
Log Output Pod
      |
      | HTTP GET /pongs
      | http://ping-pong-svc:80/pongs
      |
      v
ping-pong-svc (ClusterIP)
      |
      v
Ping-Pong Pod
      |
      v
Returns current pong counter
```

This removes the dependency between the two applications' storage while allowing them to exchange information through an HTTP API.

## Project structure

```text
log_output/
├── README.md
├── generator/
│   ├── Dockerfile
│   └── generator.py
├── server/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── server.py
├── k8s/
│   ├── deployment.yml
│   └── service.yml
└── screenshots/
    ├── log_output1.png
    └── log_output2.png
```

## Build and deploy

Build the generator image:

```bash
docker build -t log_output_generator:1.0 ./generator
```

Build the server image:

```bash
docker build -t log_output_server:1.1 ./server
```

In k3d, import both images into the cluster:

```bash
k3d image import log_output_generator:1.0 log_output_server:1.1 -c <cluster-name>
```

Apply the Kubernetes resources:

```bash
kubectl apply -f k8s/deployment.yml
kubectl apply -f k8s/service.yml
```

Check the Pod and container status:

```bash
kubectl get pods
kubectl describe pod <pod-name>
```

View the logs of each container independently:

```bash
kubectl logs <pod-name> -c log-output-generator
kubectl logs <pod-name> -c log-output-server
```

## External access with Ingress

The application is exposed externally through Kubernetes Ingress using the **Traefik Ingress Controller**, which is available in the k3d cluster.

The traffic flow is:

```text
Browser
   |
   v
k3d Load Balancer (host port 8081)
   |
   v
Traefik Ingress Controller (port 80)
   |
   v
Kubernetes Ingress
   |
   v
log-output-svc (port 80)
   |
   v
Log Output Pod (port 8787)
   |
   v
Server Container
```

The k3d cluster exposes port `80` through host port `8081`.

Access the application using:

```text
http://localhost:8081/
```

### Application screenshots

![Log Output application - Screenshot 1](./screenshots/log_output.png)

## Exercises

- Course: DevOps with Kubernetes 2026
- Exercise 1.1 - Getting started
- Exercise 1.7 - External access with Ingress
- Exercise 1.10 - Even more services
- Exercise 1.11 - Persisting data
- Exercise 2.1 - Connecting pods
