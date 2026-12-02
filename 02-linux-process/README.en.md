# 02-linux-process

English | [한국어](./README.md)

## Goals

- Find a running server process, send it to the background, and stop it.
- When you see `address already in use`, find the process holding that port.
- Tell whether a failed `curl` means "no server there" or "the server answered with an error".

## Tutorial

### Before you start

- Enter the container you used in [01-linux-filesystem](../01-linux-filesystem/README.en.md).

```bash
$ docker start -ai practice
```

- Sync your fork with the original repository to get this tutorial's directory.

```bash
$ cd ~/hands-on-linux-docker
$ git checkout main
$ gh repo sync <your-github-username>/hands-on-linux-docker
$ git pull
$ cd 02-linux-process
```

- Check that `ps`, `ss`, and `curl` are available. The container you made in week 1 doesn't have them, so install them if any is missing.

```bash
$ which ps ss curl
$ sudo apt-get update && sudo apt-get install -y procps iproute2 curl
```

### Run and manage a FastAPI server

<details>
<summary>1. Create a virtual environment and install packages</summary>

Same as week 1.

```bash
$ python3 -m venv .venv
$ source .venv/bin/activate
$ pip install -r requirements.txt
```
</details>

<details>
<summary>2. The terminal freezes after starting the server</summary>

```bash
$ uvicorn main:app
INFO:     Started server process [17]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

The prompt (`$`) doesn't come back, because the server is a **foreground** process holding the terminal.
`[17]` is this process's number, its **PID**.

Press `Ctrl+C` to stop the server and get the prompt back. `Ctrl+C` sends the `SIGINT` **signal** to the foreground process.
</details>

<details>
<summary>3. I want to keep the server running and type other commands</summary>

You could open another terminal tab, but when you're logged into a server or inside a container you often have only one terminal. Add `&` to run a command in the **background**. To keep server logs from mixing with your prompt, redirect FD 1 (stdout) and FD 2 (stderr) to a file, as you learned in week 1.

> In week 1 the rule was "logs go to stdout, not files". Here the server and your prompt share one terminal, so the logs go to a file. In week 3, when the server runs as the container's main process, `docker logs` collects its stdout for you.

```bash
$ uvicorn main:app > server.log 2>&1 &
[1] 17
```

- `> server.log`: send output (FD 1) to a file
- `2>&1`: send errors (FD 2) to the same place as FD 1
- `&`: run in the background

`[1]` is a job number that only means something inside this shell, and `17` is the PID, which works system-wide. Both point to the same process: `kill %1` and `kill 17` do the same thing. `jobs` lists the jobs this shell started; `ps` lists processes across the system.

```bash
$ jobs
[1]+  Running                 uvicorn main:app > server.log 2>&1 &
$ ps -ef | grep uvicorn
user          17       1  0 02:58 pts/0    00:00:00 /home/user/hands-on-linux-docker/02-linux-process/.venv/bin/python3 .venv/bin/uvicorn main:app
user          23       1  0 02:58 pts/0    00:00:00 grep uvicorn
```

The command line shows `python3 ... uvicorn main:app`, not `main.py`. The running program is python, and `main.py` is code that program loaded. The same is true when you run `python main.py`. The second line is `grep` itself. The third column (`1`) is the parent's PID (**PPID**). Run `echo $$` to see your shell's PID.

```bash
$ echo $$
1
```

Your shell is PID 1. It's the first process started when `docker run` created this container, and every process in the container, including the server you just started, descends from it. On a Mac or a regular Linux machine, PID 1 is the program that manages the whole system (launchd, systemd), but inside the container your shell is number 1. That's evidence the container is a world of its own, and you'll meet this "PID 1" again in week 3.

> Use `fg` to bring a background job to the foreground, and `Ctrl+Z` then `bg` to pause a foreground job and send it to the background.
</details>

<details>
<summary>4. Every request gives a different result</summary>

If an address is a building, a **port** is a counter number in that building. The 8000 in `localhost:8000`, which you typed into a browser after starting FastAPI, is a port. The server holds that counter (listens) and waits for requests. Because there are many counters, one computer can run many servers at once.

`curl` is a browser for the terminal. Send HTTP requests with `curl`. `-i` shows the response headers too.

```bash
$ curl -i localhost:8000/hello
HTTP/1.1 200 OK
server: uvicorn
content-type: application/json

{"message":"Hello"}
```

Request a path that doesn't exist.

```bash
$ curl -i localhost:8000/nope
HTTP/1.1 404 Not Found
...
{"detail":"Not Found"}
```

Request a different port.

```bash
$ curl localhost:8001/hello
curl: (7) Failed to connect to localhost port 8001 after 0 ms: Could not connect to server
```

How is the 404 different from the last error? The 404 is a **response the server sent**. The server is alive; only that path is missing.
The last one has no response at all, because no process is listening on port 8001.

`localhost` means "this machine". Here, that is this container. The `127.0.0.1` in the server log means the same thing.
</details>

<details>
<summary>5. [Errno 98] address already in use</summary>

With the server still running in the background, start another one.

```bash
$ uvicorn main:app
ERROR:    [Errno 98] error while attempting to bind on address ('127.0.0.1', 8000): [errno 98] address already in use
```

Only one process can hold a port. Find who holds port 8000 with `ss`.

```bash
$ ss -ltnp
State  Recv-Q Send-Q Local Address:Port Peer Address:Port Process
LISTEN 0      2048       127.0.0.1:8000      0.0.0.0:*    users:(("uvicorn",pid=17,fd=6))
```

- `-l`: listening sockets only, `-t`: TCP only, `-n`: numeric ports, `-p`: show the process
- A socket is an FD that handles one network connection. You can ignore the `Peer Address:Port` column (`0.0.0.0:*`).

`pid=17` owns port 8000, and `fd=6` means that process holds this socket as FD 6. This is what "a socket is an FD too" meant in week 1.

Send a signal to that PID with `kill`. By default, `kill` sends `SIGTERM` (a request to terminate).

```bash
$ kill 17
$ jobs
[1]+  Terminated              uvicorn main:app > server.log 2>&1
$ ss -ltnp
```

Port 8000 is free, so you can start the server again.

Check how the server ended by looking at the last two lines of its log.

```bash
$ tail -2 server.log
INFO:     Application shutdown complete.
INFO:     Finished server process [17]
```

On `SIGTERM`, the server cleaned up and logged it before exiting. FastAPI's shutdown (lifespan) code runs at the `Waiting for application shutdown` step; code that closes a database connection, for example, runs here.

A signal is a short numbered message sent to a process. The 9 in `kill -9` is the number of `SIGKILL`.

> `kill -9 <PID>` sends `SIGKILL`. The kernel ends the process immediately, so the shutdown code never runs and none of the shutdown lines above are written. Use it only when `SIGTERM` doesn't work.
</details>

<details>
<summary>6. How many processes does --reload start?</summary>

During development, `--reload` is often used so the server restarts by itself when you change the code. The `fastapi dev` command you may already use has `--reload` on, and `fastapi run`, meant for deployment, has it off.

```bash
$ uvicorn main:app --reload > server.log 2>&1 &
$ ps -f
UID          PID    PPID  C STIME TTY          TIME CMD
user           1       0  0 03:14 pts/0    00:00:00 bash
user          17       1  0 03:14 pts/0    00:00:00 .../python3 .venv/bin/uvicorn main:app --reload
user          20      17  0 03:14 pts/0    00:00:00 .../python3 -c from multiprocessing.spawn import spawn_main; ...
user          31       1  0 03:14 pts/0    00:00:00 ps -f
```

`ps -f` shows the processes started from this terminal. Follow the PPID column: shell (`1`) → `uvicorn` (`17`) → `20`.
`17` is the **parent** that watches files, and `20` is the **child** server that actually handles requests.

> You may see one more line, `multiprocessing.resource_tracker`. It's an internal Python helper; you can ignore it.
> `ps -ef | grep uvicorn` doesn't show the child, because the child's command line doesn't contain the word `uvicorn`.

Change only the modification time of `main.py`, as if you edited the code.

```bash
$ touch main.py
$ ps -f
```

The parent PID (`17`) stays the same, but the child PID changes (for example `20` → `28`). "The server restarts" means the parent ends its child and starts a new one.

Now send `SIGTERM` to the parent.

```bash
$ kill 17
$ ps -f
```

The child disappears too, because the parent cleaned up its child as it exited.
</details>

<details>
<summary>7. Clean up</summary>

Check that no server is left running.

```bash
$ jobs
$ ss -ltnp
```

If `jobs` is empty and there's no line for port 8000, you're done. Otherwise stop it with `kill %<job number>`.
</details>
