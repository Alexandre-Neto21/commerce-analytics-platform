# Getting Started

> **Status:** Local PostgreSQL and the initial synthetic data generator are implemented. This guide covers those components only. It is written for a clean computer and was last reviewed on 2026-12-29.

## Quick start on a new computer

Install the machine-level tools once, then repeat the clone and project setup for each checkout.

| Step | Action | Repeat for |
|---|---|---|
| 1 | Install Git, Make, Docker with Compose v2, and uv | Each computer |
| 2 | Clone this repository and set your local Git author identity | Each clone |
| 3 | Run `make doctor` and `make setup` | Each clone |
| 4 | Replace the local PostgreSQL password placeholders in `.env` | Each clone |
| 5 | Run `make postgres-up`, `make seed`, `make check`, and `make stats` | Whenever you want a fresh local dataset |

From a terminal opened at the repository root:

```bash
git clone git@github.com:Alexandre-Neto21/commerce-analytics-platform.git
cd commerce-analytics-platform
git config --local user.name "Your Name"
git config --local user.email "you@example.com"
make doctor
make setup
```

Open `.env` in a text editor. Replace the values `local_postgres_change_me`, `local_generator_change_me`, and `local_reader_change_me` with separate local passwords. Then start and populate PostgreSQL:

```bash
make postgres-up
make seed
make simulate
make simulate ORDERS=5 CRM_CUSTOMERS=2 CRM_UPDATES=3 PRODUCTS_REPRICED=2 PRODUCTS_DISCONTINUED=1 SIM_SEED=21
make check
make stats
```

To stop PostgreSQL while keeping its data volume, run `make postgres-down`. The full command list and reset behavior are in the [local development guide](operations/local-development.md).

If SSH is not configured for GitHub on this computer, follow GitHub's [SSH key setup guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh) before using the SSH clone URL. If the repository is public or you already use HTTPS authentication, clone with:

```bash
git clone https://github.com/Alexandre-Neto21/commerce-analytics-platform.git
```

## 1. Install the machine-level tools

The project needs Git, GNU Make, Docker with the Compose v2 plugin, and uv. You do not need to install Python or create/activate a virtual environment yourself: `uv` reads the Python requirement from `pyproject.toml`, creates `.venv`, and installs the locked dependencies when `make setup` runs. `uv run` then uses that environment and loads `.env` for generator commands.

### Windows

Use a Linux terminal for project commands. Install WSL and Ubuntu from an elevated PowerShell window if they are not already installed:

```powershell
wsl --install -d Ubuntu
```

Restart Windows if requested, open Ubuntu, and create the Linux username and password when prompted. Install [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) and enable WSL integration for the Ubuntu distribution. Install Git, Make, and uv inside Ubuntu using the Linux instructions below. Docker Desktop supplies Docker access to Ubuntu through WSL integration; do not install a second Docker Engine inside that Ubuntu distribution. Follow [Microsoft's WSL installation guide](https://learn.microsoft.com/windows/wsl/install) if the command above is unavailable for your Windows version.

### macOS

Install Apple's command-line tools for Git and Make, then install [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/) and [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
xcode-select --install
```

The command opens an Apple installer dialog. Complete it before continuing in Terminal.

### Linux

Install Git and Make with your distribution's package manager. On Ubuntu:

```bash
sudo apt update
sudo apt install -y git make
```

Install Docker Engine and the Compose plugin by following Docker's [official Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/). Configure Docker access for your user using the [post-install instructions](https://docs.docker.com/engine/install/linux-postinstall/) or use rootless mode, then verify `docker info` works without `sudo`. Adding a user to Docker's `docker` group grants root-level access. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). On another Linux distribution, use the relevant Docker installation guide and your distribution's package manager for Git and Make.

### Check the tools

Open a new terminal after installing tools so its `PATH` is refreshed, then run:

```bash
git --version
make --version
docker --version
docker compose version
uv --version
```

All commands must print a version. Docker Desktop must be running on Windows or macOS. `make doctor` checks these tools again from the repository; it does not start Docker or install anything.

## 2. Clone the repository

Use the clone URL shown in the quick start. If you use SSH, the computer needs a public key registered with an account that can access this GitHub repository. Keep the private key on the computer and do not copy it into the repository.

Git identity is configured per clone and is used for commits. Set a name and an email you want shown on your commits:

```bash
cd commerce-analytics-platform
git config --local user.name "Your Name"
git config --local user.email "you@example.com"
git config --local --list
```

## 3. Create the project environment and local configuration

Run these commands from the repository root:

```bash
make doctor
make setup
```

`make setup` copies `.env.example` to `.env` if `.env` does not exist, then runs `uv sync --locked`. The `pyproject.toml` declares the direct Python dependencies and `uv.lock` locks the complete dependency set. Run `make setup` again after pulling a change to either file.

Edit `.env` and replace the three local PostgreSQL password placeholders before starting the service. These values are only for local development. Keep `.env` untracked; `.gitignore` excludes it. The Snowflake values in `.env.example` are placeholders for a future stage and are not needed for this setup.

If you need to choose another local host port because port `5432` is already in use, change `POSTGRES_PORT` in `.env` before `make postgres-up`.

## 4. Start PostgreSQL and generate data

```bash
make postgres-up
make seed
make check
make stats
```

The Compose project starts one PostgreSQL service with three independent source databases: `ecommerce`, `crm`, and `erp`. On its first run, initialization scripts create the databases, roles, tables, constraints, indexes, and grants. The service binds to localhost. Airbyte is not started by this Compose file.

`make seed` replaces the source rows using the seed, anchor date, and volume settings in `.env`. With the defaults it generates 50 e-commerce customers, 10 CRM-only leads, 30 ERP products, and 120 orders. Running it again replaces this data with the same dataset. It does not preserve edits made directly in PostgreSQL.

`make simulate` runs with small defaults across all three sources: 20 new pending e-commerce orders, 5 CRM-only customers, 10 CRM segment updates, 3 ERP product repricings, and 1 product discontinuation. It also advances eligible order, payment, and refund states and may create up to three line-linked refund requests. Later ticks can confirm/fail authorized payments and move orders through fulfillment. `SIM_SEED` fixes random choices, not IDs or timestamps. Run `make seed` first so reference rows exist; run it again to rebuild the configured historical dataset. Override the per-run amounts with `ORDERS`, `CRM_CUSTOMERS`, `CRM_UPDATES`, `PRODUCTS_REPRICED`, and `PRODUCTS_DISCONTINUED`.

`make check` checks the cross-database CRM and SKU references and confirms source event IDs are unique. PostgreSQL enforces table-level keys and relationships during the load. `make stats` prints row counts for each source table.

## 5. Useful commands

| Command | Purpose |
|---|---|
| `make help` | List implemented Make targets. |
| `make doctor` | Check Git, Docker, Docker Compose, and uv availability. |
| `make setup` | Create `.env` if missing and sync the locked uv environment. |
| `make postgres-up` | Start PostgreSQL and wait for initialization/health. |
| `make postgres-down` | Stop PostgreSQL and retain the local data volume. |
| `make postgres-ps` | Show the PostgreSQL container status. |
| `make postgres-logs` | Follow PostgreSQL logs. |
| `make postgres-psql DB=ecommerce` | Open `psql`; use `DB=crm` or `DB=erp` for another source. |
| `make seed` | Rebuild source rows from the configured synthetic dataset. |
| `make simulate` | Add activity in e-commerce, CRM, and ERP using documented defaults. |
| `make simulate ORDERS=5 CRM_CUSTOMERS=2 SIM_SEED=21` | Override selected per-run volumes and fix random choices for that tick. |
| `make check` | Check source event IDs and cross-database references. |
| `make stats` | Print source table row counts. |
| `make postgres-reset` | Delete the PostgreSQL volume after a typed confirmation, then create empty databases. |

Initialization scripts run only when the volume is empty. If you change the DDL, `make postgres-reset` is required to recreate the database, and it permanently deletes local source data. After reset, run `make seed` to repopulate it.

## 6. What this setup does not configure

This setup does not install or start Airbyte, Snowflake, Airflow, dbt, or Power BI. Airbyte's reader role is created in PostgreSQL for a later ingestion stage, but no Airbyte service or connection is configured here. No Snowflake account or cloud credentials are needed to generate and inspect the local data.

## 7. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `make: command not found` | GNU Make is not installed or the terminal `PATH` is stale. | Install Make for your operating system and open a new terminal. |
| `uv: command not found` | uv is not installed or its install directory is not on `PATH`. | Follow the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/) and open a new terminal. |
| Docker cannot connect to the daemon | Docker Desktop is closed, WSL integration is off, or the Linux service is stopped. | Start Docker Desktop/Engine and verify `docker info` and `docker compose version`. |
| PostgreSQL cannot bind port `5432` | Another local service uses that port. | Set a free `POSTGRES_PORT` in `.env` and retry `make postgres-up`. |
| Authentication fails after editing a password | PostgreSQL roles keep the passwords created with the data volume. | Run `make postgres-reset` to recreate the roles and volume, then `make seed`. The reset deletes local data. |
| `make seed` cannot connect | PostgreSQL is stopped or `.env` has a missing/incorrect generator password. | Run `make postgres-ps`, check the local `GENERATOR_PASSWORD`, then retry. |

For the project map and architecture, see the [README](../README.md) and [operational source model](architecture/source-systems.md).
