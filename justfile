default:
    @just --list

# Enable this repository's git hooks (run once per clone)
setup:
    git config core.hooksPath .githooks

# Test the Python scripts behind the git hooks and CI checks
test-hooks:
    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts

format:
    cargo fmt --all

format-check:
    cargo fmt --all -- --check

# `unsafe` is also forbidden here so that a crate that forgets
# `[lints] workspace = true` cannot use it.
# Run clippy with every warning as an error
lint:
    cargo clippy --workspace --all-targets --all-features --locked -- -D warnings -F unsafe-code

test:
    cargo test --workspace --all-features --locked

# Needs: rustup component add llvm-tools-preview && cargo install cargo-llvm-cov --locked
# Fail if tests cover less than 95% of lines
coverage:
    cargo llvm-cov --workspace --all-features --locked --fail-under-lines 95

# Needs: cargo install rust-code-analysis-cli --version 0.0.25 --locked
# Fail if a function exceeds the limit in scripts/check_complexity.py
complexity:
    rm -rf target/code-metrics
    mkdir -p target/code-metrics
    rust-code-analysis-cli --metrics --output-format json --output target/code-metrics --paths crates
    python3 scripts/check_complexity.py target/code-metrics

# Needs: cargo install cargo-coupling --version 0.5.0 --locked
# Fail if the coupling grade is below A (see scripts/check_coupling.py)
coupling:
    python3 scripts/check_coupling.py
