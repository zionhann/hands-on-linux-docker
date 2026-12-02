# Hands-on Linux & Docker

English | [한국어](./README.md)

This is an elementary tutorial to learn Linux and Docker. The course consists of 4 sections:

1. [Linux filesystem](./01-linux-filesystem/README.en.md)
2. [Linux process](./02-linux-process/README.en.md)
3. Docker container
4. Docker build

## Getting Started

All tutorials run inside a Docker container. The workflow is: **fork → run container → clone your fork inside it → practice → commit & push → open a pull request.**

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- A GitHub account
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

### 4. Log in to GitHub and clone your fork

Log in with the GitHub CLI.

```bash
$ gh auth login
```

Answer the prompts as follows:

- What account do you want to log into? → **GitHub.com**
- What is your preferred protocol for Git operations on this host? → **HTTPS**
- Authenticate Git with your GitHub credentials? → **Yes**
- How would you like to authenticate GitHub CLI? → **Login with a web browser**

When a one-time code (`XXXX-XXXX`) appears, copy it and press Enter. The container has no browser, so you will see a `Failed opening a web browser` message; that is expected. Open https://github.com/login/device in your computer's browser and enter the code, and the login in the terminal continues. A warning that the token is stored in a plain-text file is fine. The login persists across container restarts, and `git push` won't ask for a password afterwards.

> To use a token instead of the browser, create a [personal access token (classic)](https://github.com/settings/tokens) with the `repo`, `read:org`, and `gist` scopes, and choose **Paste an authentication token** at the last prompt.

Check the login, then set up git and clone your fork.

```bash
$ gh auth status
$ git config --global user.name "your-name"
$ git config --global user.email "your-github-username@users.noreply.github.com"
$ git clone https://github.com/<your-github-username>/hands-on-linux-docker.git
$ cd hands-on-linux-docker/01-linux-filesystem
```

Now continue with [01-linux-filesystem](./01-linux-filesystem/README.en.md).