# Rust Compiler Error Code Index

Quick lookup table: Error code → Skill routing

## Ownership & Lifetimes (mechanic-ownership)

| Error Code | Message | Skill | Common Fix |
|------------|---------|-------|------------|
| E0382 | use of moved value | mechanic-ownership | Use `clone()`, restructure ownership |
| E0597 | borrowed value does not live long enough | mechanic-ownership | Extend lifetime, restructure scopes |
| E0499 | cannot borrow as mutable more than once | mechanic-ownership | Use `RefCell`, restructure code |
| E0502 | cannot borrow as mutable while immutable borrow exists | mechanic-ownership | Split borrows, use interior mutability |
| E0506 | cannot assign to borrowed value | mechanic-ownership | Drop borrow before assignment |
| E0507 | cannot move out of borrowed content | mechanic-ownership | Use `clone()`, `take()`, or restructure |
| E0515 | cannot return reference to local variable | mechanic-ownership | Return owned value, use lifetime params |
| E0716 | temporary value dropped while borrowed | mechanic-ownership | Bind to variable, extend lifetime |
| E0621 | explicit lifetime required in the type | mechanic-ownership | Add lifetime annotations |

## Mutability (mechanic-mutability)

| Error Code | Message | Skill | Common Fix |
|------------|---------|-------|------------|
| E0596 | cannot borrow as mutable | mechanic-mutability | Add `mut`, use interior mutability |

## Type System (mechanic-zero-cost)

| Error Code | Message | Skill | Common Fix |
|------------|---------|-------|------------|
| E0277 | the trait bound `X` is not satisfied | mechanic-zero-cost / mechanic-concurrency | Implement trait, add bound, use `dyn` |
| E0308 | mismatched types | mechanic-zero-cost | Type conversion, fix generics |
| E0599 | no method named `X` found for type `Y` | mechanic-zero-cost | Import trait, check types |

## Concurrency (mechanic-concurrency)

| Error Code | Message | Skill | Common Fix |
|------------|---------|-------|------------|
| E0277 (Send) | `X` cannot be sent between threads safely | mechanic-concurrency | Use `Arc`, ensure `Send` |
| E0277 (Sync) | `X` cannot be shared between threads safely | mechanic-concurrency | Use `Mutex`, ensure `Sync` |

## Ecosystem (design-ecosystem)

| Error Code | Message | Skill | Common Fix |
|------------|---------|-------|------------|
| E0425 | cannot find value `X` in this scope | design-ecosystem | Import with `use`, check visibility |
| E0433 | failed to resolve: could not find `X` | design-ecosystem | Add dependency, fix path |
| E0603 | `X` is private | design-ecosystem | Use public API, check exports |

## Quick Diagnosis Flow

```
Compiler Error
    ↓
Contains "moved" or "borrow"?
    → mechanic-ownership
    ↓
Contains "mutable"?
    → mechanic-mutability
    ↓
Contains "Send" or "Sync" or "thread"?
    → mechanic-concurrency
    ↓
Contains "trait bound" or "type"?
    → mechanic-zero-cost
    ↓
Contains "cannot find" or "private"?
    → design-ecosystem
```

## Common Error Patterns

### "value moved here" → mechanic-ownership
```rust
let s = String::from("hello");
let s2 = s;  // s moved here
println!("{}", s);  // E0382: use of moved value
```

### "does not live long enough" → mechanic-ownership
```rust
fn dangling() -> &str {
    let s = String::from("hello");
    &s  // E0597: s does not live long enough
}
```

### "cannot be sent between threads" → mechanic-concurrency
```rust
let rc = Rc::new(42);
thread::spawn(move || {
    println!("{}", rc);  // E0277: Rc<i32> cannot be sent
});
```

### "trait bound not satisfied" → mechanic-zero-cost
```rust
fn print_debug<T: Debug>(t: T) {
    println!("{:?}", t);
}
print_debug(SomeType);  // E0277 if SomeType: !Debug
```
