# Todo App

A simple web server built with Python and FastAPI for the University of Helsinki's **DevOps with Kubernetes 2026** course.

## Description

The application serves a simple HTML page at `GET /` and prints `Server started in port NNNN` when it starts.

The listening port is configurable through the `PORT` environment variable and defaults to `8080`.

The application is deployed to Kubernetes and exposed externally using **Ingress** and the **Traefik Ingress Controller**.

The application also displays a random image from Lorem Picsum. Images are cached locally for 10 minutes, with the cache stored on a Kubernetes PersistentVolume to survive Pod restarts.

## Application

- `app.py` - Starts the FastAPI web server and exposes the application endpoints.
- `requirements.txt` - Lists the Python dependencies.
- `Dockerfile` - Builds the application image.
- `k8s/deployment.yml` - Defines the Kubernetes Deployment and persistent volume mount.
- `k8s/service.yml` - Defines the internal ClusterIP Service.
- `k8s/ingress.yml` - Defines the Ingress routing rules.
- `k8s/pv.yml` - Defines the local PersistentVolume.
- `k8s/pvc.yml` - Defines the PersistentVolumeClaim.

### Application endpoints

| Endpoint | Description |
|---|---|
| `GET /` | Serves the Todo App HTML page and displays the cached image. |
| `GET /image` | Returns the cached image, downloading a replacement when the cache expires. |
| `GET /image-info` | Returns the current image age in seconds. |

## Image caching

The application retrieves random images from [Lorem Picsum](https://picsum.photos/1200).

The image is stored at `/usr/src/app/data/image.jpg` inside the application container.

The caching mechanism works as follows:

1. When the application receives an image request and no cached image exists, it downloads an image from Lorem Picsum.
2. The downloaded image is first written to a temporary file.
3. Once the download succeeds, `os.replace()` atomically replaces the previous image.
4. The image's modification time is used to calculate its age.
5. When the image reaches the configured cache duration (600 seconds), the application attempts to download a replacement.
6. If downloading fails, a random local images at `data` will be used as fallback.

The cache duration is configurable through the `CACHE_DURATION` environment variable and defaults to 600 seconds (10 minutes).

The browser also periodically requests `/image-info` to display the current image age.

## Persistent storage

The application uses a Kubernetes PersistentVolume (PV) and PersistentVolumeClaim (PVC) to store cached images outside the application container's writable filesystem.

The PV uses local storage on the k3d agent node:

| Resource | Configuration |
|---|---|
| PersistentVolume | `shared-pv` |
| PersistentVolumeClaim | `shared-pvc` |
| Capacity | 1Gi |
| Access mode | ReadWriteOnce |
| Storage class | `manual` |
| Reclaim policy | Retain |
| Node | `k3d-k3s-default-agent-0` |
| Host path on node | `/tmp/kube` |
| Container mount path | `/usr/src/app/data` |

The PVC is mounted into the application container at `/usr/src/app/data`, where the cached image is stored.

This allows the cached image to survive application Pod restarts and container recreation without requiring another download from Lorem Picsum.

The local PV is tied to its designated Kubernetes node. Removing or recreating that node can result in loss of the underlying data.

## Screenshot

![Todo App running in the browser through Kubernetes Ingress](screenshots/todo-app.png)

## Exercises

- Course: DevOps with Kubernetes 2026
- Exercise 1.2
- Exercise 1.4
- Exercise 1.5
- Exercise 1.6
- Exercise 1.8
- Exercise 1.12
- Exercise 1.13