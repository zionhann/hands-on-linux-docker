# 03-docker-container

## 목표

- 레지스트리에서 받은 이미지로 컨테이너를 띄우고, 컨테이너의 상태(실행 중, 종료됨, 생성됨)를 읽을 수 있다.
- `-p`로 포트를 열어 바깥에서 접속하고, `docker logs`·`docker exec`·`docker stop`으로 실행 중인 컨테이너를 다룰 수 있다.
- 설정은 `-e`·`--env-file`로 바깥에서 넣고, 남겨야 할 파일은 `-v`로 바깥에 둘 수 있다.

## 시작하기 전에

이번 주부터는 **내 컴퓨터(호스트)의 터미널**에서 실습합니다. 1~2주차에 쓰던 `practice` 컨테이너 안에는 docker가 없습니다. 맥은 터미널 앱, 윈도우는 WSL(Ubuntu) 터미널을 씁니다. 이 문서에서 `$`는 호스트 터미널의 프롬프트입니다.

1. Docker Desktop을 켜고 도커가 응답하는지 확인합니다. Client와 Server 버전이 둘 다 나오면 됩니다.

   ```bash
   $ docker version
   ```

2. 크기가 큰 이미지는 **수업 전에** 받아 둡니다. mysql은 600MB쯤 됩니다.

   ```bash
   $ docker pull mysql:8
   $ docker pull ghcr.io/zionhann/hands-on-linux-docker:week3-app
   ```

3. 실습 디렉터리를 만들고 들어갑니다.

   ```bash
   $ mkdir -p ~/docker-lab
   $ cd ~/docker-lab
   ```

## 과제 한눈에 보기

| 과제 | 이미지 | 하는 일 | 다루는 것 | 시간 |
|---|---|---|---|---|
| 1 | hello-world | 첫 컨테이너를 띄우고 상태 읽기 | `run`, `ps -a`, `rm`, 레지스트리 | 8분 |
| 2 | nginx | 포트를 열고 브라우저로 접속 | `-p`, `-d`, `--name`, `logs` | 12분 |
| 3 | mysql | 환경변수로 설정하고 안에 들어가 보기 | `-e`, `exec`, `stop`, `kill` | 15분 |
| 4 | week3-app | 설정 파일로 환경변수 넘기기 | `--env-file`, `tag` | 8분 |
| 5 | nginx | 컨테이너를 지워도 파일 남기기 | 쓰기 층, `-v` | 12분 |

과제 2에서 띄운 `web` 컨테이너는 과제 5에서 다시 씁니다.

---

## 과제 1. hello-world: 첫 컨테이너

컨테이너가 어디서 오고, 실행이 끝나면 어떤 상태로 남는지 봅니다.

### 1-1. 실행하기

```bash
$ docker run hello-world
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
...
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

- 처음 두 줄: 내 컴퓨터에 이미지가 없어서 레지스트리(Docker Hub)에서 받아 왔습니다. `docker run`은 이미지가 없으면 `docker pull`부터 합니다.
- `hello-world:latest`: 이미지 이름은 `저장소:태그`입니다. 태그를 쓰지 않으면 `latest`가 붙습니다.

### 1-2. 받아 온 이미지 보기

```bash
$ docker images
REPOSITORY    TAG       IMAGE ID       CREATED        SIZE
hello-world   latest    ...            ...            ...
```

### 1-3. 끝난 컨테이너의 상태 보기

```bash
$ docker ps
CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES

$ docker ps -a
CONTAINER ID   IMAGE         COMMAND    CREATED          STATUS                      PORTS   NAMES
3f1c2a9b8d7e   hello-world   "/hello"   10 seconds ago   Exited (0) 9 seconds ago            quirky_turing
```

- `docker ps`는 실행 중인 컨테이너만 보여 줍니다. 비어 있습니다.
- `docker ps -a`는 끝난 것까지 보여 줍니다. 메시지를 찍고 끝난 컨테이너가 **종료됨**(`Exited (0)`)으로 남아 있습니다. 끝나도 저절로 지워지지 않습니다.
- 이름을 정하지 않으면 도커가 아무 이름(`quirky_turing`)이나 붙입니다.
- 목록에 1주차부터 쓰던 `practice`도 보입니다. 지금까지 쓰던 실습 환경도 컨테이너였습니다.

### 1-4. 한 번 더 실행하기

```bash
$ docker run hello-world
$ docker ps -a
```

- 이번에는 받아 오는 줄이 없습니다. 이미지가 이미 있기 때문입니다.
- hello-world 컨테이너가 두 개가 됐습니다. 이미지 하나로 컨테이너를 여러 개 만들 수 있습니다. 2주차에 `main.py` 하나로 프로세스를 여러 번 띄운 것과 같습니다.

### 1-5. 컨테이너 지우기

```bash
$ docker rm quirky_turing        # 이름 또는 ID 앞 몇 글자
$ docker ps -a
$ docker images
```

- 컨테이너는 사라졌고, 이미지는 그대로 있습니다.
- 남은 hello-world 컨테이너도 같은 방법으로 지웁니다.

> 실행할 때 `--rm`을 붙이면 끝나는 순간 자동으로 지워집니다: `docker run --rm hello-world`

---

## 과제 2. nginx: 포트를 열어야 닿는다

nginx는 웹 서버이고, 컨테이너 안에서 **80번** 포트로 요청을 기다립니다.

### 2-1. 포트를 열지 않고 띄우기

`-d`는 백그라운드로 실행(2주차의 `&`), `--name`은 컨테이너에 이름을 붙이는 옵션입니다.

```bash
$ docker run -d --name web nginx:1.27
$ docker ps
CONTAINER ID   IMAGE        COMMAND                  CREATED         STATUS         PORTS     NAMES
a58770701921   nginx:1.27   "/docker-entrypoint.…"   3 seconds ago   Up 2 seconds   80/tcp    web
```

- `-d` 덕분에 프롬프트가 바로 돌아왔고, 상태는 **실행 중**(`Up`)입니다.

### 2-2. 접속해 보기: 실패

브라우저에서 `http://localhost`를 엽니다. 연결할 수 없다고 나옵니다. 터미널에서도 확인합니다.

```bash
$ curl localhost
curl: (7) Failed to connect to localhost port 80 after 0 ms: Couldn't connect to server
```

- `curl: (7)`은 2주차에 본 "그 포트에서 기다리는 프로세스가 없다"는 뜻입니다.
- nginx가 붙잡은 것은 **컨테이너**의 80번이고, 내가 두드린 것은 **호스트**의 80번입니다. 컨테이너는 자기만의 네트워크를 가지므로 `localhost`가 둘입니다.
- `PORTS` 열의 `80/tcp`에 화살표(`->`)가 없습니다. 바깥과 이어지지 않았다는 뜻입니다.

```bash
$ docker rm -f web               # -f: 실행 중이어도 멈추고 지운다
```

### 2-3. -p로 포트를 잇고 다시 띄우기

`-p 호스트포트:컨테이너포트`는 호스트의 포트와 컨테이너의 포트를 잇습니다.

```bash
$ docker run -d --name web -p 8080:80 nginx:1.27
$ docker ps
CONTAINER ID   IMAGE        ...   STATUS         PORTS                                     NAMES
3c9e1f0a2b4d   nginx:1.27   ...   Up 2 seconds   0.0.0.0:8080->80/tcp, [::]:8080->80/tcp   web
```

- 브라우저에서 `http://localhost:8080`을 열면 **Welcome to nginx!** 페이지가 보입니다.
- `0.0.0.0:8080->80/tcp`: 호스트 8080번으로 온 요청을 컨테이너 80번으로 보낸다는 뜻입니다.
- 옵션은 이미지 이름보다 **앞**에 씁니다. 뒤에 쓰면 컨테이너 안에서 실행할 명령으로 넘어갑니다.

### 2-4. 로그 보기

브라우저에서 몇 번 새로고침한 뒤 로그를 봅니다.

```bash
$ docker logs web
...
172.17.0.1 - - [14/Dec/2026:01:30:12 +0000] "GET / HTTP/1.1" 200 615 "-" "Mozilla/5.0 ..."
172.17.0.1 - - [14/Dec/2026:01:30:12 +0000] "GET /favicon.ico HTTP/1.1" 404 153 "http://localhost:8080/" "Mozilla/5.0 ..."
```

- 새로고침한 만큼 줄이 쌓입니다.
- 2주차에는 백그라운드 서버의 로그를 `> server.log 2>&1`로 파일에 모았습니다. 컨테이너에서는 도커가 stdout(1번)과 stderr(2번)를 모아 두고 `docker logs`로 보여 줍니다.
- `/favicon.ico`는 브라우저가 탭 아이콘을 찾으려고 스스로 보낸 요청입니다. 파일이 없어서 `404`입니다.
- 요청 주소가 `127.0.0.1`이 아니라 `172.17.0.1`입니다. 컨테이너 입장에서는 바깥(호스트 쪽)에서 온 요청입니다.

로그를 띄워 둔 채 따라가려면 `-f`를 붙입니다. `Ctrl+C`로 빠져나와도 컨테이너는 계속 돕니다.

```bash
$ docker logs -f web
```

### 2-5. 같은 호스트 포트로 하나 더 띄우기: 실패

```bash
$ docker run -d --name web2 -p 8080:80 nginx:1.27
019c838b9975...
docker: Error response from daemon: ... Bind for 0.0.0.0:8080 failed: port is already allocated
```

- 2주차의 `address already in use`와 같습니다. 호스트의 8080번은 이미 `web`이 쓰고 있습니다.
- 에러 전에 컨테이너 ID가 먼저 나왔습니다. `docker run`은 컨테이너를 **만들고**(create) **시작하는**(start) 두 단계인데, 만들기는 됐고 시작에서 실패했다는 뜻입니다.

```bash
$ docker ps -a                   # 일부 열 생략
NAMES   STATUS
web2    Created
web     Up 3 minutes
```

- `web2`는 **생성됨**(`Created`) 상태로 남았습니다.

### 2-6. 호스트 포트를 바꿔서 띄우기

```bash
$ docker rm web2
$ docker run -d --name web2 -p 8081:80 nginx:1.27
```

- `localhost:8080`과 `localhost:8081`이 둘 다 열립니다.
- 두 컨테이너 모두 안쪽은 80번인데 충돌하지 않습니다. 컨테이너마다 네트워크가 따로이기 때문입니다. 겹치면 안 되는 것은 **호스트 쪽** 포트입니다.

```bash
$ docker rm -f web2
```

`web`은 과제 5에서 다시 쓰니 지우지 않고 둡니다.

---

## 과제 3. mysql: 설정은 -e로 넣는다

mysql은 데이터베이스 서버이고, 처음 띄울 때 관리자(root) 비밀번호가 필요합니다.

### 3-1. 설정 없이 띄우기: 바로 꺼짐

```bash
$ docker run -d --name db mysql:8
$ docker ps -a                   # 일부 열 생략
NAMES   STATUS
db      Exited (1) 5 seconds ago
```

- 실행하자마자 **종료됨**이 됐고, 종료 코드가 0이 아닙니다(실패).

### 3-2. 로그에서 이유 찾기

```bash
$ docker logs db
... [ERROR] [Entrypoint]: Database is uninitialized and password option is not specified
    You need to specify one of the following as an environment variable:
    - MYSQL_ROOT_PASSWORD
    - MYSQL_ALLOW_EMPTY_PASSWORD
    - MYSQL_RANDOM_ROOT_PASSWORD
```

- 꺼진 컨테이너의 로그도 남아 있습니다.
- 비밀번호를 **환경변수**로 알려 달라고 합니다.

```bash
$ docker rm db
```

### 3-3. -e로 환경변수를 넣고 띄우기

`-e 이름=값`은 컨테이너에 환경변수를 하나 넣습니다. 1주차에 셸이 `export`한 환경변수가 자식 프로세스에게 복사된다고 했습니다. 여기서는 도커가 부모 역할을 합니다.

```bash
$ docker run -d --name db -e MYSQL_ROOT_PASSWORD=study1234 -e MYSQL_DATABASE=study mysql:8
```

- `MYSQL_ROOT_PASSWORD`: root 비밀번호
- `MYSQL_DATABASE`: 처음 띄울 때 만들 데이터베이스 이름

### 3-4. 준비될 때까지 로그 따라가기

mysql은 준비하는 데 10~20초 걸립니다.

```bash
$ docker logs -f db
...
... [System] [MY-010931] [Server] /usr/sbin/mysqld: ready for connections. ... port: 3306 ...
```

- `port: 3306`이 붙은 `ready for connections`가 나오면 `Ctrl+C`로 빠져나옵니다. 그 전에도 `ready for connections`가 한 번 나오는데, 초기 설정용 임시 서버입니다.
- 같은 이미지인데 설정 하나로 꺼지던 컨테이너가 돌기 시작했습니다. 이미지는 그대로 두고 설정은 실행할 때 바깥에서 넣습니다.

### 3-5. exec로 컨테이너 안에서 mysql 클라이언트 실행하기

`docker exec`는 실행 중인 컨테이너 안에서 명령을 하나 더 실행합니다. `-it`는 키보드 입력과 터미널을 연결합니다.

```bash
$ docker exec -it db mysql -uroot -p
Enter password:                  # study1234 (화면에 보이지 않음)
mysql> SHOW DATABASES;
+--------------------+
| Database           |
+--------------------+
| information_schema |
| mysql              |
| performance_schema |
| study              |
| sys                |
+--------------------+
mysql> exit
```

- `-e`로 넣은 `study`가 만들어져 있습니다.
- `-p`로 포트를 열지 않았는데 접속됐습니다. 클라이언트도 컨테이너 **안**에서 실행됐기 때문입니다.
- `exit`로 나와도 서버(mysqld)는 계속 돕니다. 끝난 것은 `exec`로 띄운 클라이언트뿐입니다.

환경변수는 컨테이너 안에서도 확인할 수 있습니다.

```bash
$ docker exec db printenv MYSQL_DATABASE
study
```

- 비밀번호를 명령줄에 직접 쳤기 때문에 셸 기록(`history`)과 `docker inspect db`에 남습니다. 과제 4에서 파일로 넘기는 방법을 봅니다.

### 3-6. docker stop으로 끄기

```bash
$ docker stop db
$ docker logs --tail 3 db
...
... [System] [MY-010910] [Server] /usr/sbin/mysqld: Shutdown complete ...
$ docker ps -a                   # 일부 열 생략
NAMES   STATUS
db      Exited (0) 3 seconds ago
```

- `docker stop`은 컨테이너의 첫 프로세스에 `SIGTERM`을 보냅니다. 2주차의 `kill <PID>`와 같습니다.
- mysql이 뒷정리를 하고(`Shutdown complete`) 종료 코드 0으로 끝났습니다.
- 10초 안에 끝나지 않으면 도커가 `SIGKILL`을 보냅니다.

### 3-7. 다시 켜고 docker kill로 끄기

```bash
$ docker start db
$ docker kill db
$ docker ps -a                   # 일부 열 생략
NAMES   STATUS
db      Exited (137) 2 seconds ago
```

- 종료된 컨테이너는 `docker start`로 다시 켤 수 있습니다.
- `docker kill`은 `SIGKILL`을 보냅니다. 2주차의 `kill -9`처럼 뒷정리 없이 바로 끝납니다. 로그에 `Shutdown complete`가 없습니다.
- `137 = 128 + 9`. 9는 `SIGKILL`의 번호입니다.
- 데이터베이스를 `kill`로 끄면 쓰던 데이터가 정리되지 않은 채 끝날 수 있습니다. 평소에는 `stop`을 씁니다.

```bash
$ docker rm db
```

---

## 과제 4. week3-app: 설정 파일을 --env-file로

`week3-app`은 이 수업용으로 만든 작은 FastAPI 서버입니다. `/hello`는 환경변수 `GREETING`을 읽어 인사합니다(없으면 `Hello`).

### 4-1. 짧은 이름 붙이기

```bash
$ docker tag ghcr.io/zionhann/hands-on-linux-docker:week3-app week3-app
$ docker images
```

- `docker tag`는 이미지를 복사하지 않고 이름표만 하나 더 붙입니다. 두 이름의 `IMAGE ID`가 같습니다.
- `ghcr.io`는 GitHub 레지스트리의 주소입니다. Docker Hub 이미지(`nginx`, `mysql`)는 이 부분이 생략된 것입니다.

### 4-2. .env 파일 만들기

```bash
$ echo 'GREETING=안녕' > .env
$ chmod 600 .env
```

- 값이 많거나 비밀인 설정은 명령줄에 치지 않고 파일로 넘깁니다. 명령줄에 친 값은 셸 기록에 남습니다.
- `chmod 600`: 나만 읽고 쓸 수 있게 합니다(1주차 권한).

### 4-3. --env-file로 띄우고 확인하기

```bash
$ docker run -d --name app -p 9000:8000 --env-file .env week3-app
$ curl localhost:9000/hello
{"message":"안녕"}
$ docker exec app printenv GREETING
안녕
```

- `.env`에 적힌 줄이 모두 컨테이너의 환경변수가 됩니다.

### 4-4. .env를 고치고 재시작하기: 그대로

```bash
$ echo 'GREETING=Bonjour' > .env
$ docker restart app
$ curl localhost:9000/hello
{"message":"안녕"}
```

- 응답이 바뀌지 않습니다. 환경변수는 컨테이너를 **만들 때** 정해집니다.

### 4-5. 다시 만들어서 확인하기

```bash
$ docker rm -f app
$ docker run -d --name app -p 9000:8000 --env-file .env week3-app
$ curl localhost:9000/hello
{"message":"Bonjour"}
```

- `.env`는 이미지에 들어가지 않고, Git에도 올리지 않습니다(`.gitignore`).
- 다음 주 클라우드 배포에서도 이미지는 그대로 두고 환경변수만 따로 넣습니다.

### 4-6. 컨테이너 안의 프로세스 보기

```bash
$ docker exec app ps -ef
UID          PID    PPID  C STIME TTY          TIME CMD
app            1       0  0 01:40 ?        00:00:00 /usr/local/bin/python3.12 /usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8000
app            7       0  0 01:41 ?        00:00:00 ps -ef
```

- 프로세스가 둘뿐입니다. 서버(uvicorn)와 방금 실행한 `ps`입니다. 내 컴퓨터에는 수백 개가 돌지만, 컨테이너 안에서는 자기 프로세스만 보입니다.

```bash
$ docker rm -f app
```

---

## 과제 5. nginx: 지우면 사라지는 것, 남기는 법

과제 2의 `web`(`-p 8080:80`)이 떠 있는 상태에서 시작합니다. 지웠다면 다시 띄웁니다.

```bash
$ docker run -d --name web -p 8080:80 nginx:1.27
```

nginx는 컨테이너 안의 `/usr/share/nginx/html/index.html`을 보여 줍니다.

### 5-1. 컨테이너 안에서 페이지 고치기

```bash
$ docker exec web sh -c 'echo "<meta charset=utf-8><h1>컨테이너 안에서 고쳤다</h1>" > /usr/share/nginx/html/index.html'
```

- 브라우저에서 `localhost:8080`을 새로고침하면 바뀐 페이지가 보입니다.

### 5-2. 지우고 다시 만들기: 원래대로

```bash
$ docker rm -f web
$ docker run -d --name web -p 8080:80 nginx:1.27
```

- 새로고침하면 다시 **Welcome to nginx!** 입니다.
- 이미지는 읽기 전용입니다. 실행 중에 바꾼 파일은 **그 컨테이너의 쓰기 층**에 쌓입니다. 컨테이너를 지우면 쓰기 층도 함께 사라지고, 새 컨테이너는 바뀌지 않은 이미지에서 시작합니다.
- 지우지 않고 `docker restart`만 했다면 고친 페이지는 남아 있습니다. 같은 컨테이너이기 때문입니다.
- 운영 서버는 배포할 때마다 컨테이너를 새로 만듭니다. 남겨야 할 파일을 컨테이너 안에 두면 배포할 때마다 사라집니다.

### 5-3. 호스트에 페이지 만들기

```bash
$ mkdir html
$ echo '<meta charset=utf-8><h1>내 컴퓨터에서 만든 페이지</h1>' > html/index.html
```

### 5-4. -v로 폴더를 붙여서 띄우기

`-v 호스트경로:컨테이너경로`는 호스트의 폴더를 컨테이너의 폴더 자리에 붙입니다(바인드 마운트). 1주차에 본 마운트와 같습니다.

```bash
$ docker rm -f web
$ docker run -d --name web -p 8080:80 -v "$PWD/html:/usr/share/nginx/html" nginx:1.27
```

- `localhost:8080`에 내 페이지가 보입니다.
- `-p`와 마찬가지로 앞이 호스트, 뒤가 컨테이너입니다.
- 호스트 경로는 `/`로 시작하는 절대 경로로 씁니다. `$PWD`는 지금 디렉터리의 절대 경로입니다. `html`처럼 이름만 쓰면 호스트 폴더가 아니라 **도커 볼륨**(도커가 관리하는 저장 공간)이 새로 만들어집니다.
- 빈 폴더를 붙이면 원래 있던 `index.html`이 가려져 `403 Forbidden`이 나옵니다. 마운트는 그 자리를 덮습니다.

### 5-5. 호스트에서 고치기

```bash
$ echo '<meta charset=utf-8><h1>호스트에서 고쳤다</h1>' > html/index.html
```

- 새로고침하면 바로 바뀝니다. 컨테이너를 다시 띄울 필요가 없습니다.

### 5-6. 컨테이너 안에서 고치기

```bash
$ docker exec web sh -c 'echo "<meta charset=utf-8><h1>컨테이너에서 고쳤다</h1>" > /usr/share/nginx/html/index.html'
$ cat html/index.html
<meta charset=utf-8><h1>컨테이너에서 고쳤다</h1>
```

- 호스트 파일이 바뀌었습니다. 두 경로가 같은 폴더이기 때문입니다.

### 5-7. 지우고 다시 만들기: 그대로

```bash
$ docker rm -f web
$ docker run -d --name web -p 8080:80 -v "$PWD/html:/usr/share/nginx/html" nginx:1.27
```

- 새로고침해도 마지막에 고친 페이지가 그대로입니다. 파일이 컨테이너가 아니라 호스트에 있기 때문입니다.

```bash
$ docker rm -f web
```

---

## 정리

| 옵션·명령 | 뜻 | 1·2주차와의 연결 |
|---|---|---|
| `docker run` | 컨테이너를 만들고(create) 시작(start) | 2주차 프로세스 실행 |
| `docker ps -a` | 끝난 것까지 컨테이너 목록 | 2주차 `ps -ef` |
| `-d` | 백그라운드로 실행 | 2주차 `&` |
| `--name web` | 컨테이너에 이름 붙이기 | 2주차 PID 대신 부를 이름 |
| `-p 8080:80` | 호스트 8080번 → 컨테이너 80번 | 2주차 포트, `localhost` |
| `docker logs` | stdout·stderr로 나온 로그 보기 | 2주차 `> server.log 2>&1` |
| `docker exec -it` | 실행 중인 컨테이너 안에서 명령 실행 | 1주차 `docker run -it ... practice` |
| `docker stop` / `kill` | `SIGTERM` / `SIGKILL`로 끄기 | 2주차 `kill` / `kill -9` |
| `-e KEY=값` | 환경변수 하나 넣기 | 1주차 `export` |
| `--env-file .env` | 파일에 적힌 환경변수 모두 넣기 | 1주차 `.env` |
| `-v 호스트경로:컨테이너경로` | 호스트 폴더를 컨테이너에 붙이기 | 1주차 마운트 |
| `--rm` | 끝나면 자동으로 지우기 | |

## 뒷정리

```bash
$ docker ps -a
```

- `practice` 말고 남은 컨테이너가 있으면 `docker rm -f <이름>`으로 지웁니다.
- `week3-app` 이미지는 4주차에도 쓰니 지우지 않습니다.
- mysql 이미지는 다시 쓰지 않으니 `docker rmi mysql:8`로 지워도 됩니다.

## 추가 학습 자료

- [Docker 공식 문서: Get started with Docker containers](https://docs.docker.com/learn/paths/get-started-with-docker-containers/)
