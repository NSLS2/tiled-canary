FROM ghcr.io/prefix-dev/pixi:latest

WORKDIR /work

# Copy pixi project files
COPY pixi.toml pixi.lock ./

# Install dependencies (uses the lockfile for reproducibility)
RUN pixi install

# Copy application source
COPY tiled_canary/ ./tiled_canary/

CMD ["pixi", "run", "python", "tiled_canary/tiled_check.py"]
