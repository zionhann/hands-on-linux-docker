# Hands-on Linux & Docker

[English](./README.en.md) | 한국어

Linux와 Docker를 배우는 입문 실습입니다. 과정은 4개 섹션으로 구성됩니다.

1. [Linux 파일시스템](./01-linux-filesystem/README.md)
2. Linux 프로세스
3. Docker 컨테이너
4. Docker 빌드

## 시작하기

모든 실습은 Docker 컨테이너 안에서 진행합니다. 진행 순서는 **fork → 컨테이너 실행 → 컨테이너 안에서 fork 클론 → 실습 → commit & push → pull request 생성**입니다.

### 준비물

- [Docker](https://docs.docker.com/get-docker/)
- GitHub 계정과 `public_repo` 권한을 가진 [personal access token (classic)](https://github.com/settings/tokens). 만료일을 설정하세요 (예: 30일).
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

### 4. git 설정 후 fork 클론하기

```bash
$ git config --global user.name "your-name"
$ git config --global user.email "your-github-username@users.noreply.github.com"
$ git clone https://github.com/<your-github-username>/hands-on-linux-docker.git
$ cd hands-on-linux-docker/01-linux-filesystem
```

이제 [01-linux-filesystem](./01-linux-filesystem/README.md)으로 넘어가세요.
