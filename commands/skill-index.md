# /skill-index

Query Rust skills by meta-question category or technical subcategory.

## Usage

```
/skill-index <query>
```

## Parameters

- `query` (required): Meta-question code (e.g., `mechanic-ownership`), tech category (e.g., `200`), or keyword

## Examples

```
/skill-index mechanic-ownership             # Memory ownership skills
/skill-index mechanic-concurrency             # Concurrency skills
/skill-index 200             # Web development (Axum)
/skill-index 250             # Tokio runtime
/skill-index ownership       # Search by keyword
/skill-index tokio           # Search by crate name
```

## Query Format

### By Meta-Question (XX)
- `mechanic-ownership` - Memory Ownership & Lifetimes
- `mechanic-resource` - Resource Management Balance
- `mechanic-mutability` - Mutability Boundaries
- `mechanic-zero-cost` - Zero-Cost Abstractions
- `mechanic-type-driven` - Type-Driven Design
- `mechanic-error-handling` - Error Handling Philosophy
- `mechanic-concurrency` - Concurrency Correctness
- `design-domain` - Domain Constraint Mapping
- `design-performance` - Performance Optimization Model
- `design-ecosystem` - Ecosystem Integration
- `design-lifecycle` - Domain Lifecycle
- `design-domain-error` - Domain Error Patterns
- `design-mental-model` - Mental Model Construction
- `design-anti-pattern` - Error Pattern Recognition

### By Tech Category (YYY)
- `001-099` - Language Core
- `100-199` - Standard Library
- `200-299` - Web Development
- `250-299` - Async/Concurrency
- `400-499` - Data Processing
- `500-599` - Systems Programming
- `700-799` - Embedded Development
- `800-899` - Cross-Language Integration
- `850-899` - Toolchain & Build

### By Domain Extension
- `F*` - FinTech
- `M*` - Machine Learning
- `CN*` - Cloud Native
- `IoT*` - Internet of Things

## Output

Returns matching skills with:
- Category code and name
- Related technical subcategories
- Key concepts and keywords
- Cognitive level range (L0-L4)
