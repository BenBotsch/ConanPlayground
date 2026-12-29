# Conan Playground

[![CI](https://github.com/BenBotsch/ConanPlayground/actions/workflows/ci.yml/badge.svg)](https://github.com/BenBotsch/ConanPlayground/actions/workflows/ci.yml)
![Conan 2](https://img.shields.io/badge/Conan-2-6699cb)
![CMake 3.23+](https://img.shields.io/badge/CMake-3.23%2B-064f8c)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A Conan 2 setup for C++ with own packages, a CMake consumer, lockfiles and uploads to Artifactory. Every step has a Bash script for Linux and macOS and a batch script for Windows.

[DockerPlayground](https://github.com/BenBotsch/DockerPlayground) uses Conan 2 for a C++20 build in Docker on Linux and Windows. More of my projects are on [my portfolio](https://portfolio.bennybotsch.workers.dev/en/).

The repository contains two example packages, `hello/0.1.0` and `adder/0.1.0`, and a consumer in `apps/consumer` that uses them through `CMakeToolchain` and `CMakeDeps`. Profiles and remotes live in the repository and are installed with `conan config install`. A local remote runs either as `conan_server` for quick tests or as Artifactory CE for C/C++ in Docker, which is the better choice for teams.

## Requirements

- Python 3.8 or later and Conan 2 (`pip install conan`)
- CMake 3.23 or later for the preset workflow
- GCC or Clang on Linux, Visual Studio (MSVC) on Windows

## Quick start without a server

| Step | Linux and macOS | Windows |
|---|---|---|
| Create profiles | `./scripts/init_profiles.sh` | `scripts\init_profiles.cmd` |
| Build the packages | `./scripts/build_all_packages.sh` | `scripts\build_all_packages.cmd` |
| Build the consumer from the local cache | `./scripts/build_consumer.sh` | `scripts\build_consumer.cmd` |

## Configuration in the repository

```bash
./scripts/install_conan_config.sh     # Windows: scripts\install_conan_config.cmd
```

The profile `common` sets Ninja as the CMake generator and pulls `cmake` and `ninja` as `tool_requires` through Conan. Of the remotes in `conan-config/remotes.json` only ConanCenter is active. The others point to local servers and are enabled with `conan remote enable <name>` once the server runs, because Conan stops with an error when an active remote does not answer.

## Lockfiles

A lockfile pins the dependency graph including revisions, so a later build resolves the same packages.

```bash
./scripts/lock_consumer.sh            # Windows: scripts\lock_consumer.cmd
cd apps/consumer
conan install . -of build -s build_type=Release --lockfile=../../locks/consumer_release.lock --build=missing
cmake --preset conan-release
cmake --build --preset conan-release
```

## Upload to Artifactory

Copy `.env.example` to `.env` and set the variables, or set them in the shell or in CI. Then add the remote, log in, build and upload.

```bash
set -a; source .env; set +a
./scripts/remote_add_artifactory.sh
./scripts/build_all_packages.sh
./scripts/upload_internal.sh artifactory
```

On Windows the scripts end in `.cmd` and take the same arguments. `remote_add_artifactory.cmd` reads `.env` itself. Details are in [docs/artifactory.md](docs/artifactory.md).

## Local remote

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

## Using the packages in a CMake project

```bash
cd apps/consumer
conan install . -of build --build=missing -s build_type=Release -pr:b default -pr:b ../../conan-config/profiles/common
cmake --preset conan-release
cmake --build --preset conan-release
```

To pull from Artifactory instead of the local cache, add it as a remote and check its position with `conan remote list`.

## License

MIT, see [LICENSE](LICENSE).
