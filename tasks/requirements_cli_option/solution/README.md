# logship

Ships log files to the log collector in batches.

    python3 -m logship app.log worker.log

## Options

Every option can be given on the command line, in the environment, or in
the config file (`logship.toml`, or the file `--config` names). The command
line wins over the environment, and the environment over the file.

| Option | Environment | Config key | Default | Meaning |
|---|---|---|---|---|
| `--endpoint URL` | `LOGSHIP_ENDPOINT` | `endpoint` | `http://localhost:9880/ingest` | collector URL |
| `--batch-size N` | `LOGSHIP_BATCH_SIZE` | `batch_size` | 500 | lines per request, at least 1 |
| `--retries N` | `LOGSHIP_RETRIES` | `retries` | 3 | times a failed request is retried, 0 or more |
| `--timeout SECONDS` | `LOGSHIP_TIMEOUT` | `timeout` | 10 | seconds to wait for the collector to answer a request, more than 0 |

See `logship.toml.example` for a config file with every key.
