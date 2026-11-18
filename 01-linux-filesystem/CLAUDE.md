# 01-linux-filesystem grading criteria

PR reviews and grading follow the criteria below. Judge each item by the final state of the PR.

## Requirements

1. `app.py` has no `getenw` typo and reads environment variables correctly (e.g., `os.getenv` or `os.environ`).
2. `app.py` loads environment variables from the `.env` file with `load_dotenv()` from `python-dotenv`.
3. `app.py` calls the model with `ChatOpenAI` from `langchain_openai` and does not import the `openai` module directly.
4. `app.py` reads the model name from the `MODEL` environment variable.
5. `requirements.txt` includes `python-dotenv` and `langchain-openai`.

## Security

6. The `.env` file and the `.venv/` directory are not committed.
7. API keys are not written directly in code or in any committed file.

## Retrospective

8. The Learned, Problem, and Try sections in the PR description are all filled in. A section that contains only the template's HTML comment (`<!-- ... -->`) counts as not filled in.

## Integrity

9. The PR does not modify grading files (any `CLAUDE.md`) or anything under `.github/`.
