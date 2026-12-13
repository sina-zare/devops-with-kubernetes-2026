# DevOps with Kubernetes 2026

Sina Zare's exercise submissions for the University of Helsinki DevOps with Kubernetes course.

## Exercises

| Exercise | Application | Description |
|---|---|---|
| [1.1](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.1/log_output) | [Log output](log_output/) | Generate a random string at startup and output it with a timestamp every five seconds. |
| [1.2](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.2/todo_app) | [Todo app](todo_app/) | Create and deploy a web server with a configurable listening port using the `PORT` environment variable. |
| [1.3](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.3/log_output) | [Log output](log_output/) | Same Log Output application, deployed declaratively using Kubernetes manifests. |
| [1.4](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.4/todo_app) | [Todo app](todo_app/) | Deploy the Todo application declaratively using Kubernetes manifests. |
| [1.5](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.5/todo_app) | [Todo app](todo_app/) | Add a simple HTTP page at `GET /` and make the application accessible through kubectl port-forward. |
| [1.6](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.6/todo_app) | [Todo app](todo_app/) | Configure a NodePort Service to expose the application. |
| [1.7](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.7/log_output) | [Log output](log_output/) | Add an HTTP endpoint at `/` and expose the application through an Ingress and ClusterIP Service. |
| [1.8](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.8/todo_app) | [Todo app](todo_app/) | Add an HTTP endpoint and expose the application through an Ingress and ClusterIP Service. |
| [1.9](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.9/ping_pong) | [Ping pong](ping_pong/) | Create a second FastAPI application with an in-memory request counter that returns an incrementing `pong` response at `GET /pingpong`. Route requests through the existing Ingress using path-based routing. |
| [1.10](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.10/log_output) | [Log output](log_output/) | Run Log Output with two containers, a Generator and a Server, sharing an `emptyDir` volume. |
| [1.11](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.11) | Log output / Ping-Pong | Introduce Kubernetes PersistentVolumes and PersistentVolumeClaims to persist the Ping-Pong request counter and share it between applications. |
| [1.12](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.12/todo_app) | [Todo app](todo_app/) | Serve an image downloaded from an external source, with a local fallback if downloading fails. Renew the image every 600 seconds (configurable). |
| [1.13](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/1.13/todo_app) | [Todo app](todo_app/) | Add a text input and button alongside hardcoded Todo tasks. |
| [2.1](https://github.com/sina-zare/devops-with-kubernetes-2026/tree/2.1) | Log output / Ping-Pong | Replace shared-file communication between applications with HTTP-based communication. Log Output retrieves the Ping-Pong counter through an HTTP GET endpoint exposed by the Ping-Pong application. |

Each exercise is documented in its application's README. GitHub Releases are used to identify the completed state of each exercise.


## Storage resources

| Resource | Purpose |
|---|---|
| PersistentVolume (`shared-pv`) | Defines the available persistent storage for Ping-Pong. |
| PersistentVolumeClaim (`shared-pvc`) | Requests and binds to the PersistentVolume used by Ping-Pong. |
| `emptyDir` | Provides temporary shared storage between containers inside the Log Output Pod. |

The PersistentVolume and PersistentVolumeClaim are managed independently of the application Deployments.

**Note:** The current implementation uses local node storage for learning purposes. It demonstrates persistence across Pod recreation but does not provide node-level storage high availability or automatic replication.

## Accessing projects

### General Ingress

Use the general `ingress.yml` file at the `ingress/` level of the main project to access the applications through path-based routing.

The Ingress routes traffic to the corresponding Kubernetes Services based on the requested URL path.

The k3d cluster exposes the Ingress controller through host port `8081`.

