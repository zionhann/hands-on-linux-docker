# 02-linux-process

[English](./README.en.md) | 한국어

## 목표

- 실행 중인 서버 프로세스를 찾고, 백그라운드로 보내고, 종료할 수 있다.
- `address already in use` 에러가 나면 그 포트를 잡고 있는 프로세스를 찾을 수 있다.
- `curl`의 실패가 "서버가 없는 것"인지 "서버가 에러로 응답한 것"인지 구분할 수 있다.

## 실습

### 시작하기 전에

- [01-linux-filesystem](../01-linux-filesystem/README.md)에서 쓰던 컨테이너에 들어갑니다.

```bash
$ docker start -ai practice
```

- fork를 원본 저장소와 동기화해서 이번 실습 디렉터리를 받아옵니다.

```bash
$ cd ~/hands-on-linux-docker
$ git checkout main
$ gh repo sync <your-github-username>/hands-on-linux-docker
$ git pull
$ cd 02-linux-process
```

- 이번 실습에 쓰는 `ps`, `ss`, `curl`이 있는지 확인합니다. 1주차에 만든 컨테이너에는 없으니, 하나라도 빠져 있으면 설치하세요.

```bash
$ which ps ss curl
$ sudo apt-get update && sudo apt-get install -y procps iproute2 curl
```

### FastAPI 서버를 띄우고 다루기

<details>
<summary>1. 가상 환경 만들고 패키지 설치하기</summary>

1주차에 한 그대로입니다.

```bash
$ python3 -m venv .venv
$ source .venv/bin/activate
$ pip install -r requirements.txt
```
</details>

<details>
<summary>2. 서버를 실행했더니 터미널이 멈춘다</summary>

```bash
$ uvicorn main:app
INFO:     Started server process [17]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

프롬프트(`$`)가 돌아오지 않습니다. 서버가 터미널을 붙잡고 있는 **포그라운드** 프로세스이기 때문입니다.
`[17]`이 이 프로세스의 번호, **PID**입니다.

`Ctrl+C`를 누르면 서버가 종료되고 프롬프트가 돌아옵니다. `Ctrl+C`는 포그라운드 프로세스에 `SIGINT` **시그널**을 보냅니다.
</details>

<details>
<summary>3. 서버를 켜 둔 채로 다른 명령을 치고 싶다</summary>

터미널 탭을 하나 더 열면 되지만, 서버에 접속해 있거나 컨테이너 안에 있으면 터미널이 하나뿐인 경우가 많습니다. 명령 끝에 `&`를 붙이면 **백그라운드**에서 실행됩니다. 서버 로그가 프롬프트와 섞이지 않도록 1주차에 배운 리다이렉션으로 1번(stdout)과 2번(stderr)을 파일로 보냅니다.

> 1주차에 "로그는 파일 말고 stdout으로"라고 했습니다. 지금은 터미널 하나를 서버와 프롬프트가 같이 쓰니 파일로 보내지만, 3주차에 서버를 컨테이너의 주인 프로세스로 띄우면 `docker logs`가 stdout을 모아 줍니다.

```bash
$ uvicorn main:app > server.log 2>&1 &
[1] 17
```

- `> server.log`: 출력(1번)을 파일로
- `2>&1`: 에러(2번)도 1번과 같은 곳으로
- `&`: 뒤에서 실행

`[1]`은 이 셸 안에서만 통하는 작업(job) 번호, `17`은 시스템 전체에서 통하는 PID입니다. 둘 다 같은 프로세스를 가리키며, `kill %1`과 `kill 17`은 같은 일을 합니다. `jobs`로 이 셸이 띄운 작업을, `ps`로 시스템 전체의 프로세스를 볼 수 있습니다.

```bash
$ jobs
[1]+  Running                 uvicorn main:app > server.log 2>&1 &
$ ps -ef | grep uvicorn
user          17       1  0 02:58 pts/0    00:00:00 /home/user/hands-on-linux-docker/02-linux-process/.venv/bin/python3 .venv/bin/uvicorn main:app
user          23       1  0 02:58 pts/0    00:00:00 grep uvicorn
```

명령줄에 `main.py`가 아니라 `python3 ... uvicorn main:app`이 보입니다. 실행 중인 프로그램은 python이고, `main.py`는 그 프로그램이 불러온 코드이기 때문입니다. `python main.py`를 할 때도 마찬가지입니다. 두 번째 줄은 `grep` 자기 자신입니다. 세 번째 열(`1`)은 부모 프로세스의 PID(**PPID**)입니다. `echo $$`로 지금 셸의 PID를 확인해 보세요.

```bash
$ echo $$
1
```

셸이 PID 1입니다. `docker run`으로 이 컨테이너를 만들 때 처음 실행된 프로세스가 이 셸이고, 지금 띄운 서버를 포함해 컨테이너 안의 모든 프로세스는 이 셸의 자손입니다. 맥이나 일반 리눅스에서는 PID 1이 시스템 전체를 관리하는 프로그램(launchd, systemd)인데, 컨테이너 안에서는 우리 셸이 1번입니다. 컨테이너가 따로 떨어진 세상이라는 증거이고, 3주차에 이 "PID 1"을 다시 만납니다.

> 백그라운드 작업을 다시 앞으로 가져오려면 `fg`, 앞에서 실행 중인 작업을 멈춰 뒤로 보내려면 `Ctrl+Z` 다음 `bg`를 씁니다.
</details>

<details>
<summary>4. 요청은 보냈는데 결과가 다 다르다</summary>

주소가 건물이라면 **포트**는 그 건물의 창구 번호입니다. FastAPI를 띄우고 브라우저에 친 `localhost:8000`의 8000이 포트이고, 서버는 그 창구를 붙잡고(listen) 요청을 기다립니다. 창구가 여러 개라서 한 컴퓨터에서 서버 여러 개가 동시에 돌 수 있습니다.

`curl`은 터미널에서 쓰는 브라우저입니다. `curl`로 서버에 HTTP 요청을 보냅니다. `-i`를 붙이면 응답 헤더도 보입니다.

```bash
$ curl -i localhost:8000/hello
HTTP/1.1 200 OK
server: uvicorn
content-type: application/json

{"message":"Hello"}
```

없는 경로로 요청해 봅니다.

```bash
$ curl -i localhost:8000/nope
HTTP/1.1 404 Not Found
...
{"detail":"Not Found"}
```

다른 포트로 요청해 봅니다.

```bash
$ curl localhost:8001/hello
curl: (7) Failed to connect to localhost port 8001 after 0 ms: Could not connect to server
```

404와 마지막 에러는 무엇이 다를까요? 404는 **서버가 보낸 응답**입니다. 서버는 살아 있고 그 경로만 없습니다.
마지막은 응답 자체가 없습니다. 8001번 포트에서 기다리는(listen) 프로세스가 아무도 없기 때문입니다.

`localhost`는 "지금 이 머신"이라는 뜻입니다. 여기서는 이 컨테이너 자신입니다. 서버 로그에 나오는 `127.0.0.1`도 같은 뜻입니다.
</details>

<details>
<summary>5. [Errno 98] address already in use</summary>

서버가 백그라운드에서 돌고 있는 상태에서 하나를 더 실행해 봅니다.

```bash
$ uvicorn main:app
ERROR:    [Errno 98] error while attempting to bind on address ('127.0.0.1', 8000): [errno 98] address already in use
```

한 포트는 한 프로세스만 붙잡을 수 있습니다. 누가 8000번을 잡고 있는지 `ss`로 찾습니다.

```bash
$ ss -ltnp
State  Recv-Q Send-Q Local Address:Port Peer Address:Port Process
LISTEN 0      2048       127.0.0.1:8000      0.0.0.0:*    users:(("uvicorn",pid=17,fd=6))
```

- `-l`: listen 중인 소켓만, `-t`: TCP만, `-n`: 포트를 숫자로, `-p`: 프로세스 정보까지
- 소켓은 네트워크 연결 하나를 다루는 FD입니다. `Peer Address:Port` 열(`0.0.0.0:*`)은 무시해도 됩니다.

`pid=17`이 8000번의 주인이고, `fd=6`은 그 프로세스가 이 소켓을 6번 FD로 들고 있다는 뜻입니다. 1주차에 "소켓도 FD"라고 했던 것이 이것입니다.

찾은 PID에 `kill`로 시그널을 보냅니다. `kill`은 기본으로 `SIGTERM`(종료해 달라는 요청)을 보냅니다.

```bash
$ kill 17
$ jobs
[1]+  Terminated              uvicorn main:app > server.log 2>&1
$ ss -ltnp
```

8000번이 비었으니 이제 서버를 다시 실행할 수 있습니다.

서버가 어떻게 끝났는지 로그 마지막 두 줄을 봅니다.

```bash
$ tail -2 server.log
INFO:     Application shutdown complete.
INFO:     Finished server process [17]
```

`SIGTERM`을 받은 서버는 뒷정리를 하고 그 기록을 남긴 뒤 끝났습니다. 로그의 `Waiting for application shutdown` 단계에서 FastAPI의 shutdown(lifespan) 코드가 실행됩니다. DB 연결을 닫는 코드 같은 것이 여기서 돕니다.

시그널은 프로세스에게 보내는 번호 붙은 짧은 신호입니다. `kill -9`의 9가 `SIGKILL`의 번호입니다.

> `kill -9 <PID>`는 `SIGKILL`을 보냅니다. 커널이 프로세스를 바로 끝내므로 shutdown 코드가 실행되지 않고, 위의 종료 로그도 한 줄도 남지 않습니다. `SIGTERM`이 안 먹힐 때만 쓰세요.
</details>

<details>
<summary>6. --reload로 실행하면 프로세스가 몇 개일까?</summary>

개발할 때는 코드를 고치면 서버가 저절로 다시 시작되도록 `--reload`를 자주 씁니다. 평소 쓰는 `fastapi dev`가 이 `--reload`를 켠 상태이고, 배포용 `fastapi run`은 끈 상태입니다.

```bash
$ uvicorn main:app --reload > server.log 2>&1 &
$ ps -f
UID          PID    PPID  C STIME TTY          TIME CMD
user           1       0  0 03:14 pts/0    00:00:00 bash
user          17       1  0 03:14 pts/0    00:00:00 .../python3 .venv/bin/uvicorn main:app --reload
user          20      17  0 03:14 pts/0    00:00:00 .../python3 -c from multiprocessing.spawn import spawn_main; ...
user          31       1  0 03:14 pts/0    00:00:00 ps -f
```

`ps -f`는 이 터미널에서 실행한 프로세스를 보여 줍니다. PPID 열을 따라가 보세요. 셸(`1`) → `uvicorn`(`17`) → `20` 순서로 이어집니다.
`17`은 파일을 감시하는 **부모**, `20`은 실제로 요청을 받는 **자식** 서버입니다.

> `multiprocessing.resource_tracker`라는 줄이 하나 더 보일 수 있습니다. 파이썬 내부용 도우미이니 무시해도 됩니다.
> `ps -ef | grep uvicorn`으로는 자식이 보이지 않습니다. 자식의 명령줄에는 `uvicorn`이라는 글자가 없기 때문입니다.

코드를 고친 것처럼 `main.py`의 수정 시각만 바꿔 봅니다.

```bash
$ touch main.py
$ ps -f
```

부모 PID(`17`)는 그대로인데 자식 PID가 바뀝니다(예: `20` → `28`). 서버가 "다시 시작된다"는 것은 부모가 자식을 끝내고 새 자식을 띄운다는 뜻입니다.

이제 부모에게 `SIGTERM`을 보냅니다.

```bash
$ kill 17
$ ps -f
```

자식도 함께 사라집니다. 부모가 종료되면서 자식을 정리했기 때문입니다.
</details>

<details>
<summary>7. 정리하기</summary>

띄워 둔 서버가 남아 있지 않은지 확인합니다.

```bash
$ jobs
$ ss -ltnp
```

`jobs`가 비어 있고 8000번 줄이 없으면 끝입니다. 남아 있다면 `kill %<작업 번호>`로 끄세요.
</details>
