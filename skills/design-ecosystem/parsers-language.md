# Language Parser: `logos` and `chumsky`

For a language that people write: one run reports every error with its position. General rules: `parsers.md`.

```rust,crates
// chumsky = { version = "0.14", features = ["pratt"] }
use chumsky::{input::ValueInput, pratt::{infix, left}, prelude::*};
use logos::Logos;

#[derive(Logos, Debug, Clone, Copy, PartialEq)]
#[logos(skip r"[ \t\n]+")]
pub enum Token {
    #[regex("[0-9]+", |lex| lex.slice().parse().ok())]
    Number(u64),
    #[token("+")]
    Plus,
    #[token("*")]
    Star,
    #[token("(")]
    Open,
    #[token(")")]
    Close,
    /// Text that is no token. The parser reports it with its position.
    Unknown,
}

#[derive(Debug, PartialEq)]
pub enum Expr {
    Number(u64),
    Add(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
    /// Stands for a part with an error, so that the rest is still checked.
    Invalid,
}

fn expr<'t, I>() -> impl Parser<'t, I, Expr, extra::Err<Rich<'t, Token>>>
where
    I: ValueInput<'t, Token = Token, Span = SimpleSpan>,
{
    recursive(|expr| {
        let number = select! { Token::Number(n) => Expr::Number(n) }.labelled("number");
        let group = expr
            .delimited_by(just(Token::Open), just(Token::Close))
            .recover_with(via_parser(nested_delimiters(Token::Open, Token::Close, [], |_| Expr::Invalid)));
        number.or(group).pratt((
            infix(left(1), just(Token::Plus), |a, _, b, _| Expr::Add(Box::new(a), Box::new(b))),
            infix(left(2), just(Token::Star), |a, _, b, _| Expr::Mul(Box::new(a), Box::new(b))),
        ))
    })
}

/// Returns what could be read, and all errors with their byte range.
pub fn parse(source: &str) -> (Option<Expr>, Vec<Rich<'static, Token>>) {
    let tokens: Vec<(Token, SimpleSpan)> = Token::lexer(source)
        .spanned()
        .map(|(token, span)| (token.unwrap_or(Token::Unknown), span.into()))
        .collect();
    let end = SimpleSpan::from(source.len()..source.len());
    let input = tokens.as_slice().split_token_span(end);
    let (tree, errors) = expr().parse(input).into_output_errors();
    (tree, errors.into_iter().map(Rich::into_owned).collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reports_every_error_in_one_run() {
        let (tree, errors) = parse("(1 + ) * (2 $ 3) + 4");
        assert_eq!(errors.iter().map(|error| error.span().start).collect::<Vec<_>>(), [5, 12]);
        let bad = Expr::Mul(Box::new(Expr::Invalid), Box::new(Expr::Invalid));
        assert_eq!(tree, Some(Expr::Add(Box::new(bad), Box::new(Expr::Number(4)))));
    }
}
```

Older examples for `chumsky` 0.9 do not compile with this version.
