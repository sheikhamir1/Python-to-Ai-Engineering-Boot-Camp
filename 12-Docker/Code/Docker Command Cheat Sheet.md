# 🐳 Docker Command Cheat Sheet

> A practical, categorized reference for the most useful Docker CLI commands.
>
> **Notation**
>
> - `<name>` → replace with your own value
> - `[optional]` → optional argument
> - `IMAGE` → Docker image name, e.g. `nginx:latest`
> - `CONTAINER` → container name or container ID
> - `TAG` → image tag/version, e.g. `1.0`, `latest`
>
> **Tip:** Most Docker commands have both a short form and a management-command form. For example:
>
> ```bash
> docker ps
> docker container ls
> ```
>
> Both list containers. The management-command form (`docker container ...`) is often clearer when learning Docker.

---

# 📑 Table of Contents

1. [Docker Basics](#1--docker-basics)
2. [Images](#2--images)
3. [Building Images](#3--building-images)
4. [Containers](#4--containers)
5. [Running Containers](#5--running-containers)
6. [Container Lifecycle](#6--container-lifecycle)
7. [Container Debugging & Troubleshooting](#7--container-debugging--troubleshooting)
8. [Copy Files Between Host & Container](#8--copy-files-between-host--container)
9. [Docker Hub & Registries](#9--docker-hub--registries)
10. [Volumes & Persistent Storage](#10--volumes--persistent-storage)
11. [Bind Mounts](#11--bind-mounts)
12. [Networking](#12--networking)
13. [Docker System & Disk Cleanup](#13--docker-system--disk-cleanup)
14. [Docker Compose](#14--docker-compose)
15. [Docker Buildx](#15--docker-buildx)
16. [Docker Contexts](#16--docker-contexts)
17. [Useful Inspection Commands](#17--useful-inspection-commands)
18. [Common Docker Options](#18--common-docker-options)
19. [Useful Docker Workflows](#19--useful-docker-workflows)
20. [Quick Reference](#20--quick-reference)

---

# 1. 🔰 Docker Basics

## Check Docker version

```bash
docker --version
```

Shows the installed Docker CLI version.

```bash
docker version
```

Shows detailed **client and server/Engine** version information.

## Show Docker system information

```bash
docker info
```

Displays information about the Docker installation, including containers, images, storage, and other Engine details.

## Get help

```bash
docker --help
```

Get help for a specific command:

```bash
docker run --help
```

```bash
docker image --help
```

```bash
docker container --help
```

---

# 2. 🖼️ Images

Docker images are templates used to create containers.

## List local images

```bash
docker images
```

Equivalent:

```bash
docker image ls
```

## List images without truncated IDs

```bash
docker image ls --no-trunc
```

## Pull an image

```bash
docker pull <image>
```

Example:

```bash
docker pull nginx
```

Pull a specific tag:

```bash
docker pull nginx:1.27
```

## Remove an image

```bash
docker rmi <image>
```

Equivalent:

```bash
docker image rm <image>
```

Example:

```bash
docker rmi nginx:latest
```

## Remove unused/dangling images

```bash
docker image prune
```

> By default, this removes dangling images.

## Remove all unused images

```bash
docker image prune -a
```

> ⚠️ `-a` removes all images not referenced by any container.

## Inspect an image

```bash
docker image inspect <image>
```

Example:

```bash
docker image inspect nginx
```

## Show image history

```bash
docker history <image>
```

Equivalent:

```bash
docker image history <image>
```

Useful for seeing the layers created by a Dockerfile.

## Tag an image

```bash
docker tag <source_image>:<tag> <target_image>:<tag>
```

Example:

```bash
docker tag myapp:1.0 username/myapp:1.0
```

This is commonly used before pushing an image to Docker Hub.

## Save an image to a tar archive

```bash
docker save -o <file>.tar <image>
```

Example:

```bash
docker save -o myapp.tar myapp:1.0
```

## Load an image from a tar archive

```bash
docker load -i <file>.tar
```

Example:

```bash
docker load -i myapp.tar
```

---

# 3. 🏗️ Building Images

## Build an image from a Dockerfile

```bash
docker build -t <image_name>:<tag> .
```

Example:

```bash
docker build -t myapp:1.0 .
```

The `.` means the current directory is used as the **build context**.

## Build with the default `latest` tag

```bash
docker build -t myapp .
```

This creates:

```text
myapp:latest
```

## Build without cache

```bash
docker build --no-cache -t myapp:1.0 .
```

> ✅ Correct syntax is `--no-cache`, not `-no-cache`.

## Build with a fresh base image and no cache

```bash
docker build --pull --no-cache -t myapp:1.0 .
```

`--no-cache` disables build-cache reuse, while `--pull` tells Docker to attempt to pull newer versions of referenced base images.

## Specify a different Dockerfile

```bash
docker build -f <Dockerfile> -t <image>:<tag> .
```

Example:

```bash
docker build -f Dockerfile.dev -t myapp:dev .
```

## Pass build arguments

```bash
docker build --build-arg <NAME>=<VALUE> -t <image> .
```

Example:

```bash
docker build --build-arg NODE_ENV=production -t myapp .
```

## Build for a specific platform

```bash
docker build --platform linux/amd64 -t myapp .
```

Example for ARM64:

```bash
docker build --platform linux/arm64 -t myapp .
```

## Build a specific Dockerfile stage

For a multi-stage Dockerfile:

```bash
docker build --target <stage> -t <image> .
```

Example:

```bash
docker build --target development -t myapp:dev .
```

## Exclude files from the build context

Create:

```text
.dockerignore
```

Example:

```text
node_modules
.git
.env
*.log
```

This prevents unnecessary files from being sent as part of the build context.

---

# 4. 📦 Containers

A container is a running or stopped instance created from an image.

## List running containers

```bash
docker ps
```

## List all containers

```bash
docker ps -a
```

This includes stopped containers.

## List only container IDs

```bash
docker ps -q
```

## List all container IDs

```bash
docker ps -aq
```

Useful for scripting and cleanup.

## Create a container without starting it

```bash
docker create <image>
```

Example:

```bash
docker create nginx
```

## Create and run a container

```bash
docker run <image>
```

Example:

```bash
docker run nginx
```

If the image is not available locally, Docker will normally attempt to pull it from a registry before starting the container.

## Run in detached/background mode

```bash
docker run -d <image>
```

Example:

```bash
docker run -d nginx
```

## Give a container a custom name

```bash
docker run --name <container_name> <image>
```

Example:

```bash
docker run --name web nginx
```

> ❌ Incorrect:
>
> ```bash
> docker run - -name web nginx
> ```
>
> ✅ Correct:
>
> ```bash
> docker run --name web nginx
> ```

## Run interactively

```bash
docker run -it <image>
```

Example:

```bash
docker run -it ubuntu bash
```

## Automatically remove the container when it exits

```bash
docker run --rm <image>
```

Example:

```bash
docker run --rm alpine echo "Hello Docker"
```

This is particularly useful for temporary containers.

---

# 5. 🚀 Running Containers

## Publish a container port

```bash
docker run -p <host_port>:<container_port> <image>
```

Example:

```bash
docker run -p 8080:80 nginx
```

This maps:

```text
Host:      8080
             ↓
Container: 80
```

Then access the application through:

```text
http://localhost:8080
```

## Bind only to localhost

```bash
docker run -p 127.0.0.1:8080:80 nginx
```

This makes the published port accessible only through the host's loopback interface.

## Publish a UDP port

```bash
docker run -p 8080:80/udp <image>
```

## Publish all exposed ports

```bash
docker run -P <image>
```

Docker assigns host ports automatically.

## Set environment variables

```bash
docker run -e <VARIABLE>=<VALUE> <image>
```

Example:

```bash
docker run -e NODE_ENV=production myapp
```

Multiple variables:

```bash
docker run \
  -e NODE_ENV=production \
  -e PORT=3000 \
  myapp
```

> **Important:** With `docker run`, `-e/--env` is used when creating/running a container from an **image**. It is not:
>
> ```bash
> docker run -e VAR=value <container_name>
> ```
>
> unless `<container_name>` is actually the image argument—which would be a different meaning.

## Set environment variables from a file

```bash
docker run --env-file .env <image>
```

Example:

```bash
docker run --env-file .env myapp
```

## Set the container hostname

```bash
docker run --hostname <hostname> <image>
```

## Set the working directory

```bash
docker run -w <directory> <image>
```

Example:

```bash
docker run -w /app node:alpine pwd
```

## Override the default command

```bash
docker run <image> <command>
```

Example:

```bash
docker run alpine echo "Hello"
```

## Override the entrypoint

```bash
docker run --entrypoint <command> <image>
```

Example:

```bash
docker run --entrypoint sh alpine
```

## Set a restart policy

```bash
docker run --restart unless-stopped <image>
```

Common policies:

```text
no
always
on-failure
unless-stopped
```

Example:

```bash
docker run -d --restart unless-stopped --name web nginx
```

---

# 6. 🔄 Container Lifecycle

## Start a stopped container

```bash
docker start <container>
```

## Start and attach to a container

```bash
docker start -a <container>
```

## Stop a running container

```bash
docker stop <container>
```

## Restart a container

```bash
docker restart <container>
```

## Forcefully kill a container

```bash
docker kill <container>
```

> `docker stop` normally gives the application an opportunity to shut down gracefully. `docker kill` sends `SIGKILL` by default.

## Pause a container

```bash
docker pause <container>
```

## Unpause a container

```bash
docker unpause <container>
```

## Rename a container

```bash
docker rename <old_name> <new_name>
```

Example:

```bash
docker rename old-web web
```

## Remove a container

```bash
docker rm <container>
```

## Force-remove a running container

```bash
docker rm -f <container>
```

## Automatically remove stopped containers

```bash
docker container prune
```

> ⚠️ This removes **all stopped containers** unless filters are used.

---

# 7. 🐞 Container Debugging & Troubleshooting

## View container logs

```bash
docker logs <container>
```

## Follow logs live

```bash
docker logs -f <container>
```

## Show only the last N lines

```bash
docker logs --tail 100 <container>
```

## Show logs since a specific period

```bash
docker logs --since 10m <container>
```

## Show timestamps

```bash
docker logs -t <container>
```

## Combine useful log options

```bash
docker logs -f --tail 100 <container>
```

---

## Open a shell inside a running container

### Bash

```bash
docker exec -it <container> /bin/bash
```

### sh

```bash
docker exec -it <container> sh
```

> Not every image contains Bash. Lightweight images such as Alpine commonly provide `sh`.

## Execute a command inside a running container

```bash
docker exec <container> <command>
```

Example:

```bash
docker exec web ls /app
```

## Execute an interactive command

```bash
docker exec -it <container> sh
```

## Execute as a specific user

```bash
docker exec -u <user> -it <container> sh
```

## Execute in a specific working directory

```bash
docker exec -w /app -it <container> sh
```

---

## Inspect a container

```bash
docker inspect <container>
```

Equivalent:

```bash
docker container inspect <container>
```

Returns detailed JSON information about the container.

## Show container processes

```bash
docker top <container>
```

## Show resource usage

```bash
docker stats
```

For a specific container:

```bash
docker stats <container>
```

## Show port mappings

```bash
docker port <container>
```

## Show filesystem changes

```bash
docker diff <container>
```

Useful for seeing files that were added, modified, or deleted inside the container compared with its original image.

---

# 8. 📁 Copy Files Between Host & Container

## Copy from container to host

```bash
docker cp <container>:/path/in/container /path/on/host
```

Example:

```bash
docker cp web:/app/log.txt ./log.txt
```

## Copy from host to container

```bash
docker cp /path/on/host <container>:/path/in/container
```

Example:

```bash
docker cp ./config.json web:/app/config.json
```

---

# 9. 🌐 Docker Hub & Registries

## Login to a registry

```bash
docker login
```

For a specific registry:

```bash
docker login <registry>
```

Example:

```bash
docker login ghcr.io
```

> Avoid putting registry passwords directly into shell commands. Docker's login mechanism supports credential stores and other authentication methods.

## Logout

```bash
docker logout
```

For a specific registry:

```bash
docker logout <registry>
```

## Search Docker Hub

```bash
docker search <term>
```

Example:

```bash
docker search nginx
```

## Pull an image

```bash
docker pull <image>
```

Example:

```bash
docker pull nginx:latest
```

## Push an image

```bash
docker push <username>/<repository>:<tag>
```

Example:

```bash
docker push myusername/myapp:1.0
```

Before pushing, tag the image appropriately:

```bash
docker tag myapp:1.0 myusername/myapp:1.0
```

Then:

```bash
docker push myusername/myapp:1.0
```

## Typical Docker Hub workflow

```bash
docker login
docker build -t myapp:1.0 .
docker tag myapp:1.0 <username>/myapp:1.0
docker push <username>/myapp:1.0
```

---

# 10. 💾 Volumes & Persistent Storage

Docker volumes are managed by Docker and are commonly used for persistent container data.

## List volumes

```bash
docker volume ls
```

## Create a named volume

```bash
docker volume create <volume_name>
```

Example:

```bash
docker volume create mydata
```

## Inspect a volume

```bash
docker volume inspect <volume_name>
```

## Remove a volume

```bash
docker volume rm <volume_name>
```

## Remove unused volumes

```bash
docker volume prune
```

> By default, `docker volume prune` removes unused **anonymous** local volumes.

To remove all unused local volumes, including named volumes:

```bash
docker volume prune -a
```

> ⚠️ Be very careful with `-a` because named volumes may contain important persistent data.

---

# 11. 📂 Bind Mounts

Bind mounts map a directory/file from the host directly into a container.

## Named volume with `-v`

```bash
docker run -v <volume_name>:<container_path> <image>
```

Example:

```bash
docker run -v mydata:/var/lib/myapp myapp
```

## Named volume with `--mount`

```bash
docker run \
  --mount type=volume,src=<volume_name>,dst=<container_path> \
  <image>
```

Example:

```bash
docker run \
  --mount type=volume,src=mydata,dst=/var/lib/myapp \
  myapp
```

> Docker recommends `--mount` when you want the more explicit mount syntax.

---

## Bind mount using `-v`

```bash
docker run -v <host_path>:<container_path> <image>
```

Example:

```bash
docker run \
  -v "$(pwd)":/app \
  myapp
```

## Bind mount using `--mount`

```bash
docker run \
  --mount type=bind,src=<host_path>,dst=<container_path> \
  <image>
```

Example:

```bash
docker run \
  --mount type=bind,src="$(pwd)",dst=/app \
  myapp
```

## Read-only mount

```bash
docker run \
  --mount type=bind,src="$(pwd)",dst=/app,readonly \
  myapp
```

Or:

```bash
docker run -v "$(pwd)":/app:ro myapp
```

### 📌 `-v` vs `--mount`

| Syntax            | Example                                    | Notes                                     |
| ----------------- | ------------------------------------------ | ----------------------------------------- |
| `-v` / `--volume` | `-v mydata:/data`                          | Shorter                                   |
| `--mount`         | `--mount type=volume,src=mydata,dst=/data` | More explicit and recommended for clarity |

---

# 12. 🔌 Networking

## List Docker networks

```bash
docker network ls
```

## Create a network

```bash
docker network create <network_name>
```

Example:

```bash
docker network create mynetwork
```

By default, Docker creates a user-defined `bridge` network when no driver is specified.

## Create a bridge network explicitly

```bash
docker network create --driver bridge mynetwork
```

## Inspect a network

```bash
docker network inspect <network_name>
```

## Remove a network

```bash
docker network rm <network_name>
```

## Remove unused networks

```bash
docker network prune
```

## Connect an existing container to a network

```bash
docker network connect <network_name> <container>
```

Example:

```bash
docker network connect mynetwork web
```

## Disconnect a container from a network

```bash
docker network disconnect <network_name> <container>
```

## Run a container on a specific network

```bash
docker run --network <network_name> <image>
```

Example:

```bash
docker run -d --network mynetwork --name backend myapp
```

## Give a container a network alias

```bash
docker run \
  --network mynetwork \
  --network-alias api \
  myapp
```

### ⭐ Example: Two containers communicating

Create a network:

```bash
docker network create appnet
```

Start a database:

```bash
docker run -d \
  --name db \
  --network appnet \
  postgres
```

Start an application:

```bash
docker run -d \
  --name backend \
  --network appnet \
  myapp
```

The application can use the database container name as a hostname:

```text
db
```

---

# 13. 🧹 Docker System & Disk Cleanup

## Check Docker disk usage

```bash
docker system df
```

More detailed:

```bash
docker system df -v
```

## Remove unused Docker data

```bash
docker system prune
```

This can remove unused containers, networks, dangling images, and build cache.

## Remove all unused images too

```bash
docker system prune -a
```

## Include unused volumes

```bash
docker system prune --volumes
```

### ⚠️ Aggressive cleanup

```bash
docker system prune -a --volumes
```

> **Warning:** This can remove unused images, stopped containers, unused networks, build cache, and unused volumes. Do not run it blindly on a machine containing important Docker data.

---

# 14. 🧩 Docker Compose

Docker Compose is useful when an application consists of multiple services such as:

```text
Frontend
   ↓
Backend
   ↓
Database
```

Usually configuration is stored in:

```text
compose.yaml
```

or:

```text
docker-compose.yml
```

## Start the application

```bash
docker compose up
```

## Start in background

```bash
docker compose up -d
```

## Build and start

```bash
docker compose up --build
```

## Stop and remove the application

```bash
docker compose down
```

## Stop and remove including volumes

```bash
docker compose down -v
```

> ⚠️ This can remove Compose-managed volumes.

## List Compose projects

```bash
docker compose ls
```

## List Compose containers

```bash
docker compose ps
```

Include stopped containers:

```bash
docker compose ps -a
```

## View Compose logs

```bash
docker compose logs
```

Follow logs:

```bash
docker compose logs -f
```

Logs for a specific service:

```bash
docker compose logs -f <service>
```

## Execute a command inside a Compose service

```bash
docker compose exec <service> <command>
```

Example:

```bash
docker compose exec backend sh
```

## Restart services

```bash
docker compose restart
```

Specific service:

```bash
docker compose restart backend
```

## Stop services

```bash
docker compose stop
```

## Start existing services

```bash
docker compose start
```

## Pull service images

```bash
docker compose pull
```

## Build services

```bash
docker compose build
```

Without cache:

```bash
docker compose build --no-cache
```

## Run a one-off command

```bash
docker compose run <service> <command>
```

Example:

```bash
docker compose run backend python manage.py migrate
```

Automatically remove the temporary container:

```bash
docker compose run --rm backend python manage.py migrate
```

## Validate Compose configuration

```bash
docker compose config
```

This is extremely useful for checking how Compose resolves your configuration and variables.

---

# 15. 🏗️ Docker Buildx

Modern Docker builds use BuildKit/Buildx functionality.

## Build an image

```bash
docker buildx build -t myapp:1.0 .
```

## Build without cache

```bash
docker buildx build --no-cache -t myapp:1.0 .
```

## Build for multiple platforms

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t <username>/myapp:1.0 \
  --push .
```

This is useful when publishing an image that should run on different CPU architectures.

## Build and push

```bash
docker buildx build \
  -t <username>/myapp:1.0 \
  --push .
```

## Build and load into local Docker image store

```bash
docker buildx build \
  -t myapp:1.0 \
  --load .
```

## Remove BuildKit build cache

```bash
docker builder prune
```

More aggressive:

```bash
docker builder prune -a
```

---

# 16. 🖥️ Docker Contexts

Contexts allow the Docker CLI to communicate with different Docker Engines.

## List contexts

```bash
docker context ls
```

## Show current context

```bash
docker context show
```

## Inspect a context

```bash
docker context inspect <context>
```

## Switch context

```bash
docker context use <context>
```

Example:

```bash
docker context use default
```

## Use another context for only one command

```bash
docker --context <context> ps
```

This is useful when working with multiple Docker environments.

---

# 17. 🔍 Useful Inspection Commands

## Inspect an image

```bash
docker image inspect <image>
```

## Inspect a container

```bash
docker container inspect <container>
```

## Inspect a volume

```bash
docker volume inspect <volume>
```

## Inspect a network

```bash
docker network inspect <network>
```

## Show container processes

```bash
docker top <container>
```

## Show live resource usage

```bash
docker stats
```

## Show Docker events

```bash
docker events
```

This displays real-time Docker Engine events.

Example:

```bash
docker events
```

---

# 18. ⚙️ Common Docker Options

These options appear frequently across Docker commands.

| Option       | Meaning                              | Example                            |
| ------------ | ------------------------------------ | ---------------------------------- |
| `-d`         | Detached/background mode             | `docker run -d nginx`              |
| `-i`         | Keep STDIN open                      | `docker run -i ubuntu`             |
| `-t`         | Allocate a pseudo-TTY                | `docker run -t ubuntu`             |
| `-it`        | Interactive + TTY                    | `docker run -it ubuntu bash`       |
| `-p`         | Publish a port                       | `-p 8080:80`                       |
| `-P`         | Publish all exposed ports            | `docker run -P nginx`              |
| `-e`         | Environment variable                 | `-e PORT=3000`                     |
| `--env-file` | Read environment variables from file | `--env-file .env`                  |
| `--name`     | Assign container name                | `--name web`                       |
| `--rm`       | Remove container after exit          | `--rm`                             |
| `-v`         | Mount volume/bind mount              | `-v data:/data`                    |
| `--mount`    | Explicit mount configuration         | `--mount type=volume,...`          |
| `--network`  | Connect to network                   | `--network appnet`                 |
| `-w`         | Working directory                    | `-w /app`                          |
| `--restart`  | Restart policy                       | `--restart unless-stopped`         |
| `--platform` | Target platform                      | `--platform linux/amd64`           |
| `--no-cache` | Disable build cache                  | `docker build --no-cache .`        |
| `-f`         | Specify Dockerfile                   | `docker build -f Dockerfile.dev .` |
| `-t`         | Assign image tag                     | `docker build -t myapp:1.0 .`      |

---

# 19. 🚀 Useful Docker Workflows

## Workflow 1 — Build → Run

```bash
docker build -t myapp:1.0 .
docker run -d --name myapp -p 8080:8080 myapp:1.0
```

---

## Workflow 2 — Build → Run → Check Logs

```bash
docker build -t myapp:1.0 .
docker run -d --name myapp -p 8080:8080 myapp:1.0
docker ps
docker logs -f myapp
```

---

## Workflow 3 — Enter a running container

```bash
docker ps
docker exec -it myapp sh
```

If Bash exists:

```bash
docker exec -it myapp bash
```

---

## Workflow 4 — Debug a container

```bash
docker ps -a
docker logs myapp
docker inspect myapp
docker stats myapp
docker top myapp
```

Then enter it if it is running:

```bash
docker exec -it myapp sh
```

---

## Workflow 5 — Persistent application data

Create a volume:

```bash
docker volume create appdata
```

Run the application:

```bash
docker run -d \
  --name myapp \
  --mount type=volume,src=appdata,dst=/app/data \
  myapp
```

---

## Workflow 6 — Application + Database network

Create a network:

```bash
docker network create appnet
```

Run database:

```bash
docker run -d \
  --name db \
  --network appnet \
  postgres
```

Run backend:

```bash
docker run -d \
  --name backend \
  --network appnet \
  myapp
```

The backend can communicate with the database using:

```text
db
```

as the hostname.

---

## Workflow 7 — Publish to Docker Hub

Login:

```bash
docker login
```

Build:

```bash
docker build -t myapp:1.0 .
```

Tag:

```bash
docker tag myapp:1.0 <username>/myapp:1.0
```

Push:

```bash
docker push <username>/myapp:1.0
```

---

## Workflow 8 — Clean up safely

First inspect disk usage:

```bash
docker system df
```

Remove stopped containers:

```bash
docker container prune
```

Remove dangling images:

```bash
docker image prune
```

Remove unused networks:

```bash
docker network prune
```

Remove unused volumes:

```bash
docker volume prune
```

For a broader cleanup:

```bash
docker system prune
```

---

# 20. ⚡ Quick Reference

## 🖼️ Images

```bash
docker images
docker pull <image>
docker build -t <image>:<tag> .
docker rmi <image>
docker image inspect <image>
docker history <image>
docker tag <source> <target>
docker save -o image.tar <image>
docker load -i image.tar
docker image prune
docker image prune -a
```

## 📦 Containers

```bash
docker ps
docker ps -a
docker run <image>
docker run -d <image>
docker run --name <name> <image>
docker start <container>
docker stop <container>
docker restart <container>
docker kill <container>
docker rm <container>
docker rm -f <container>
docker container prune
```

## 🐞 Troubleshooting

```bash
docker logs <container>
docker logs -f <container>
docker exec -it <container> sh
docker exec -it <container> bash
docker inspect <container>
docker top <container>
docker stats <container>
docker port <container>
docker diff <container>
```

## 💾 Volumes

```bash
docker volume ls
docker volume create <volume>
docker volume inspect <volume>
docker volume rm <volume>
docker volume prune
docker volume prune -a
```

## 🔌 Networks

```bash
docker network ls
docker network create <network>
docker network inspect <network>
docker network connect <network> <container>
docker network disconnect <network> <container>
docker network rm <network>
docker network prune
```

## 🌐 Registry / Docker Hub

```bash
docker login
docker logout
docker search <image>
docker pull <image>
docker tag <image> <username>/<image>:<tag>
docker push <username>/<image>:<tag>
```

## 🧩 Compose

```bash
docker compose up
docker compose up -d
docker compose up --build
docker compose down
docker compose down -v
docker compose ps
docker compose logs -f
docker compose exec <service> sh
docker compose build
docker compose pull
docker compose restart
docker compose config
```

## 🧹 Cleanup

```bash
docker system df
docker container prune
docker image prune
docker network prune
docker volume prune
docker builder prune
docker system prune
docker system prune -a
docker system prune -a --volumes
```

---

# 🧠 Most Important Commands to Memorize

If you're learning Docker, don't try to memorize everything at once. Start with these:

```bash
# Images
docker images
docker pull nginx
docker build -t myapp .
docker rmi <image>

# Containers
docker ps
docker ps -a
docker run -d --name web -p 8080:80 nginx
docker start web
docker stop web
docker rm web

# Debugging
docker logs web
docker logs -f web
docker exec -it web sh
docker inspect web
docker stats web

# Storage
docker volume ls
docker volume create mydata

# Networking
docker network ls
docker network create mynetwork

# Cleanup
docker system df
docker system prune

# Compose
docker compose up -d
docker compose down
docker compose ps
docker compose logs -f
docker compose exec <service> sh
```

---

# ⚠️ Docker Safety Rules

### 1. Be careful with `prune`

Commands such as:

```bash
docker system prune -a
```

and especially:

```bash
docker system prune -a --volumes
```

can delete data you may want to keep.

### 2. Prefer named volumes for persistent application data

For example:

```bash
docker volume create postgres-data
```

then:

```bash
docker run \
  --mount type=volume,src=postgres-data,dst=/var/lib/postgresql/data \
  postgres
```

### 3. Use `--mount` when you want explicit mount configuration

Instead of:

```bash
-v mydata:/data
```

you can use:

```bash
--mount type=volume,src=mydata,dst=/data
```

### 4. Use `.dockerignore`

Avoid unnecessarily sending things such as:

```text
.git
node_modules
.env
*.log
```

to the build context.

### 5. Use specific image tags when reproducibility matters

Instead of:

```bash
docker pull nginx:latest
```

consider using a specific version appropriate for your project:

```bash
docker pull nginx:<specific-tag>
```

---

# 📚 Official Docker Documentation

For the authoritative command reference, use Docker's official CLI documentation. The Docker CLI supports both top-level commands such as `docker run` and object-oriented commands such as `docker container run`. Docker's documentation also notes that `docker build` uses Buildx/BuildKit by default in modern Docker installations.

**Official references to keep bookmarked:**

- Docker CLI
- Docker Images
- Docker Containers
- Docker Volumes
- Docker Networks
- Docker Compose
- Docker Buildx

The corrections and additions above are based on the **official Docker documentation**, including the current CLI reference, container/image references, volume/network commands, Compose commands, Buildx, and cleanup behavior. In particular, Docker documents `--no-cache` for clean builds, recommends `--mount` for explicit mount configuration, and distinguishes `docker volume prune` (anonymous volumes by default) from `docker volume prune -a` (all unused local volumes). ([Docker Documentation][1])

For the official command reference, you can also use [Docker CLI reference](https://docs.docker.com/reference/cli/docker/?utm_source=chatgpt.com), [Docker Compose CLI reference](https://docs.docker.com/reference/cli/docker/compose/?utm_source=chatgpt.com), and [Docker Buildx reference](https://docs.docker.com/reference/cli/docker/buildx/build/?utm_source=chatgpt.com).

[1]: https://docs.docker.com/reference/cli/docker/?utm_source=chatgpt.com "docker | Docker Docs"
