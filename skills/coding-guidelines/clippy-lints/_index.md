# Clippy Lint → Rule Mapping

| Clippy Lint | Category | Fix |
|-------------|----------|-----|
| `unwrap_used` | Error | Use `?` or `expect()` |
| `redundant_clone` | Perf | Use reference |
| `await_holding_lock` | Async | Scope guard before await |
| `linkedlist` | Perf | Use Vec/VecDeque |
| `wildcard_imports` | Style | Explicit imports |
| `missing_safety_doc` | Safety | Add `# Safety` doc |
| `undocumented_unsafe_blocks` | Safety | Add `// SAFETY:` |
| `transmute_ptr_to_ptr` | Safety | Use `pointer::cast()` |
| `large_stack_arrays` | Mem | Use Vec or Box |
| `too_many_arguments` | Design | Use struct params |
| `wildcard_enum_match_arm` | Enum | List the variants instead of `_ =>` |
| `match_wildcard_for_single_variants` | Enum | Name the last variant |
| `fn_params_excessive_bools` | Enum | Two-variant enums or an options struct |
| `struct_excessive_bools` | Enum | One state enum |
| `large_enum_variant` | Enum | Box the large payload |

For unsafe-related lints → see `unsafe-checker` skill.
