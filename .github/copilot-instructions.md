<!-- .github/copilot-instructions.md -->
# Copilot / Agent Instructions — C++ Error Analysis System

Purpose: give AI coding agents the minimal, concrete context to be productive in this repo.

- Big picture:
  - Two main services: a FastAPI Python backend (analysis, compilation, model inference) and a React frontend (Monaco editor UI). The ML training pipeline lives under `backend/src` and writes/reads datasets from `backend/data` and models into `backend/models`.
  - Compilation step uses `g++` (MinGW-w64 on Windows) — the backend calls `g++` directly in `backend/src/main.py` (see `compile_code`).
  - Model training uses Hugging Face transformers + PEFT (LoRA). Training logic and LoRA config live in `backend/src/train_model.py` (target modules: `q_proj`, `v_proj`).

- Key files to inspect for intent and invariants:
  - [README.md](README.md#L1) and [QUICKSTART.md](QUICKSTART.md#L1) — canonical developer workflows and commands.
  - `backend/src/main.py` — request flow, lazy model loading, `compile_code`, `detect_error_type`, `generate_explanation`.
  - `backend/src/train_model.py` — dataset formatting, LoRA config, `use_8bit` note (Windows=FP16 fallback), output directory `backend/models/fine_tuned_model`.
  - `backend/src/preprocessor.py`, `dataset_generator.py`, and `dataset_balancer.py` — how dataset JSONs are structured and produced (`backend/data/*.json`).
  - `frontend/src/App.js` — UI triggers the POST `/analyze` API; useful for example payloads and expected response shape.
  - `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` — how containers are composed for CI/run.
  - Tests: `backend/tests/` — unit tests show expected API behavior (use `pytest` in `backend` directory).

- Developer workflows (exact commands discovered in repo):
  - Local dev backend: `cd backend && uvicorn src.main:app --reload --host 0.0.0.0 --port 8000`
  - Local dev frontend: `cd frontend && npm start`
  - Run unit tests (backend): `cd backend && pytest tests/ -v`
  - Generate dataset: `python src/dataset_generator.py` (writes `backend/data/cpp_errors_dataset.json`)
  - Balance dataset: `python src/dataset_balancer.py` (produces `train.json`, `val.json`, `test.json` in `backend/data`)
  - Train model (GPU recommended; heavy download): `python src/train_model.py` (writes `backend/models/fine_tuned_model`)
  - Docker: `docker-compose up --build` (brings up frontend + backend according to repo compose file)

- Project-specific patterns and invariants agents should follow:
  - Dataset format: each example is JSON with keys like `error_type`, `line_number`, `compiler_message`, `code_snippet`, `explanation`. See `CppErrorDataset._format_input` in `train_model.py` for exact formatting.
  - Model placeholder behavior: when a trained model is not present, `main.py` sets `model = "placeholder"` and returns a fallback explanation. Avoid changing that behavior without preserving the fallback.
  - Compiler parsing: `compile_code` uses regex to extract line numbers from g++ stderr. Edit carefully — small changes can break downstream error detection.
  - LoRA/PEFT config is applied to specific modules (`q_proj`, `v_proj`) and expects tokenizers/models from Hugging Face. If changing modules or tokenization, update both `train_model.py` and `main.py` loading logic.

- Integration points and external dependencies:
  - System dependency: `g++` (MinGW-w64 on Windows) must be on PATH for compilation to work.
  - Hugging Face model `codellama/CodeLlama-7b-hf` is downloaded at train time (~13GB). Training expects GPU and may use 8-bit quantization (but on Windows `train_model.py` sets `use_8bit=False`).
  - The backend exposes `POST /analyze` (see `backend/src/main.py`) — useful sample request body: `{ "code": "<C++ source>" }` and response fields include `error_type`, `line_number`, `compiler_message`, `explanation`.

- When editing or adding code, prefer the following minimal checks for PRs:
  - Run `pytest` in `backend` to ensure no API regressions.
  - If touching dataset format, regenerate `train/val/test` with the generator and ensure `train_model.py` still loads without errors.
  - If touching compilation or regex parsing, validate with the sample C++ snippets in `frontend` (use UI or call `/analyze`).

- Quick examples agents can use when generating code or tests:
  - Example API call: `POST /analyze` with `{"code":"int main(){int a[2]; return a[10];}"}` should produce `error_type` like `Out-of-Bounds Access` or `Compilation Error` and a compiler message from `g++`.
  - Train-time invariant: `train_model.py` expects `backend/data/train.json`, `val.json`, `test.json` in the `data` folder.

If anything here is unclear or you'd like more detail in a particular area (CI, training knobs, model I/O, or dataset schema), tell me which section and I'll expand or iterate.
