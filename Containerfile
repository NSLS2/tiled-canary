FROM ghcr.io/prefix-dev/pixi:0.76.1

WORKDIR /work

# Copy pixi project files
COPY pixi.toml pixi.lock ./

# Install dependencies (uses the lockfile for reproducibility)
RUN pixi install --locked

# Copy application source
COPY tiled_canary/ ./tiled_canary/

# Run as non-root in the runtime image
RUN useradd --create-home --uid 10001 app && chown -R app:app /work
USER app

# Basic runtime health probe: verify the runtime environment can execute Python via pixi
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
	CMD pixi run python -c "import sys; sys.exit(0)" || exit 1

CMD ["pixi", "run", "python", "tiled_canary/tiled_check.py"]
