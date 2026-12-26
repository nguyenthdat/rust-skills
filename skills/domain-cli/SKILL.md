---
name: domain-cli
description: "Use when building CLI tools. Keywords: CLI, command line, terminal, clap, clap_complete, argument parsing, subcommand, interactive, TUI, ratatui, crossterm, indicatif, progress bar, colored output, shell completion, bash, zsh, fish, nushell, config file, environment variable, 命令行, 终端应用, 参数解析"
globs: ["**/Cargo.toml"]
disable-model-invocation: true
---

# CLI

> **Layer 3: Domain Constraints**. Full-screen terminal app: [`tui.md`](tui.md).

**Default: `clap` with derive. Every CLI ships shell completion with `clap_complete`.**

| Need | Crate |
|------|-------|
| Arguments, subcommands, environment variables | `clap` (features `derive`, `env`) |
| Shell completion | `clap_complete`; `clap_complete_nushell` for Nushell |
| Config file | `config` |
| Errors in `main` | `anyhow` |
| Progress / prompts | `indicatif` / `dialoguer` (both draw on stderr) |
| Colors | `owo-colors` printed through `anstream`, which adapts to pipes and terminals |
| Tests of the binary | `assert_cmd` |

## Rules

- Results go to stdout. Errors, progress and diagnostics go to stderr. Diagnostics use `tracing`, see `design-ecosystem`.
- Order of settings: arguments, environment, config file, defaults.
- Exit with non-zero on failure. `main` returning `Err` gives 1, a `clap` usage error gives 2.
- A fixed set of values is an enum with `ValueEnum`, not `String`: `clap` checks it, and help and completion list it.
- Doc comments on arguments are the help text.

```rust,crates
use std::{io, path::PathBuf};

use anyhow::Context;
use clap::{CommandFactory, Parser, Subcommand, ValueEnum, ValueHint};
use clap_complete::{Shell, generate};

/// Count things in text files.
#[derive(Parser)]
#[command(name = "myapp", version)]
struct Cli {
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Count one unit in a file
    Count {
        #[arg(value_hint = ValueHint::FilePath)]
        path: PathBuf,
        #[arg(short, long, value_enum, env = "MYAPP_UNIT", default_value_t = Unit::Lines)]
        unit: Unit,
    },
    /// Print the completion script for a shell
    Completions { shell: Shell },
}

#[derive(Clone, Copy, ValueEnum)]
enum Unit {
    Lines,
    Words,
}

fn main() -> anyhow::Result<()> {
    match Cli::parse().command {
        Command::Count { path, unit } => {
            let text = std::fs::read_to_string(&path)
                .with_context(|| format!("cannot read {}", path.display()))?;
            let count = match unit {
                Unit::Lines => text.lines().count(),
                Unit::Words => text.split_whitespace().count(),
            };
            println!("{count}");
        }
        Command::Completions { shell } => {
            generate(shell, &mut Cli::command(), "myapp", &mut io::stdout());
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn definition_is_valid() {
        Cli::command().debug_assert();
    }
}
```

## Completion

- **At run time** (default): the `completions` subcommand above. The user runs
  `myapp completions fish > ~/.config/fish/completions/myapp.fish`. `Shell` covers bash, elvish, fish, PowerShell and zsh.
- **At build time**, for packages: call `clap_complete::generate_to` for each `Shell` in `build.rs`, with the `Cli` type in its own file.
- **Nushell**: the same `generate`, with `clap_complete_nushell::Nushell` as the shell.
- Set `value_hint` on every path argument: `FilePath`, `DirPath`, `ExecutablePath`.
- Completing values that are known only at run time needs the `unstable-dynamic` feature. Do not make it the default.
