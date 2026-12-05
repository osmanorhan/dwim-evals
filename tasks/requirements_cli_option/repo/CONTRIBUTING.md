# Contributing

## Adding an option

An option is not done until it is everywhere a user looks for it:

1. the command line, with help text;
2. `config.py`: its environment variable, config key, default, type and
   validation, so that the command line, the environment and the file all
   work and are checked the same way;
3. the options table in `README.md`;
4. the man page, `docs/logship.1`;
5. `logship.toml.example`;
6. `CHANGELOG.md`, under Unreleased.

Release builds check none of this, so review does.
