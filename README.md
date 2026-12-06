# Labs

A collection of small, self-contained projects created to explore implementation
techniques around time, concurrency, and correctness.

The focus is on clarity and learning, not on providing production-ready libraries.

---

## Repository structure

```text
labs
└── projects
    ├── rate-limiter
    │   └── java
    └── ...
```

Each directory under `projects/` represents a separate topic.

A topic may have one or more language implementations.
Each language implementation is fully independent:
- its own build
- its own tooling
- its own tests

---

## Conventions

### Code style
- Common editor settings live in `.editorconfig`
- Line endings and diffs are normalized via `.gitattributes`

### Commits
Run `pre-commit install` once after cloning. Use `type(scope): summary` with a
short, imperative summary, e.g. `feat(rate-limiter): add sliding window support`.
Use the project name as the scope, or `repo` for shared changes.

---

## Projects

- **Rate limiter**:
Token Bucket and Spacing (Leaky) Bucket implementations with tests
→ [Java implementation](projects/rate-limiter/java)

---

## License

MIT — see `LICENSE`.
