# The Complete Step-by-Step Guide to Docker: Working with Containers

Now that you understand the concepts of images and container architecture, it is time to roll up your sleeves. A container is a portable, standardized unit of software. Your daily life as a developer will involve starting, stopping, inspecting, and managing these containers.

In this tutorial, we will walk through the essential commands you need to control containers from your terminal, from basic lifecycle management to advanced resource limits.

---

## 1. Creating and Starting Containers

The most important command in Docker is `docker run`. It does three things at once: it pulls the image from the internet (if you don't have it), creates the container, and starts it.

**Syntax:** `$ docker run [OPTIONS] IMAGE [COMMAND]`

```bash
docker run -d -p 80:80 --name mywebserver nginx

```

> **Real-World Use Case:**
> You want to test how your HTML/CSS files look on a real web server. Instead of downloading and configuring Nginx on your Mac or Windows machine, you run the command above.
>
> - `-d` (Detached): Runs the container quietly in the background so you can keep typing in your terminal.
> - `--name`: Gives your container a friendly name (`mywebserver`) instead of a random string of numbers.
> - `-p 80:80`: Connects the container's web port to your computer's web port.

### Publishing Ports (Port Mapping)

Containers are completely isolated by default. If a web server is running on port `80` _inside_ the container, your computer cannot see it. You must punch a hole through that isolation using the `-p` (publish) flag.

<img src='https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTqLDmhWAiyHQoKSFUzYZHZZuP4pJuyl331bsDBGUYHDfGvyNXi50Off0o&s=10' >

**Format:** `-p HOST_PORT:CONTAINER_PORT`

```bash
docker run -d -p 8080:80 --name webserver nginx

```

> **Real-World Use Case:**
> You are building a MERN stack app and already have an older project running on port `80`. You can map the new container to port `8080` instead. When you open `http://localhost:8080` in your browser, Docker secretly routes that traffic straight into port `80` of the Nginx container.

---

## 2. Managing the Container Lifecycle

Containers are not meant to run forever. You will frequently start, stop, restart, and delete them as you work.

<img src='https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcRyMZt_Qako1q1uCP6b_gsZ6PwMQhX1BxrXJEGLHVtn_XXr4HPEt87o1MDfNtBXoAod8b5x0P-50jYQoOw' width=500>

### Listing Containers

To see what is currently running on your machine:

```bash
docker ps

```

To see _everything_, including containers that have crashed or been stopped:

```bash
docker ps -a

```

### Starting, Stopping, and Restarting

Just like turning a computer on and off:

```bash
docker stop mywebserver    # Shuts down gracefully
docker start mywebserver   # Wakes it back up
docker restart mywebserver # Reboots it quickly

```

### Deleting Containers

When you are completely done with a container, you must delete it to save hard drive space. (You cannot delete a container while it is running unless you force it).

```bash
docker stop mywebserver
docker rm mywebserver

```

> **Real-World Use Case:**
> You are working on a FastAPI backend. You write some new code and want to test it. You `stop` the current API container, build a new image, run a new container, and when you are happy with the results, you use `docker rm` to delete the old, outdated container.

---

## 3. Inspecting and Debugging

When things go wrong, Docker provides powerful tools to look inside the isolated container to see what is happening.

### Viewing Logs

If your application crashes, the error message is trapped inside the container. You can read the output using the logs command:

```bash
docker logs mywebserver

```

_(Tip: Use `docker logs -f mywebserver` to "follow" the logs live as they happen)._

### Going Inside the Container

Sometimes you need to open a terminal _inside_ the container to check if a file exists or if a database is running.

```bash
docker exec -it mywebserver /bin/bash

```

- `-it`: Makes the session interactive.
- `/bin/bash`: Opens the standard Linux command line inside the container.

### Copying Files

If you need to quickly extract a file from a container to your local computer, or push a file inside:
**Format:** `docker cp CONTAINER:SOURCE DESTINATION`

```bash
docker cp mywebserver:/var/www/html ./local_copy

```

> **Real-World Use Case:**
> Your Generative AI dashboard is failing to generate images. You use `docker logs` and see an error saying "Config file missing." You use `docker exec -it` to step inside the container, realize the JSON file is empty, and then use `docker cp` to copy a backup config file from your Mac directly into the running container to fix it immediately.

---

## 4. Advanced: Resource Management

By default, a Docker container is allowed to use as much of your computer's RAM and CPU as it wants. If you run a heavy database query, it could freeze your entire laptop. You can prevent this by setting hard limits.

<img src='https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT9EWN45K8PWSTdWTMpaGI3ktlBvhcmQdUCzgaTlq_qmXiBVHFlvY5uG7bq&s=10' width=500>

### CPU Limits

If your computer has 4 cores, you can restrict the container to only ever use 1.5 of them:

```bash
docker run --cpus="1.5" -d my_heavy_app

```

### Memory (RAM) Limits

To prevent an application with a memory leak from crashing your laptop, limit its RAM to 512 Megabytes:

```bash
docker run --memory="512m" -d my_database

```

> **Real-World Use Case:**
> You are running an open-source AI model (like a local Llama 3 instance via Ollama) inside a container. AI models are incredibly resource-hungry. If you don't limit it, the container will consume 100% of your computer's RAM and CPU, making your laptop completely unresponsive. By adding `--cpus="2"` and `--memory="4g"`, you ensure the AI model runs smoothly in the background while leaving enough power for you to keep coding in VS Code.

---

## 5. Saving Your Work: Creating Images from Containers

Usually, you build images from a `Dockerfile`. However, if you make a bunch of manual changes inside a running container and want to save that exact state as a new blueprint, you can "commit" it.

```bash
docker commit mywebserver mynewimage

```

> **Real-World Use Case:**
> You are trying to install a very difficult, old C++ library on Linux. You start a clean Ubuntu container, spend 3 hours downloading tools, compiling code, and fixing errors until it finally works. Instead of trying to write a Dockerfile and hoping it works again, you simply `docker commit` the running container. Now you have a perfectly working `mynewimage` you can share with your team.

## Conclusion

Mastering these core commands transforms you from a Docker beginner into a confident developer. You now have the power to start, stop, debug, restrict, and save completely isolated software environments directly from your terminal.
