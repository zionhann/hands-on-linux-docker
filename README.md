# Hands-on Linux & Docker

[English](./README.en.md) | 한국어

Linux와 Docker를 배우는 입문 실습입니다. 과정은 4개 섹션으로 구성됩니다.

1. [Linux 파일시스템](./01-linux-filesystem/README.md)
2. [Linux 프로세스](./02-linux-process/README.md)
3. [Docker 컨테이너](./03-docker-container/README.md)
4. Docker 빌드

## 시작하기

모든 실습은 Docker 컨테이너 안에서 진행합니다. 진행 순서는 **fork → 컨테이너 실행 → 컨테이너 안에서 fork 클론 → 실습 → commit & push → pull request 생성**입니다.

### 준비물

- [Docker](https://docs.docker.com/get-docker/)
- GitHub 계정
- OpenAI API 키

### 1. 저장소 fork하기

GitHub에서 **Fork**를 클릭합니다. push는 내 fork로 하고, pull request는 내 fork에서 이 저장소로 보냅니다.

### 2. 실습 이미지 받기

둘 중 하나를 선택하세요.

**옵션 A. GHCR에서 받기**

```bash
$ docker pull ghcr.io/zionhann/hands-on-linux-docker:latest
$ docker tag ghcr.io/zionhann/hands-on-linux-docker:latest hands-on-linux
```

**옵션 B. 내 fork에서 빌드하기**

```bash
$ docker build -t hands-on-linux https://github.com/<your-github-username>/hands-on-linux-docker.git
```

### 3. 컨테이너 실행하기

```bash
$ docker run -it --name practice hands-on-linux
```

나중에 다시 들어오려면:

```bash
$ docker start -ai practice
```

### 4. GitHub 로그인 후 fork 클론하기

GitHub CLI로 로그인합니다.

```bash
$ gh auth login
```

질문에는 이렇게 답하세요.

- What account do you want to log into? → **GitHub.com**
- What is your preferred protocol for Git operations on this host? → **HTTPS**
- Authenticate Git with your GitHub credentials? → **Yes**
- How would you like to authenticate GitHub CLI? → **Login with a web browser**

화면에 일회용 코드(`XXXX-XXXX`)가 나오면 복사한 뒤 Enter를 누르세요. 컨테이너에는 브라우저가 없어서 `Failed opening a web browser` 메시지가 나오지만 정상입니다. 내 컴퓨터의 브라우저에서 https://github.com/login/device 를 열고 코드를 입력하면 터미널의 로그인이 이어집니다. 토큰이 평문 파일에 저장된다는 경고가 나와도 괜찮습니다. 로그인은 컨테이너를 다시 시작해도 유지되고, 이후 `git push`도 비밀번호를 묻지 않습니다.

> 브라우저 대신 토큰을 쓰려면 `repo`, `read:org`, `gist` 권한을 가진 [personal access token (classic)](https://github.com/settings/tokens)을 만들고, 마지막 질문에서 **Paste an authentication token**을 고르세요.

로그인을 확인한 뒤 git을 설정하고 fork를 클론합니다.

```bash
$ gh auth status
$ git config --global user.name "your-name"
$ git config --global user.email "your-github-username@users.noreply.github.com"
$ git clone https://github.com/<your-github-username>/hands-on-linux-docker.git
$ cd hands-on-linux-docker/01-linux-filesystem
```

이제 [01-linux-filesystem](./01-linux-filesystem/README.md)으로 넘어가세요.
