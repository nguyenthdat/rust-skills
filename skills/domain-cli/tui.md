# Terminal UI

**Default: `ratatui` with `crossterm`.** `tokio` when the app also waits for the network or for background work.

- **State** is an enum, one variant per screen. **`update`** changes it from a message, with no terminal and no I/O. **`draw`** only shows it.
- `ratatui::try_init` turns on raw mode and the alternate screen, and installs a panic hook that restores the terminal.
  Call `ratatui::restore` on every normal way out, also after an error.
- The hook also runs when a spawned task panics. Await the task and leave the loop on its error, as below.
- `draw` picks up a new terminal size by itself. A resize event only has to cause the next `draw`.
- Accept only `KeyEventKind::Press`: some terminals also send release events.
- Never block the loop. Slow work runs in a task and comes back as a message.
- Do not print while the UI is open. Send `tracing` output to a file.
- Without tokio, use `crossterm::event::poll` with a timeout, then `read`.

Features: `crossterm` with `event-stream`; `tokio` with `macros`, `rt-multi-thread`, `time`. Use the `crossterm` version that `ratatui` uses.

```rust,crates
use std::time::Duration;

use crossterm::event::{Event, EventStream, KeyCode, KeyEventKind};
use futures::StreamExt;
use ratatui::{
    DefaultTerminal, Frame,
    style::Style,
    widgets::{Block, List, ListState},
};

/// What is on screen. Each variant holds only what that screen needs.
enum Screen {
    Loading { ticks: usize },
    Ready { items: Vec<String>, list: ListState },
    Quit,
}

enum Msg {
    Tick,
    Loaded(Vec<String>),
    Up,
    Down,
    Quit,
}

/// All decisions are here: no terminal, no I/O.
fn update(screen: &mut Screen, msg: Msg) {
    match (screen, msg) {
        (screen, Msg::Quit) => *screen = Screen::Quit,
        (screen @ Screen::Loading { .. }, Msg::Loaded(items)) => {
            let list = ListState::default().with_selected(Some(0));
            *screen = Screen::Ready { items, list };
        }
        (Screen::Loading { ticks }, Msg::Tick) => *ticks += 1,
        (Screen::Ready { list, .. }, Msg::Up) => list.select_previous(),
        (Screen::Ready { list, .. }, Msg::Down) => list.select_next(),
        _ => {}
    }
}

fn draw(frame: &mut Frame, screen: &mut Screen) {
    match screen {
        Screen::Loading { ticks } => {
            let dots = ".".repeat(*ticks % 4);
            frame.render_widget(format!("Loading{dots}"), frame.area());
        }
        Screen::Ready { items, list } => {
            let widget = List::new(items.iter().map(String::as_str))
                .block(Block::bordered().title("Files"))
                .highlight_style(Style::new().reversed());
            frame.render_stateful_widget(widget, frame.area(), list);
        }
        Screen::Quit => {}
    }
}

fn to_msg(event: Event) -> Option<Msg> {
    match event {
        Event::Key(key) if key.kind == KeyEventKind::Press => match key.code {
            KeyCode::Char('q') | KeyCode::Esc => Some(Msg::Quit),
            KeyCode::Up => Some(Msg::Up),
            KeyCode::Down => Some(Msg::Down),
            _ => None,
        },
        _ => None,
    }
}

async fn load() -> Vec<String> {
    tokio::time::sleep(Duration::from_secs(1)).await;
    vec!["a.txt".into(), "b.txt".into()]
}

async fn run(terminal: &mut DefaultTerminal) -> anyhow::Result<()> {
    let mut screen = Screen::Loading { ticks: 0 };
    let mut events = EventStream::new();
    let mut tick = tokio::time::interval(Duration::from_millis(250));
    let mut loading = tokio::spawn(load());

    while !matches!(screen, Screen::Quit) {
        terminal.draw(|frame| draw(frame, &mut screen))?;
        let msg = tokio::select! {
            event = events.next() => match event {
                Some(event) => to_msg(event?),
                None => Some(Msg::Quit),
            },
            items = &mut loading, if matches!(screen, Screen::Loading { .. }) => {
                Some(Msg::Loaded(items?))
            }
            _ = tick.tick() => Some(Msg::Tick),
        };
        if let Some(msg) = msg {
            update(&mut screen, msg);
        }
    }
    Ok(())
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let mut terminal = ratatui::try_init()?;
    let result = run(&mut terminal).await;
    ratatui::restore();
    result
}

#[cfg(test)]
mod tests {
    use super::*;
    use ratatui::{Terminal, backend::TestBackend};

    #[test]
    fn loaded_items_are_listed_and_selectable() {
        let mut screen = Screen::Loading { ticks: 0 };
        update(&mut screen, Msg::Loaded(vec!["a.txt".into(), "b.txt".into()]));
        update(&mut screen, Msg::Down);
        assert!(matches!(&screen, Screen::Ready { list, .. } if list.selected() == Some(1)));

        let mut terminal = Terminal::new(TestBackend::new(9, 4)).unwrap();
        terminal.draw(|frame| draw(frame, &mut screen)).unwrap();
        let mut expected = ratatui::buffer::Buffer::with_lines([
            "┌Files──┐",
            "│a.txt  │",
            "│b.txt  │",
            "└───────┘",
        ]);
        expected.set_style(ratatui::layout::Rect::new(1, 2, 7, 1), Style::new().reversed());
        terminal.backend().assert_buffer(&expected);
    }
}
```

`update` is tested as a plain function. `TestBackend` checks what `draw` puts on screen, including the style.
