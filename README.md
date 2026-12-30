<div align="center">

# Conan Playground

**C++ packages with Conan 2, from the recipe to Artifactory.**

[![CI](https://github.com/BenBotsch/ConanPlayground/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BenBotsch/ConanPlayground/actions/workflows/ci.yml)
![Conan 2](https://img.shields.io/badge/Conan-2-6699cb?logo=conan&logoColor=white)
![CMake 3.23+](https://img.shields.io/badge/CMake-3.23%2B-064f8c?logo=cmake&logoColor=white)
![C++ GCC | Clang | MSVC](https://img.shields.io/badge/C%2B%2B-GCC%20%7C%20Clang%20%7C%20MSVC-00599c?logo=cplusplus&logoColor=white)
![Artifactory CE](https://img.shields.io/badge/Artifactory-CE-41bf47?logo=jfrog&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Artifactory setup](docs/artifactory.md) · [DockerPlayground](https://github.com/BenBotsch/DockerPlayground) · [Portfolio](https://portfolio.bennybotsch.workers.dev/en/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <img src="docs/readme/banner.svg" alt="Five steps: configure profiles and remotes, package hello and adder, consume them with CMake presets and targets, lock the revisions of the graph, upload to conan_server or Artifactory.">
</picture>

</div>

A Conan 2 setup for C++ with own packages, a CMake consumer, lockfiles and uploads to Artifactory.
The steps from building to uploading have a Bash script for Linux and macOS and a batch script for
Windows.

[DockerPlayground](https://github.com/BenBotsch/DockerPlayground) uses Conan 2 for a C++20 build in
Docker on Linux and Windows.

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
  - [Quick start without a server](#quick-start-without-a-server) ·
    [Configuration in the repository](#configuration-in-the-repository) · [Lockfiles](#lockfiles) ·
    [Upload to Artifactory](#upload-to-artifactory) · [Local remote](#local-remote) ·
    [Using the packages in a CMake project](#using-the-packages-in-a-cmake-project)
- [Results](#results)
- [Limits](#limits)
- [Project layout](#project-layout)
- [License](#license)

## Overview

| Part | What it shows |
|---|---|
| `hello/0.1.0` and `adder/0.1.0` | Two libraries with their recipes, each with a `test_package` |
| `apps/consumer` | A program that uses both through `CMakeToolchain` and `CMakeDeps` |
| `conan-config/` | Profiles and remotes in the repository, installed with `conan config install` |
| `locks/` | Lockfiles that pin the dependency graph |
| `tools/` | A local remote, as `conan_server` for quick tests or as Artifactory CE for teams |

## How it works

```mermaid
flowchart LR
    config["conan-config/<br/>profiles, remotes"] --> create["conan create"]
    recipes["packages/<br/>hello, adder"] --> create
    create -->|"build and test_package"| cache[("Local Conan cache")]
    cache --> install["conan install"]
    lock["locks/<br/>revisions"] --> install
    install --> app["apps/consumer<br/>CMake presets"]
    cache -->|upload| remote[("conan_server or<br/>Artifactory")]
    remote -->|download| install
```

`conan create` builds each package and runs its `test_package` against the result. The consumer
then finds the packages in the local cache or in a remote, and CMake sees them as normal targets.

## Installation

- Python 3.8 or later and Conan 2
- CMake 3.23 or later for the preset workflow
- GCC or Clang on Linux, Visual Studio (MSVC) on Windows

```bash
git clone https://github.com/BenBotsch/ConanPlayground.git
cd ConanPlayground
pip install conan
```

## Usage

### Quick start without a server

| Step | Linux and macOS | Windows |
|---|---|---|
| Create profiles | `./scripts/init_profiles.sh` | `scripts\init_profiles.cmd` |
| Build the packages | `./scripts/build_all_packages.sh` | `scripts\build_all_packages.cmd` |
| Build the consumer from the local cache | `./scripts/build_consumer.sh` | `scripts\build_consumer.cmd` |

The last step runs the consumer:

```text
Hello, Playground! 2+3=5
```

### Configuration in the repository

```bash
./scripts/install_conan_config.sh     # Windows: scripts\install_conan_config.cmd
```

The profile `common` sets Ninja as the CMake generator and pulls `cmake` and `ninja` as `tool_requires` through Conan. Of the remotes in `conan-config/remotes.json` only ConanCenter is active. The others point to local servers and are enabled with `conan remote enable <name>` once the server runs, because Conan stops with an error when an active remote does not answer.

### Lockfiles

A lockfile pins the dependency graph including revisions, so a later build resolves the same packages.

```bash
./scripts/lock_consumer.sh            # Windows: scripts\lock_consumer.cmd
cd apps/consumer
conan install . -of build -s build_type=Release --lockfile=../../locks/consumer_release.lock --build=missing
cmake --preset conan-release
cmake --build --preset conan-release
```

### Upload to Artifactory

Copy `.env.example` to `.env` and set the variables, or set them in the shell or in CI. Then add the remote, log in, build and upload.

```bash
set -a; source .env; set +a
./scripts/remote_add_artifactory.sh
./scripts/build_all_packages.sh
./scripts/upload_internal.sh artifactory
```

On Windows the scripts end in `.cmd` and take the same arguments. `remote_add_artifactory.cmd` reads `.env` itself. Details are in [docs/artifactory.md](docs/artifactory.md).

### Local remote

For quick tests `conan_server` is enough. Its default user and password are `demo/demo`, set in `tools/conan_server/server.conf`.

```bash
pip install conan-server
conan_server --server_dir tools/conan_server     # keeps running, continue in a second shell
conan remote add local http://localhost:9300
conan remote login local demo -p demo
./scripts/upload_internal.sh local
```

Artifactory CE for C/C++ starts with Docker Compose.

```bash
docker compose -f tools/artifactory/docker-compose.yml up -d
```

### Using the packages in a CMake project

```bash
cd apps/consumer
conan install . -of build --build=missing -s build_type=Release -pr:b default -pr:b ../../conan-config/profiles/common
cmake --preset conan-release
cmake --build --preset conan-release
```

To pull from Artifactory instead of the local cache, add it as a remote and check its position with `conan remote list`.

## Results

CI runs the scripts of the quick start from an empty Conan cache on both systems. In the
[run of 30 December 2026](https://github.com/BenBotsch/ConanPlayground/actions/runs/52727698369) both
packages passed their test and the consumer printed the line above.

| System | Compiler | `hello` | `adder` | Consumer |
|---|---|---|---|---|
| Ubuntu 24.04 | GCC 13.3.0 | 1 of 1 test passed | 1 of 1 test passed | runs |
| Windows | MSVC 19.52 | 1 of 1 test passed | 1 of 1 test passed | runs |

## Limits

- The packages are examples of a few lines. They show the way through Conan, not a library design.
- The accounts and passwords of the local servers are defaults for the own machine. Do not expose
  these servers to a network.
- CI does not upload to a remote. The steps with `conan_server` and Artifactory are only tested by
  hand.

## Project layout

```text
packages/        recipes, sources and test_package of hello and adder
apps/consumer/   program that uses both packages
conan-config/    profile common and the list of remotes
locks/           lockfiles of the consumer for Debug and Release
scripts/         the steps, mostly as .sh and .cmd
tools/           conan_server configuration and Docker Compose file for Artifactory CE
docs/            Artifactory in detail
```

## License

MIT, see [LICENSE](LICENSE).
