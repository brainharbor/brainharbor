# Changelog

## v0.3.2 (2026-12-03)

- **Open WebUI v0.13.5** instead of v0.13.4: security fixes. Open WebUI
  will publish the details once they have CVE numbers, and asks everyone
  to update promptly.
  - It changes the database (4 migrations): chat messages are now kept
    only in a table of their own, and the first start converts every
    chat. So **make a backup first** (`sudo scripts/backup.sh`). v0.13.4
    doesn't start on the converted database, so going back needs that
    backup: `sudo scripts/restore.sh` with `OPEN_WEBUI_VERSION=v0.13.4` in
    the restored `.env`.
  - Existing installs update with `docker compose pull open-webui` and
    `docker compose up -d`. If `.env` sets `OPEN_WEBUI_VERSION`, change it
    to `v0.13.5` first.
  - **New installs get Open WebUI's new document search prompt** (RAG
    template). It asks the model to cite a source after each claim, and to
    say when the documents don't hold the answer. In `tests/hu/rag` (70
    questions, 3 runs each) it did as well as the old one: 172 and 173
    correct answers of 174, every unanswerable question declined, and the
    median answer came in 2.7 s instead of 3.2 s, with a prompt about 170
    tokens shorter. Upgraded installs keep the template they have. To
    switch, empty the RAG template field under Admin Panel > Settings >
    Documents and save: an empty field means Open WebUI's current default.
  - Tether's new features (tools on the user's own computer) use the same
    connection, so the Caddy block from v0.3.1 covers them too.
  - Terminals are now called Machines in the admin panel. Only
    administrators can add one.
- `tests/hu/rag`: run 4 compares the two templates on Open WebUI v0.13.5
  (`P8-template-v0.13.4`, `P9-template-v0.13.5`). The grader also counts
  "nincs megadva", "nem közli" and "nem lehet pontos választ adni" as
  declining.

## v0.3.1 (2026-11-29)

- **Caddy refuses Open WebUI's Tether.** Since Open WebUI v0.13.4
  (brAInharbor v0.3.0), users can connect their own computer with the
  Tether app, and whatever runs on it or is reachable from it, cloud AI
  services too, shows up among their models. A chat with such a model
  leaves this server. Open WebUI has no switch for it, so `caddy/Caddyfile`
  now answers Tether's connection (`/api/v1/tether/`) with 403. The web
  interface doesn't use that address, so nothing else changes.
  - Existing installs get it with `docker compose up -d` after updating;
    it recreates Caddy.
  - To allow Tether, set `TETHER=on` in `.env`, then run
    `docker compose up -d`.
- `scripts/preflight.sh` shows the `TETHER` setting.
- CI checks the Caddyfile with `caddy validate`.

## v0.3.0 (2026-11-28)

- **Open WebUI v0.13.4** instead of v0.12.5. v0.13.0 and v0.13.1 carry
  security fixes. It changes the database (6 migrations), so **make a
  backup first** (`sudo scripts/backup.sh`); going back to v0.12.5 needs
  that backup, setting the version back is not enough. Existing installs
  update with `docker compose pull open-webui caddy` and
  `docker compose up -d`.
  - Document search keeps the settings we tested: new installs get
    `RAG_TOP_K=3` and `CHUNK_SIZE=1000` from `open-webui/defaults.env`
    (Open WebUI v0.13's own defaults are 10 and 1024, untested with
    Hungarian documents).
  - A file attached to a chat now goes to the model in full if it is short
    enough. Open WebUI's limit is 50 000 characters, too much for the 16k
    context in Hungarian; `defaults.env` sets 20 000. This also applies to
    upgraded installs.
  - Chat Controls moved to the model menu next to the message box.
- **Caddy 2.11.9** instead of 2.11.7: security fixes, among them one in
  `reverse_proxy` (CVE-2026-55458). The Caddyfile is unchanged.
- **The Hungarian system prompt now reaches Open WebUI's chats.** Open
  WebUI ignored the `system` of `DEFAULT_MODEL_PARAMS`, so `brainharbor-hu`
  only had the Modelfile's prompt, which Ollama drops as soon as Open WebUI
  adds a system message of its own (a personal system prompt, a project
  folder, tools), and the other models had none. The new
  `scripts/setup-webui.sh` sets the prompt in each chat model's own
  settings in Open WebUI.
  - It also makes the models visible to every user. Before, a model was
    shown only to administrators until one opened its settings and shared
    it.
  - `scripts/pull-models.sh` runs it at the end. On an existing install,
    run `scripts/setup-webui.sh` once. Models that already have settings
    in Open WebUI keep them; only a missing system prompt is added, and a
    model only administrators could use is shared with every user.
- **README:** create the administrator account before
  `scripts/pull-models.sh`. Open WebUI turns sign-ups off after the first
  account: add colleagues under Admin Panel > Users, or turn sign-ups on
  under Admin Panel > Settings > Authentication.

## v0.2.0 (2026-10-30)

- **Open WebUI v0.12.5** instead of v0.12.4: security fixes. Existing
  installs update with `docker compose pull open-webui` and
  `docker compose up -d`. It has no database changes, so going back only
  needs `OPEN_WEBUI_VERSION=v0.12.4` in `.env`.
- **New default model:** `brainharbor-hu` is now built on qwen3.5:35b-a3b
  instead of gemma4:26b. In a deeper Hungarian test (13 tasks, 208 answers)
  it made fewer mistakes and answered faster. It is a 22 GB download, tested
  with a 12 GB GPU and 32 GB of RAM.
  - Existing installs switch on the next `scripts/pull-models.sh`, which
    downloads it.
  - To keep gemma4:26b, or on a machine with less memory, set
    `HU_BASE_MODEL=gemma4:26b` and `CHAT_MODELS=gemma4:26b` in `.env`, then
    run `scripts/pull-models.sh`.
  - `scripts/preflight.sh` now recommends 32 GB of RAM for the default model.
- **Document search (RAG):** the model now sees which file each search
  result comes from, and Open WebUI no longer rewrites the question into
  search queries first. In `tests/hu/rag` (17 Hungarian company documents,
  3 runs per question) the held-out questions got 52 correct answers of 54
  instead of 50, and the median answer time went from 4.2 s to 2.5 s.
  Without the file names, the model mixed up similar rules from different
  documents, such as the domestic and the foreign travel allowance.
  - Existing installs get the file names after `docker compose up -d`.
  - Query rewriting is turned off on new installs only. On an existing
    one, turn off Retrieval Query Generation under Admin Panel > Settings >
    Interface.
- **`tests/hu`:** seven new cases (proofreading, data extraction, questions
  about a policy document, a discount reply), a check for numbers that aren't
  in the prompt, and long documents in prompts (`document_file`).
- **`tests/hu/rag`:** a test of Open WebUI's document search (RAG) with
  Hungarian documents: 17 made-up company documents, 70 questions with an
  answer key, and a runner that compares embedding models, chunk sizes,
  hybrid search, a reranker and prompt templates on a separate, throwaway
  Open WebUI.

## v0.1.0 (2026-10-27)

First release: a private AI assistant for a small team on one Linux
machine, with Hungarian defaults.

- **Stack:** Docker Compose with Ollama 0.40.9, Open WebUI v0.12.4 and
  Caddy 2.11.7. HTTPS comes from Caddy's local CA, or from Let's Encrypt.
  NVIDIA GPU support is optional (`compose.gpu.yaml`).
- **`scripts/preflight.sh`** checks the host before the first start:
  - Docker, GPU driver and container toolkit
  - free disk for images, models and data
  - ports, DNS and `.env`
- **`scripts/pull-models.sh`** downloads the models and builds
  `brainharbor-hu`.
- **Hungarian defaults:**
  - `brainharbor-hu` is gemma4:26b with a Hungarian system prompt and
    temperature 0.3.
  - Open WebUI starts with it as the default model, thinking off, legacy
    function calling and a Hungarian interface.
- **`tests/hu`:** a scripted, reproducible Hungarian test suite. It
  compares models and prompts and counts spelling mistakes, foreign
  characters and known errors.
- **ZFS:** a dataset layout with suitable settings, and how to move an
  existing install onto it (`docs/zfs.md`).
- **Backup and restore:**
  - `scripts/backup.sh` makes one archive. On ZFS it works from a snapshot,
    with no downtime.
  - `scripts/restore.sh` restores it on the same machine or a new one.
  - Tested with ZFS, and on an empty Debian 13 VM (`docs/backup.md`).
- **CI:**
  - shellcheck
  - compose file validation
  - a check that the system prompt is the same in every file

Known limitations:

- The detailed guides (`docs/`, `tests/hu/README.md`) are in English only.
- `restore.sh` downloading the models after a restore has not been tested
  end to end yet.
- The default model still makes mistakes in Hungarian. Have a person read
  what goes out.
