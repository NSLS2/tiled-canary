FROM ghcr.io/prefix-dev/pixi:0.83.0

WORKDIR /work

# Copy pixi project files
COPY pixi.toml pixi.lock ./

# Install dependencies (uses the lockfile for reproducibility)
RUN pixi install --locked

# Copy application source
COPY tiled_canary/ ./tiled_canary/

# Run as non-root in the runtime image
RUN useradd --create-home --uid 1001 app && chown -R app:app /work
USER app

# Runtime health probe: exercise the actual canary check path so config/dependencies are validated
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
	CMD pixi run python tiled_canary/tiled_check.py || exit 1

CMD ["pixi", "run", "python", "tiled_canary/tiled_check.py"]
