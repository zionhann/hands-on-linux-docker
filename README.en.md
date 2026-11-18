# Hands-on Linux & Docker

English | [한국어](./README.md)

This is an elementary tutorial to learn Linux and Docker. The course consists of 4 sections:

1. [Linux filesystem](./01-linux-filesystem/README.en.md)
2. Linux process
3. Docker container
4. Docker build

## Getting Started

All tutorials run inside a Docker container. The workflow is: **fork → run container → clone your fork inside it → practice → commit & push → open a pull request.**

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- A GitHub account with a [personal access token (classic)](https://github.com/settings/tokens) with the `public_repo` scope. Set an expiration (e.g., 30 days).
- An OpenAI API key

### 1. Fork this repository

Click **Fork** on GitHub. Your fork is where you push; the pull request goes from your fork to this repository.

### 2. Get the practice image

Choose one:

**Option A. Pull from GHCR**

```bash
$ docker pull ghcr.io/zionhann/hands-on-linux-docker:latest
$ docker tag ghcr.io/zionhann/hands-on-linux-docker:latest hands-on-linux
```

**Option B. Build from your fork**

```bash
$ docker build -t hands-on-linux https://github.com/<your-github-username>/hands-on-linux-docker.git
```

### 3. Start the container

```bash
$ docker run -it --name practice hands-on-linux
```

To come back later:

```bash
$ docker start -ai practice
```

### 4. Set up git and clone your fork

```bash
$ git config --global user.name "your-name"
$ git config --global user.email "your-github-username@users.noreply.github.com"
$ git clone https://github.com/<your-github-username>/hands-on-linux-docker.git
$ cd hands-on-linux-docker/01-linux-filesystem
```

Now continue with [01-linux-filesystem](./01-linux-filesystem/README.en.md).