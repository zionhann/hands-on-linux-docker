# 01-linux-filesystem

English | [한국어](./README.md)

## Objective

Get familiar with working in the command line interface on Linux

## Tutorials

### Before you start

- Complete [Getting Started](../README.en.md#getting-started) first. You should be in `hands-on-linux-docker/01-linux-filesystem` inside the container.
- This tutorial needs an OpenAI API Key
- Create a branch for your work. All commits in this tutorial go to this branch:

```bash
$ git checkout -b <your-github-username>/01-linux-filesystem
```

### Run Python App with Virtual Environment

<details>
<summary>1. Create and activate virtual environment.</summary>

#### 1-1. Create a virtual environment named `.venv` in your current directory

```bash
$ python3 -m venv .venv
$ ls
```

```bash
CLAUDE.md  README.en.md  README.md  app.py
```

You might not see `.venv` since files starting with `.` are hidden by default.  
Use `ls -a` command to see hidden files.

```bash
$ ls -a
```

```bash
.  ..  .gitignore  .venv  CLAUDE.md  README.en.md  README.md  app.py
```

#### 1-2. Activate the virtual environment

```bash
$ source .venv/bin/activate
```
</details>

<details>
<summary>2. Try to run the application</summary>

Pass a prompt through the command line arguments:

```bash
$ python3 app.py "Hello, world!"
```

You might see some error messages. **DON'T PANIC**, read the error messages carefully and fix them. For example, you may get the following error message:

#### 2-1. ModuleNotFoundError: No module named 'openai'

It seems the `openai` package the app uses is not installed in the virtual environment.
Try to install the package using `pip` command:

```bash
$ pip install openai
```

To install the same packages in different virtual environment easily, we use `requirements.txt` to track the packages we install.

Use `touch` to create the file:

```bash
$ touch requirements.txt
```

Use `>>` to append the string to the file, or use `echo "openai" > requirements.txt` to overwrite the file:

```bash
$ echo "openai" >> requirements.txt
```

Use `cat <filename>` to see file content. Add `-n` option to display line numbers:

```bash
$ cat -n requirements.txt
     1	openai
```

If you want to pin packages with specific versions, freeze them:

```bash
$ pip freeze > requirements.txt
```

Now you can install packages with `requirements.txt`:

```bash
$ pip install -r requirements.txt
```

#### 2-2. AttributeError: module 'os' has no attribute 'getenw'. Did you mean: 'getenv'?

If you get this error message, it means there's a typo in `app.py`. Let's fix it using `vim`:

```bash
$ vim app.py
```

Press `i` to enter insert mode and fix the typo, then press `Esc` and type `:wq` to save and quit.

Commit the changes after fixing the typo:

```bash
$ git add .
$ git commit -m "fix: os.getenv spelling"
```
</details>

<details>
<summary>3. Set up environment variables</summary>

After resolving the typo, you still encounter the following error when you run the app:

```bash
openai.OpenAIError: Missing credentials. Please pass an `api_key`, `workload_identity`, `admin_api_key`, or set the `OPENAI_API_KEY` or `OPENAI_ADMIN_KEY` environment variable.
```

This is because `app.py` uses `os.getenv()` to get environment variables, but we haven't set them up yet.

#### 3-1. Identify variables that `app.py` needs to run.

Use `grep` to find where environment variables are used:

```bash
$ grep "os.getenv" app.py
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  # TODO: Fix typo
    model=os.getenv("MODEL"),
```

The app needs both `OPENAI_API_KEY` and `MODEL`. For example, if you set only the key and leave out `MODEL`, you get `openai.BadRequestError: Error code: 400`.

#### 3-2. Inject environment variables using `export` command.

```bash
$ export OPENAI_API_KEY=openai-api-key
$ export MODEL=openai-model
```

Replace `openai-api-key` and `openai-model` with your real API key and a model name available to your account.

Setting up environment variables using `export` is not recommended in general for several reasons. Explain yourself before moving on. We'll handle this issue later.

#### 3-3. Check if environment variables are set up correctly

```bash
$ echo $OPENAI_API_KEY && echo $MODEL
openai-api-key
openai-model
```

Now we are ready to run the application.
</details>

<details>
<summary>4. Run the application and see what happens.</summary>

```bash
$ python3 app.py "Hello, world!"
Hello! How can I assist you today?
```
</details>

### Replace OpenAI SDK with LangChain

<details>
<summary>1. Manage environment variables using `.env` file</summary>

- Use `touch` to create `.env` file
- Use an editor like `vim` to append variables into `.env`
- Install `python-dotenv` package using`requirements.txt`
- Use `dotenv` module in `app.py` to load variables from `.env` file
- Test if the app works properly
</details>

<details>
<summary>2. Migrate codebase to LangChain</summary>

- Install `langchain-openai` package using `requirements.txt`
- Use `langchain_openai` module in `app.py` to replace `openai` module
- Test if the app works properly
</details>

<details>
<summary>3. Open a pull request for your changes</summary>

- Commit and push your changes to the branch you created in [Before you start](#before-you-start). When `git push` asks for a password, enter your personal access token, not your GitHub password:

```bash
$ git add .
$ git commit -m "feat: Replace OpenAI SDK with LangChain"
$ git push -u origin <your-github-username>/01-linux-filesystem
```

- Open a pull request on GitHub. You can do this through the GitHub website.
</details>