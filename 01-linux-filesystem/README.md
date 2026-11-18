# 01-linux-filesystem

[English](./README.en.md) | 한국어

## 목표

Linux 명령줄 인터페이스(CLI) 작업에 익숙해지기

## 실습

### 시작하기 전에

- [시작하기](../README.md#시작하기)를 먼저 마치세요. 컨테이너 안에서 `hands-on-linux-docker/01-linux-filesystem` 디렉터리에 있어야 합니다.
- 이 실습에는 OpenAI API 키가 필요합니다.
- 작업용 브랜치를 만드세요. 이 실습의 모든 commit은 이 브랜치에 쌓입니다.

```bash
$ git checkout -b <your-github-username>/01-linux-filesystem
```

### 가상 환경에서 Python 앱 실행하기

<details>
<summary>1. 가상 환경 만들고 활성화하기</summary>

#### 1-1. 현재 디렉터리에 `.venv` 가상 환경 만들기

```bash
$ python3 -m venv .venv
$ ls
```

```bash
CLAUDE.md  README.en.md  README.md  app.py
```

`.`으로 시작하는 파일은 기본적으로 숨겨져 있어서 `.venv`가 보이지 않을 수 있습니다.  
숨김 파일을 보려면 `ls -a` 명령을 사용하세요.

```bash
$ ls -a
```

```bash
.  ..  .gitignore  .venv  CLAUDE.md  README.en.md  README.md  app.py
```

#### 1-2. 가상 환경 활성화하기

```bash
$ source .venv/bin/activate
```
</details>

<details>
<summary>2. 앱 실행해 보기</summary>

명령줄 인자로 프롬프트를 전달합니다.

```bash
$ python3 app.py "Hello, world!"
```

에러 메시지가 나올 수 있습니다. **당황하지 말고(DON'T PANIC)** 에러 메시지를 꼼꼼히 읽고 고쳐 보세요. 예를 들어 다음과 같은 에러가 나올 수 있습니다.

#### 2-1. ModuleNotFoundError: No module named 'openai'

앱이 사용하는 `openai` 패키지가 가상 환경에 설치되어 있지 않다는 뜻입니다.
`pip` 명령으로 패키지를 설치해 보세요.

```bash
$ pip install openai
```

다른 가상 환경에서도 같은 패키지를 쉽게 설치할 수 있도록, 설치한 패키지를 `requirements.txt`로 관리합니다.

`touch`로 파일을 만듭니다.

```bash
$ touch requirements.txt
```

`>>`로 파일 끝에 문자열을 추가할 수 있습니다. 파일을 덮어쓰려면 `echo "openai" > requirements.txt`를 사용하세요.

```bash
$ echo "openai" >> requirements.txt
```

`cat <파일명>`으로 파일 내용을 확인합니다. `-n` 옵션을 붙이면 줄 번호가 표시됩니다.

```bash
$ cat -n requirements.txt
     1	openai
```

패키지 버전을 고정하고 싶다면 freeze하세요.

```bash
$ pip freeze > requirements.txt
```

이제 `requirements.txt`로 패키지를 설치할 수 있습니다.

```bash
$ pip install -r requirements.txt
```

#### 2-2. AttributeError: module 'os' has no attribute 'getenw'. Did you mean: 'getenv'?

이 에러는 `app.py`에 오타가 있다는 뜻입니다. `vim`으로 고쳐 봅시다.

```bash
$ vim app.py
```

`i`를 눌러 편집 모드로 들어가 고친 뒤, `Esc`를 누르고 `:wq`를 입력하면 저장하고 종료합니다.

오타를 고친 뒤 변경 사항을 commit합니다.

```bash
$ git add .
$ git commit -m "fix: os.getenv spelling"
```
</details>

<details>
<summary>3. 환경 변수 설정하기</summary>

오타를 고친 뒤에도 앱을 실행하면 다음 에러가 나옵니다.

```bash
openai.OpenAIError: Missing credentials. Please pass an `api_key`, `workload_identity`, `admin_api_key`, or set the `OPENAI_API_KEY` or `OPENAI_ADMIN_KEY` environment variable.
```

`app.py`가 `os.getenv()`로 환경 변수를 읽는데, 아직 환경 변수를 설정하지 않았기 때문입니다.

#### 3-1. `app.py` 실행에 필요한 환경 변수 찾기

`grep`으로 환경 변수를 사용하는 곳을 찾습니다.

```bash
$ grep "os.getenv" app.py
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    model=os.getenv("MODEL"),
```

`OPENAI_API_KEY`와 `MODEL` 두 변수가 모두 필요합니다. 예를 들어 키만 설정하고 `MODEL`을 빠뜨리면 `openai.BadRequestError: Error code: 400` 에러가 납니다.

#### 3-2. `export` 명령으로 환경 변수 설정하기

```bash
$ export OPENAI_API_KEY=openai-api-key
$ export MODEL=openai-model
```

`openai-api-key`와 `openai-model`은 실제 API 키와 내 계정에서 사용할 수 있는 모델 이름으로 바꾸세요.

일반적으로 `export`로 환경 변수를 설정하는 것은 여러 이유로 권장되지 않습니다. 왜 그런지 스스로 설명해 본 뒤 다음 단계로 넘어가세요. 이 문제는 뒤에서 다룹니다.

#### 3-3. 환경 변수가 제대로 설정되었는지 확인하기

```bash
$ echo $OPENAI_API_KEY && echo $MODEL
openai-api-key
openai-model
```

이제 앱을 실행할 준비가 되었습니다.
</details>

<details>
<summary>4. 앱을 실행하고 결과 확인하기</summary>

```bash
$ python3 app.py "Hello, world!"
Hello! How can I assist you today?
```
</details>

### OpenAI SDK를 LangChain으로 바꾸기

<details>
<summary>1. `.env` 파일로 환경 변수 관리하기</summary>

- `touch`로 `.env` 파일 만들기
- `vim` 같은 편집기로 `.env`에 환경 변수 추가하기
- `requirements.txt`를 사용해 `python-dotenv` 패키지 설치하기
- `app.py`에서 `dotenv` 모듈로 `.env` 파일의 환경 변수 불러오기
- 앱이 제대로 동작하는지 확인하기
</details>

<details>
<summary>2. 코드베이스를 LangChain으로 옮기기</summary>

- `requirements.txt`를 사용해 `langchain-openai` 패키지 설치하기
- `app.py`에서 `openai` 모듈 대신 `langchain_openai` 모듈 사용하기
- 앱이 제대로 동작하는지 확인하기
</details>

<details>
<summary>3. 변경 사항으로 pull request 열기</summary>

- [시작하기 전에](#시작하기-전에)에서 만든 브랜치에 변경 사항을 commit하고 push합니다. `git push`가 password를 물으면 GitHub 비밀번호가 아니라 personal access token을 입력하세요.

```bash
$ git add .
$ git commit -m "feat: Replace OpenAI SDK with LangChain"
$ git push -u origin <your-github-username>/01-linux-filesystem
```

- GitHub에서 pull request를 엽니다. GitHub 웹사이트에서 할 수 있습니다.
</details>
