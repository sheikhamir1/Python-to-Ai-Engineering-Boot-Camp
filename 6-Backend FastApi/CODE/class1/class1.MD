# Complete Guide: Install and Run FastAPI Using Miniconda

In the official FastAPI documentation, you will see installation instructions using `uv` and `pip`.

If you are using **Miniconda**, you can still follow the FastAPI documentation without any problem.

In this tutorial, we will use:

```text
Miniconda
   ↓
Conda Environment
   ↓
Python
   ↓
pip
   ↓
FastAPI
   ↓
FastAPI CLI + Uvicorn
   ↓
Your FastAPI Application
```

The important idea is:

> **Conda will manage our Python environment, and pip will install FastAPI inside that environment.**

This is a clean and practical way to use FastAPI with Miniconda.

---

# 1. What are we going to install?

Before starting, let's understand what we need.

We need:

- Miniconda
- Python
- a separate Conda environment
- FastAPI
- FastAPI CLI
- Uvicorn

We will **not** install everything globally.

Instead, we will create a separate environment specifically for learning FastAPI.

Our environment will be called:

```text
fastapi-course
```

So our setup will look like this:

```text
Miniconda
│
└── fastapi-course
      │
      ├── Python
      ├── FastAPI
      ├── FastAPI CLI
      └── Uvicorn
```

---

# 2. Check whether Miniconda is installed

Open your terminal.

### Windows

You can use **Anaconda Prompt** or a terminal where Conda is available.

### macOS / Linux

Open Terminal.

Now type:

```bash
conda --version
```

You should see something similar to:

```text
conda 25.x.x
```

The exact version number doesn't have to be the same.

If you see a Conda version, that means:

> **Conda is installed and available in your terminal.**

---

# 3. Check Python

Now run:

```bash
python --version
```

You might see:

```text
Python 3.13.x
```

Don't worry if this is a different version right now.

We are going to create a separate environment and choose the Python version for that environment.

---

# 4. Why should we create a Conda environment?

You might be wondering:

> "Why can't I just install FastAPI directly?"

You technically can, but it is better to create a separate environment.

Imagine that later you work on several Python projects:

```text
Project A → FastAPI
Project B → Django
Project C → Machine Learning
Project D → Data Science
```

Each project may require different packages or package versions.

If everything is installed into one Python environment, packages can conflict with each other.

Instead, we can create separate environments:

```text
Miniconda
│
├── fastapi-course
├── django-course
├── machine-learning
└── data-science
```

Each environment is isolated.

For this course, we will create:

```text
fastapi-course
```

---

# 5. Create the FastAPI environment

Run:

```bash
conda create -n fastapi-course python=3.13
```

Let's understand this command.

```text
conda create
```

means:

> Create a new Conda environment.

```text
-n fastapi-course
```

means:

> Give the environment the name `fastapi-course`.

And:

```text
python=3.13
```

means:

> Install Python 3.13 inside this environment.

Conda will ask you something like:

```text
Proceed ([y]/n)?
```

Type:

```text
y
```

and press Enter.

Conda will now create the environment.

---

# 6. Activate the environment

Creating an environment doesn't automatically mean that we are using it.

We need to activate it.

Run:

```bash
conda activate fastapi-course
```

Look at your terminal prompt.

You should now see something similar to:

```text
(fastapi-course)
```

For example:

```text
(fastapi-course) C:\Users\Student>
```

or:

```text
(fastapi-course) user@computer:~$
```

This is very important.

When you see:

```text
(fastapi-course)
```

it means:

> **I am currently working inside my FastAPI Conda environment.**

---

# 7. Verify the Python version

Now run:

```bash
python --version
```

You should see:

```text
Python 3.13.x
```

This Python belongs to our new Conda environment.

We can prove that by running:

```bash
python -c "import sys; print(sys.executable)"
```

On Windows, you might see something like:

```text
C:\Users\Student\miniconda3\envs\fastapi-course\python.exe
```

On Linux/macOS, you might see something like:

```text
/home/student/miniconda3/envs/fastapi-course/bin/python
```

Notice the important part:

```text
envs/fastapi-course
```

That tells us that we are using the Python inside our Conda environment.

---

# 8. Do I need to configure PATH manually?

**No.**

This is a common beginner question.

You do not normally need to manually add FastAPI to your PATH.

When you run:

```bash
conda activate fastapi-course
```

Conda prepares the environment for you.

After activation, commands such as:

```bash
python
pip
fastapi
```

can use the programs installed in that environment.

So remember:

```text
conda activate fastapi-course
```

is very important.

You don't need to manually copy FastAPI files into PATH.

---

# 9. Upgrade pip

Now that our Conda environment is active, let's make sure that pip is up to date.

Run:

```bash
python -m pip install --upgrade pip
```

You may be wondering:

> "Why are we using `python -m pip` instead of just `pip`?"

You could use:

```bash
pip install ...
```

but I recommend:

```bash
python -m pip
```

because it explicitly tells Python:

> "Use the pip belonging to this Python."

This is especially useful when a computer has multiple Python installations.

---

# 10. Install FastAPI

Now we are ready to install FastAPI.

The official FastAPI documentation gives the pip installation as:

```bash
pip install "fastapi[standard]"
```

Since we are using Conda, we will use:

```bash
python -m pip install "fastapi[standard]"
```

That's it.

You don't need a special Conda version of FastAPI for this setup.

Remember our structure:

```text
Conda
   ↓
creates and manages the environment

pip
   ↓
installs FastAPI inside that environment
```

So after this command, FastAPI is installed inside:

```text
fastapi-course
```

---

# 11. What does `[standard]` mean?

You may notice:

```bash
"fastapi[standard]"
```

instead of simply:

```bash
fastapi
```

The `standard` part asks FastAPI to install its standard optional dependencies and tooling.

Among other things, this gives us the tools we need for the normal FastAPI development workflow, including the FastAPI command-line interface and Uvicorn server.

So for this course, we will use:

```bash
python -m pip install "fastapi[standard]"
```

---

# 12. Verify that FastAPI was installed

Now let's check it.

Run:

```bash
python -c "import fastapi; print(fastapi.__version__)"
```

If FastAPI is installed correctly, you'll get a version number.

For example:

```text
0.xxx.x
```

The exact version may be different from your instructor's computer.

That's okay.

The important thing is that Python successfully imported FastAPI.

---

# 13. Another way to check FastAPI

You can also run:

```bash
python -m pip show fastapi
```

You should see information similar to:

```text
Name: fastapi
Version: ...
Location: .../envs/fastapi-course/...
```

The `Location` is useful because it confirms that FastAPI is installed inside our:

```text
fastapi-course
```

environment.

---

# 14. Check the FastAPI command

Because we installed:

```bash
fastapi[standard]
```

we should have the FastAPI CLI.

Run:

```bash
fastapi --version
```

You should see FastAPI CLI/version information.

You can also try:

```bash
fastapi --help
```

If you see the help information, your FastAPI command is working.

---

# 15. Check Uvicorn

FastAPI needs a server to actually run our application.

One commonly used server is **Uvicorn**.

Check it with:

```bash
uvicorn --version
```

You should get something like:

```text
Running uvicorn ...
```

with a version number.

At this point, we have successfully installed:

```text
Python
   ↓
FastAPI
   ↓
FastAPI CLI
   ↓
Uvicorn
```

---

# 16. Create your FastAPI project

Now we have finished the installation.

Let's create our first project.

Run:

```bash
mkdir fastapi-project
```

Then enter the directory:

```bash
cd fastapi-project
```

Your project currently looks like:

```text
fastapi-project/
```

---

# 17. Create `main.py`

Inside the `fastapi-project` folder, create a file called:

```text
main.py
```

Put the following code inside it:

```python
from fastapi import FastAPI

app = FastAPI()
```

Let's understand this later in detail.

For now, just understand that:

```python
from fastapi import FastAPI
```

imports FastAPI.

And:

```python
app = FastAPI()
```

creates our FastAPI application.

---

# 18. Run your FastAPI application

Make sure your Conda environment is still active:

```text
(fastapi-course)
```

And make sure you are inside:

```text
fastapi-project
```

Then run:

```bash
fastapi dev
```

FastAPI will start the development server.

You should see information telling you that the server is running at something like:

```text
http://127.0.0.1:8000
```

---

# 19. Open FastAPI in your browser

Open your browser and visit:

```text
http://127.0.0.1:8000
```

At this stage, because we haven't created an API route yet, you may see:

```json
{
  "detail": "Not Found"
}
```

**That is completely normal.**

It does not mean FastAPI is broken.

It simply means:

> "FastAPI is running, but you haven't created an endpoint for `/` yet."

We'll create that endpoint in the next step of the tutorial.

---

# 20. Open the automatic documentation

Now go to:

```text
http://127.0.0.1:8000/docs
```

This is one of the most exciting features of FastAPI.

FastAPI automatically generates interactive API documentation.

You'll see the Swagger UI.

Later, when we create endpoints such as:

```text
GET /
GET /students
POST /students
```

they will appear automatically in this documentation.

---

# 21. Your complete installation is now finished

Let's review everything.

You started with:

```text
Miniconda
```

Then you created:

```text
fastapi-course
```

Then:

```text
Python 3.13
```

Then:

```text
FastAPI
FastAPI CLI
Uvicorn
```

Your setup now looks like:

```text
Miniconda
│
└── fastapi-course
      │
      ├── Python 3.13
      │
      ├── FastAPI
      │
      ├── FastAPI CLI
      │
      └── Uvicorn
             │
             ▼
        fastapi dev
             │
             ▼
      127.0.0.1:8000
             │
             └── /docs
```

---

# 22. The commands you should remember

For the entire installation, these are the important commands:

### Create the environment

```bash
conda create -n fastapi-course python=3.13
```

### Activate it

```bash
conda activate fastapi-course
```

### Check Python

```bash
python --version
```

### Upgrade pip

```bash
python -m pip install --upgrade pip
```

### Install FastAPI

```bash
python -m pip install "fastapi[standard]"
```

### Check FastAPI

```bash
python -c "import fastapi; print(fastapi.__version__)"
```

### Check FastAPI CLI

```bash
fastapi --version
```

### Check Uvicorn

```bash
uvicorn --version
```

### Run your application

```bash
fastapi dev
```

---

# 23. What should you do tomorrow?

You don't need to install FastAPI again.

When you open a new terminal tomorrow, simply do:

```bash
conda activate fastapi-course
```

Then go to your project:

```bash
cd fastapi-project
```

Then:

```bash
fastapi dev
```

That's all.

**Installation is a one-time process.**

Activation is something you normally do whenever you start a new terminal session and want to work on this project.

---

# 24. What if you see `(base)` instead?

Suppose your terminal says:

```text
(base)
```

instead of:

```text
(fastapi-course)
```

That means you are currently inside the Conda `base` environment.

Run:

```bash
conda activate fastapi-course
```

and you should then see:

```text
(fastapi-course)
```

Now you're ready to work with FastAPI.

---

# 25. What if FastAPI cannot be found?

If you run:

```bash
fastapi --version
```

and get an error saying that `fastapi` isn't recognized or found, first check:

```bash
conda activate fastapi-course
```

Then:

```bash
python -m pip show fastapi
```

If FastAPI is not found, install it again:

```bash
python -m pip install "fastapi[standard]"
```

Then try:

```bash
fastapi --version
```

---

# 26. One important thing to remember

You may hear people say:

> "I'm using Conda, so I should install everything with Conda."

That's not quite correct.

Think about it this way:

```text
Conda = environment manager
pip   = Python package installer
```

So this is perfectly reasonable:

```bash
conda create -n fastapi-course python=3.13
conda activate fastapi-course
python -m pip install "fastapi[standard]"
```

Conda created and manages our isolated Python environment.

Then pip installed FastAPI **inside that environment**.

That is the important distinction.

---

# 27. Now we are ready for the official FastAPI tutorial

At this point, your installation is complete.

You have:

```text
✓ Miniconda
✓ Conda environment
✓ Python
✓ pip
✓ FastAPI
✓ FastAPI CLI
✓ Uvicorn
✓ FastAPI development server
✓ Automatic API documentation
```

So when the official FastAPI documentation moves from **installation** to:

```python
from fastapi import FastAPI
```

Since you're using **Miniconda**, you don't need the `uv run` part.

Then start the development server with:

```bash
fastapi dev
```

So the mapping is:

```text
Official documentation:
uv run fastapi dev

Your Conda setup:
fastapi dev
```

Because `fastapi` was installed inside your active Conda environment with:

```bash
python -m pip install "fastapi[standard]"
```

the `fastapi` command is available directly.

You can then open:

```text
http://127.0.0.1:8000
```

and the interactive docs:

```text
http://127.0.0.1:8000/docs
```

**Important:** Make sure your terminal shows:

```text
(fastapi-course)
```

before running `fastapi dev`.

you are ready to follow along.

From here onward, we can follow the official FastAPI tutorial almost line-by-line.

The only difference is that instead of the documentation's `uv` environment setup, **we created our environment with Miniconda**.

Everything after that—`main.py`, `FastAPI()`, routes, path parameters, query parameters, request bodies, Pydantic models, dependency injection, authentication, etc.—can be learned directly from the FastAPI tutorial.

[Official FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/?utm_source=chatgpt.com)
