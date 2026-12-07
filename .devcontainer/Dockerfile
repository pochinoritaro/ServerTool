FROM python:3.15-slim

COPY --from=ghcr.io/astral-sh/uv:0.12.7 /uv /uvx /bin/

ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=1000

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        git \
        openssh-client \
        postgresql-client \
        sudo \
    && groupadd --gid ${USER_GID} ${USERNAME} \
    && useradd \
        --uid ${USER_UID} \
        --gid ${USER_GID} \
        --create-home \
        --shell /bin/bash \
        ${USERNAME} \
    && echo "${USERNAME} ALL=(root) NOPASSWD:ALL" \
        > /etc/sudoers.d/${USERNAME} \
    && chmod 0440 /etc/sudoers.d/${USERNAME} \
    && rm -rf /var/lib/apt/lists/*

RUN git config --system --add safe.directory /workspaces/server-tool

RUN install --directory --owner=${USERNAME} --group=${USERNAME} \
        /home/${USERNAME}/.codex \
        /home/${USERNAME}/.vscode-server

COPY --chown=${USERNAME}:${USERNAME} .devcontainer/AGENTS.md /home/${USERNAME}/.codex/AGENTS.md
COPY --chown=${USERNAME}:${USERNAME} .devcontainer/config.toml /home/${USERNAME}/.codex/config.toml

USER ${USERNAME}
