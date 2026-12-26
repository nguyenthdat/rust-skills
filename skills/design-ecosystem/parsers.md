# Parsers

First look for a crate that already reads the format: `serde_json`, `toml`, `csv`, `quick-xml`, `syn` for Rust code.

| Input | Use |
|-------|-----|
| One simple line, such as `key=value` | `split_once` and `FromStr` |
| Own text or binary format, protocol, small expression language | **`winnow`** (default) |
| Language written by people, all errors in one run | **`chumsky`**, with a `logos` lexer. Show the errors with `ariadne`. See [`parsers-language.md`](parsers-language.md) |
| Split text into tokens, fast | `logos` |
| The grammar should be a file of its own | `lalrpop`: LR(1), typed result, built in `build.rs`. `pest`: PEG, untyped pairs that you convert |
| Source code of existing languages, also broken or while it is edited | `tree-sitter` with a grammar crate |

`winnow` is a fork of `nom`. Keep `nom` where a project already uses it.

## Rules

- Parse into enums and structs, and only once. Nothing after the parser looks at the text again.
- Read the whole input. Text left over is an error.
- An error says where it is and what was expected. Keep byte ranges in the tree if later steps report errors too.
- **Limit the nesting depth** of outside input, or it overflows the stack. A limit on the length is not enough: 1024 bytes of `(`
  overflowed a small `winnow` parser in a debug build. `chumsky` moves its own stack to the heap, but your code that walks or drops
  the tree does not.
- Operators with precedence: use the Pratt parser of the crate (`winnow::combinator::expression`, `chumsky::pratt`).
- Test that printing and parsing again gives the same tree, and fuzz it: `../unsafe-checker/fuzzing-and-audit.md`.

## `winnow`: a Filter Language

`cut_err` marks the point where only one reading is left. Without it, `alt` goes back and the error points to the wrong place.

```rust,crates
use winnow::{
    ascii::{alpha1, digit1, multispace0},
    combinator::{Infix, alt, cut_err, delimited, dispatch, expression, fail},
    error::{StrContext, StrContextValue::Description},
    prelude::*,
    token::any,
};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Field {
    Size,
    Age,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Op {
    Above,
    Below,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Filter {
    Compare(Field, Op, u64),
    And(Box<Filter>, Box<Filter>),
    Or(Box<Filter>, Box<Filter>),
}

#[derive(Debug, PartialEq, Eq, thiserror::Error)]
pub enum FilterError {
    #[error("more than {MAX_DEPTH} nested parentheses")]
    TooDeep,
    /// `expected` is empty if a complete filter is followed by something else.
    #[error("cannot read the filter at byte {offset}. {expected}")]
    Syntax { offset: usize, expected: String },
}

const MAX_DEPTH: usize = 32;

fn expected(what: &'static str) -> StrContext {
    StrContext::Expected(Description(what))
}

fn field(input: &mut &str) -> ModalResult<Field> {
    alpha1
        .verify_map(|word| match word {
            "size" => Some(Field::Size),
            "age" => Some(Field::Age),
            _ => None,
        })
        .parse_next(input)
}

/// After the field there is no other way to read the text, so `cut_err` stops here and reports it.
fn comparison(input: &mut &str) -> ModalResult<Filter> {
    let field = field.parse_next(input)?;
    let op = cut_err(delimited(
        multispace0,
        alt(('>'.value(Op::Above), '<'.value(Op::Below))),
        multispace0,
    ))
    .context(expected("`>` or `<`"))
    .parse_next(input)?;
    let number = cut_err(digit1.parse_to()).context(expected("a number")).parse_next(input)?;
    Ok(Filter::Compare(field, op, number))
}

fn operand(input: &mut &str) -> ModalResult<Filter> {
    let group = delimited('(', cut_err(filter), cut_err(')').context(expected("`)`")));
    let nothing = cut_err(fail).context(expected("`size`, `age` or `(`"));
    delimited(multispace0, alt((group, comparison, nothing)), multispace0).parse_next(input)
}

/// `&` binds more tightly than `|`.
fn filter(input: &mut &str) -> ModalResult<Filter> {
    expression(operand)
        .infix(dispatch! { any;
            '|' => Infix::Left(1, |_, a, b| Ok(Filter::Or(Box::new(a), Box::new(b)))),
            '&' => Infix::Left(2, |_, a, b| Ok(Filter::And(Box::new(a), Box::new(b)))),
            _ => fail,
        })
        .parse_next(input)
}

/// `parse` also fails if text is left over.
pub fn parse_filter(text: &str) -> Result<Filter, FilterError> {
    let mut depth = 0_usize;
    for byte in text.bytes() {
        match byte {
            b'(' => depth += 1,
            b')' => depth = depth.saturating_sub(1),
            _ => {}
        }
        if depth > MAX_DEPTH {
            return Err(FilterError::TooDeep);
        }
    }
    filter.parse(text).map_err(|error| FilterError::Syntax {
        offset: error.offset(),
        expected: error.inner().to_string(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn precedence_errors_and_depth() {
        let above = |n| Box::new(Filter::Compare(Field::Size, Op::Above, n));
        let or_and = Filter::Or(above(1), Box::new(Filter::And(above(2), above(3))));
        assert_eq!(parse_filter("size > 1 | size>2 & size > 3"), Ok(or_and));

        let error = parse_filter("size > 1 & (age").unwrap_err().to_string();
        assert_eq!(error, "cannot read the filter at byte 15. expected `>` or `<`");
        assert_eq!(parse_filter(&"(".repeat(100_000)), Err(FilterError::TooDeep));
    }
}
```

## `tree-sitter`: Read Source Code

```rust,crates
use streaming_iterator::StreamingIterator;
use tree_sitter::{Language, Parser, Query, QueryCursor};

/// Names and lines of all functions, also in a file that does not compile.
pub fn functions(source: &str) -> Result<Vec<(String, usize)>, Box<dyn std::error::Error>> {
    let language = Language::from(tree_sitter_rust::LANGUAGE);
    let mut parser = Parser::new();
    parser.set_language(&language)?;
    let tree = parser.parse(source, None).ok_or("parser was stopped")?;

    let query = Query::new(&language, "(function_item name: (identifier) @name)")?;
    let mut cursor = QueryCursor::new();
    let mut matches = cursor.matches(&query, tree.root_node(), source.as_bytes());
    let mut found = Vec::new();
    while let Some(hit) = matches.next() {
        for capture in hit.captures() {
            let name = capture.node.utf8_text(source.as_bytes())?.to_owned();
            found.push((name, capture.node.start_position().row + 1));
        }
    }
    Ok(found)
}
```

Pass the old tree to `parse` after an edit, and only the changed part is read again.
