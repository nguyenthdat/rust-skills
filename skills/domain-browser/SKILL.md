---
name: domain-browser
description: "Use when Rust code drives a browser: scraping rendered pages, form filling, screenshots, PDF, end-to-end tests. Keywords: browser automation, headless Chrome, Chromium, Chrome DevTools Protocol, CDP, chromiumoxide, fantoccini, WebDriver, geckodriver, screenshot, scraping"
disable-model-invocation: true
---

# Browser Automation

> **Layer 3: Domain Constraints**

**Default: `chromiumoxide`**, an async client for Chrome and Chromium over the DevTools Protocol. It runs on tokio only.

| Need | Use |
|------|-----|
| The data is in the HTML or behind a JSON endpoint | No browser: an HTTP client, see `domain-web` |
| Chrome or Chromium, with network events, PDF, any DevTools command | `chromiumoxide` |
| Firefox, Safari or several browsers | `fantoccini` over WebDriver. It needs a running driver such as `geckodriver` |

```rust,crates
use std::time::Duration;

use chromiumoxide::error::CdpError;
use chromiumoxide::{Browser, BrowserConfig, Element, Page};
use futures::StreamExt;
use tokio::time::{sleep, timeout};

#[derive(Debug, thiserror::Error)]
enum ScrapeError {
    #[error("browser config: {0}")]
    Config(String),
    #[error(transparent)]
    Cdp(#[from] CdpError),
    #[error("no element matched `{0}` in time")]
    Missing(&'static str),
}

/// `find_element` looks once. Pages that render late need polling.
async fn wait_for(page: &Page, selector: &'static str) -> Result<Element, ScrapeError> {
    let poll = async {
        loop {
            if let Ok(element) = page.find_element(selector).await {
                return element;
            }
            sleep(Duration::from_millis(100)).await;
        }
    };
    timeout(Duration::from_secs(10), poll)
        .await
        .map_err(|_| ScrapeError::Missing(selector))
}

async fn read_price(browser: &Browser, url: &str) -> Result<Option<String>, ScrapeError> {
    let page = browser.new_page(url).await?;
    let price = wait_for(&page, "#price").await?.inner_text().await?;
    page.close().await?;
    Ok(price)
}

#[tokio::main]
async fn main() -> Result<(), ScrapeError> {
    let config = BrowserConfig::builder()
        .new_headless_mode()
        .respect_https_errors()
        .build()
        .map_err(ScrapeError::Config)?;
    let (mut browser, mut handler) = Browser::launch(config).await?;
    // Nothing happens in the browser unless this task keeps polling the handler.
    let events = tokio::spawn(async move { while handler.next().await.is_some() {} });

    let url =
        "data:text/html,<script>setTimeout(()=>document.body.innerHTML='<b id=price>42</b>',500)</script>";
    let price = read_price(&browser, url).await;

    // Close on success and on error. Dropping `Browser` only kills Chrome in the background.
    browser.close().await?;
    browser.wait().await.map_err(CdpError::Io)?;
    events.abort();
    println!("{:?}", price?);
    Ok(())
}
```

## Rules

- **Poll the handler** in its own task. Without it every call waits forever.
- **Wait for a condition, not for a time.** Poll for the element or state you need, with a deadline.
- One `Browser`, many pages. Limit open pages with a semaphore, and close each page.
- Set `user_data_dir` per process. By default every process shares one folder in the temp directory.
- HTTPS errors are ignored by default. Call `respect_https_errors()`.
- Keep the sandbox on. `no_sandbox()` is only for a container that already isolates the browser.
- Treat page content as untrusted input: parse it into your own types at the boundary.
- For a DevTools command without a method, send its type with `page.execute(...)`.
- Test against pages you serve yourself, not live sites.
- The first build is slow: the crate contains about 60,000 generated lines.
