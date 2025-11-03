<!--
Guidance for AI coding agents working in the AUTOMATIC1111 stable-diffusion-webui repo.
Keep this short, concrete, and tied to files/hooks you can inspect.
--> 

# Copilot instructions — stable-diffusion-webui (AUTOMATIC1111)

Focus: make small, safe edits that fit this project's conventions. Reference the files and patterns below when proposing code or PRs.

- Entrypoints
  - `launch.py` — orchestrates environment preparation, extension installation and calls `start()` from `modules/launch_utils`. Use this to understand install/run-time setup.
  - `webui.py` — main runtime: either starts the Gradio UI (`webui()`) or an API-only FastAPI app (`api_only()`). Look here for lifecycle and restart logic (UI reload loop, `SD_WEBUI_RESTARTING` env var).
  - Wrappers: `webui.sh`, `webui-user.sh`, `webui.bat` — platform-specific convenience wrappers. Prefer these for manual runs on Linux/macOS/Windows unless you need a custom Python invocation.

- Where to make changes
  - Core logic lives under `modules/` (e.g. `modules/cache.py`, `modules/initialize.py`, `modules/prompt_parser.py`). Read `initialize.imports()` and `initialize.initialize()` to understand dynamic imports and startup ordering.
  - UI static files: `html/`, `javascript/`, and `style.css` — front-end edits usually live here or in `scripts/` (custom scripts) and `extensions/` (community plugins).
  - Extensions: `extensions/` (user-installed) and `extensions-builtin/` (bundled). Extension installer and management hooks are referenced from `modules/launch_utils` (see `list_extensions`, `run_extension_installer`).

- Hooks and callbacks (important for plugins and hot reloads)
  - `modules/script_callbacks` functions are invoked at these points (used in `webui.py`):
    - `before_ui_callback()` — before UI creation
    - `app_started_callback(shared.demo, app)` — after Gradio/FastAPI app created
    - `app_reload_callback()` — when UI restarts
    - `script_unloaded_callback()` — when scripts are unloaded on reload
  - Use these hooks for extensions that need to register pages, API routes, or cleanup tasks.

- CLI and config conventions
  - CLI/opts are centralized in `modules/shared_cmd_options.py` (flags like `--api`, `--port`, `--nowebui`, `--allow-code`). Consult it to find canonical flag names and defaults.
  - User-level overrides: `webui-user.sh` and environment variables (e.g. `SD_WEBUI_RESTARTING`) are respected by the launch sequence.

- Security and behavior notes (repo-specific)
  - Running arbitrary Python from the UI requires `--allow-code`. Avoid enabling this in PRs unless necessary and noted in documentation.
  - CORS is explicitly tightened after Gradio launches (see `webui.py` where CORSMiddleware is removed). Be conservative with middleware changes.

- Tests & environment
  - Tests live in `test/` and test dependencies are in `requirements-test.txt`. Use the same virtualenv/python that the project expects (see `webui.sh` and `launch.py` for hints about `python_cmd`).
  - Project has multiple requirements files (`requirements.txt`, `requirements_versions.txt`, per-platform helpers). Match the repo's dependency pins when adding packages.

- Examples you can reference in-code
  - Startup flow: `launch.py` -> `modules/launch_utils.prepare_environment()` -> `start()` (then `webui.py` or other startup). Search for `startup_timer.record` calls to see timing checkpoints.
  - API wiring: `create_api()` in `webui.py` wraps `modules/api/api.py` and uses `modules/call_queue.queue_lock` for coordination.

- Contract for small PRs from an AI agent
  - Inputs: small change request, target file(s), and a short rationale.
  - Outputs: concise PR with focused diff, updated tests (when behavior changes), and a short changelog entry in the PR description referencing affected modules.
  - Error modes: prefer non-breaking, opt-in flags over global changes; preserve backwards compatibility with wrapper scripts.

- Edge cases to watch
  - Dynamic imports: `initialize.imports()` can cause modules to be loaded indirectly — validate imports by running the normal startup sequence.
  - Extensions: `extensions/` may shadow built-in behavior — test with and without user extensions installed (use `--skip-extensions` style workflows if present).
  - Platform differences: wrappers (`.sh` vs `.bat`) set python command variables; macOS/Linux use `webui.sh` and may require installing system libs (see README).

If anything here is unclear or you want me to add examples for specific files (e.g. `modules/initialize.py`, `modules/launch_utils.py`, or the extension loader), tell me which files to reference and I will iterate the doc.
