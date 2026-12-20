# Labs

Small, self-contained projects for exploring software design and infrastructure through
working implementations and tests.

## Projects

| Project | What it explores | Tools |
| --- | --- | --- |
| [Rate limiter](projects/rate-limiter/java/README.md) | Comparing four rate limiting algorithms with the same set of tests. | Java, JUnit, jqwik |
| [Pi homelab](projects/pi-homelab/README.md) | Provisioning a Raspberry Pi for Hermes Agent and testing the configuration in a disposable VM. | Python, pyinfra, Lima, Docker |

Each topic lives under `projects/`. Individual implementations have their own tooling,
setup instructions and tests.

## Conventions

- Run `pre-commit install` once after cloning.
- [EditorConfig](.editorconfig) defines shared formatting rules. [Git attributes](.gitattributes)
  control line endings and diffs.
- Write commit messages as `type(scope): summary` with a short, imperative summary.
  Use the project name as the scope or `repo` for shared changes.
  For example, `feat(rate-limiter): add sliding window support`.

## License

[MIT](LICENSE)
