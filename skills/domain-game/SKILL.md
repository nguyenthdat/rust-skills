---
name: domain-game
description: "Use when building a game or real-time simulation in Rust: engine choice, ECS design, physics, fixed timestep, assets, headless tests. Keywords: game, gamedev, game engine, Bevy, ECS, entity component system, Rapier, bevy_rapier, avian, physics engine, wgpu, sprite, 2D, 3D, game loop, fixed timestep, 游戏开发, 游戏引擎"
disable-model-invocation: true
---

# Game Development

> **Layer 3: Domain Constraints**

**Default: `bevy` for 2D and 3D.** Before you write any Bevy code, do two things:

1. **Pin the version.** Bevy plans a release with breaking changes about every three months. Write `bevy = "0.20"`, commit
   `Cargo.lock`, and update Bevy and all its plugins together, with the migration guide, in one separate change.
2. **Fetch the newest docs, do not guess the API.** Read the `rust-learner` skill and follow it for the pinned version. It is
   manual, so open its file: `skill://rust-learner` in omp, `../rust-learner/SKILL.md` elsewhere.

| Need | Crate |
|------|-------|
| Physics in Bevy | `avian2d` / `avian3d`, built on the Bevy ECS |
| Physics that must also run without Bevy | `rapier2d` / `rapier3d`; its Bevy plugin is `bevy_rapier2d` / `bevy_rapier3d` |
| Own renderer, no engine | `wgpu` with `winit` |

Each plugin release fits one Bevy release. Check its version table before you update Bevy. Take `wgpu` types from
Bevy's own version, not from the newest `wgpu`.

## Rules

- **ECS:** small components with data only, rules in systems. An `enum` for a state, a `States` type for menu and play.
- **Order:** systems without a declared order may run in any order. Use `.chain()`, `.before()` or `.after()` where it matters.
- **Time:** game rules and physics go in `FixedUpdate` (64 steps per second by default). It can run zero or several
  times per frame, so read input before it, and interpolate what is drawn.
- **Assets:** `load` returns at once. Keep the `Handle`, since the asset is freed with the last one, and wait in a loading state
  for `is_loaded_with_dependencies`. The `file_watcher` feature reloads changed files.
- **Structure:** put the rules in a plugin that needs no window. Rendering and sound are other plugins.

## Fast Dev Builds

Run with `cargo run --features bevy/dynamic_linking`, and never ship that feature. In `Cargo.toml`:

```toml
[profile.dev]
opt-level = 1

[profile.dev.package."*"]
opt-level = 3
```

## Pattern: Rules in a Plugin, Tested Without a Window

For servers and tests: `bevy = { version = "0.20", default-features = false, features = ["std", "bevy_state"] }`.

```rust,crates
use bevy::prelude::*;

#[derive(States, Debug, Clone, Copy, PartialEq, Eq, Hash, Default)]
pub enum GameState {
    #[default]
    Menu,
    Playing,
}

/// Units per second. Every moving entity also gets a `Transform`.
#[derive(Component)]
#[require(Transform)]
pub struct Velocity(pub Vec2);

/// All rules of the game. It needs no window, so a test can run it.
pub struct RulesPlugin;

impl Plugin for RulesPlugin {
    fn build(&self, app: &mut App) {
        app.init_state::<GameState>()
            .add_systems(FixedUpdate, movement.run_if(in_state(GameState::Playing)));
    }
}

// In `FixedUpdate`, `Time` is the fixed clock: every step has the same length.
fn movement(time: Res<Time>, mut moving: Query<(&mut Transform, &Velocity)>) {
    for (mut transform, velocity) in &mut moving {
        transform.translation += (velocity.0 * time.delta_secs()).extend(0.0);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::{state::app::StatesPlugin, time::TimeUpdateStrategy};

    #[test]
    fn only_moves_while_playing() {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, StatesPlugin, RulesPlugin))
            // One frame is exactly one fixed step, however fast the test runs.
            .insert_resource(TimeUpdateStrategy::FixedTimesteps(1));
        let ship = app.world_mut().spawn(Velocity(Vec2::X * 64.0)).id();
        let x = |app: &App| app.world().get::<Transform>(ship).map(|t| t.translation.x);

        for _ in 0..10 {
            app.update();
        }
        assert_eq!(x(&app), Some(0.0));

        app.world_mut().resource_mut::<NextState<GameState>>().set(GameState::Playing);
        for _ in 0..32 {
            app.update();
        }
        assert_eq!(x(&app), Some(32.0)); // half a second at 64 steps per second
    }
}
```
