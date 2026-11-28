# Security and operational boundaries

CSForge is a single-user local tool. Bind FastAPI and Vite to loopback. The API is not authenticated for shared-network use. Local Host/Origin checks and a required custom mutation header protect against ordinary unsolicited browser mutations; they are not a defense against a malicious local process.

Submitted source is treated as untrusted. The backend invokes fixed Docker commands without a shell. It never calls a host compiler or interpreter on submitted code. All five language adapters use a disposable Linux container with:

* No networking and no automatic image pulls.
* Read-only container root filesystem and source bind mount.
* Non-root UID/GID 1000, all capabilities dropped, no new privileges.
* One CPU, 768 MB memory, no additional swap, a 64-process limit, and a bounded 512-file-descriptor allowance for compiler tooling.
* Bounded tmpfs working directories: 128 MB workspace and 32 MB temp.
* 20-second compilation deadline, 4-second deadline per case, and 65-second outer container deadline.
* 256 KB per-file limit for ordinary program execution and 32 MB during ordinary compilation. .NET's sparse memory-backed JIT mapping is incompatible with this per-file limit, so .NET uses the container's aggregate limits: 768 MB real memory and 160 MB combined writable filesystem mounts. Captured output remains bounded for every language.
* Captured program stdout/stderr limited to 64 KiB each, with truncation shown; the host bounds the runner response to approximately 2 MB and stops excessive output.
* Explicit container cleanup on completion, timeout, and failure. One execution is permitted at a time per backend process.

Docker's default seccomp profile remains enabled. Container isolation depends on the Docker engine and its Linux VM/kernel; it is not a guarantee against all container escapes. This build is intended for personal programming exercises, not a public judge. Keep Docker Desktop and base images updated. Do not expose the Docker socket or enable privileged mode for execution.

The runner creates an owner-only `XDG_RUNTIME_DIR` for .NET's user-scoped mutexes. This follows the [Microsoft runtime guidance for container UIDs without a user-database entry](https://learn.microsoft.com/en-us/dotnet/core/compatibility/core-libraries/11/named-mutexes-unix-default-scope).

Project paths reject absolute names, drive letters, traversal, NULs, unsupported extensions, and duplicate case-insensitive paths. Projects allow 30 files, 300,000 characters per file, and 1 MB aggregate UTF-8 source. Execution uses a fresh validated copy, so user file names cannot become shell commands. ZIP import is not supported. Backup restore also validates paths and relationships before replacing data.

Python AST parsing and Ruff analysis read source without importing or executing it. These checks are bounded, but they cannot establish logical correctness or infer all complexity bounds. AI output is untrusted: schema validation checks structure and locations, not truth. A suggestion is not counted correct merely because a provider produced it.

AI endpoint, key and model are configured only through server environment variables. Remote providers require HTTPS; loopback HTTP is allowed for local providers. Keys are absent from browser bundles, settings responses, and JSON backups. Source code and responses are sent to a provider only after an explicit AI action. Provider exceptions return a generic error without echoing credentials or remote response bodies.

SQLite files, notes, code, prompts, and transcripts are stored unencrypted on the local disk. Protect the Windows account and backups accordingly. `.gitignore` excludes `.env`, local databases, user backups under `data/local/`, dependencies and generated assets. JSON backup export itself contains personal data and should be stored privately.

Reference material: [Docker security model](https://docs.docker.com/engine/security/) and [OpenAI structured model output documentation](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=chat). Provider JSON mode requires application-side schema validation; it does not establish the correctness of model claims.

## Database playground isolation

SQL is executed by a fixed trusted adapter inside the existing restricted Python container. It uses a separate in-memory SQLite database, never the application database. ATTACH/DETACH, external-file functions, extension loading, virtual tables and user PRAGMAs are denied. A progress handler interrupts long queries; SQLite page, text, column and compound-query limits apply. At most 200 result rows are returned and saved dumps are limited to 25 KB. Snapshot import restores table-order-independent data then checks foreign keys before enabling user queries. Unclosed explicit user transactions fail without saving a snapshot.

MongoDB runs `csforge-mongodb:local` as UID 999 in a disposable container: no network access or host ports, read-only root, capabilities dropped, no-new-privileges, one CPU, 1 GB memory/no extra swap, 128 processes, 1024 file descriptors, 256 MB database tmpfs and 64 MB temporary tmpfs. A fixed mongod/mongosh adapter initializes a local single-node replica set to support real transactions. Server-side scripting is disabled; user input is parsed as EJSON data, never evaluated. The adapter accepts a fixed operation/stage allowlist and rejects `$where`, `$function`, `$accumulator`, `$out` and `$merge`. Query time, nesting, pipeline length, transaction length, result size, collection size and snapshot size are bounded. The outer deadline is 45 seconds and captured output is limited to about 2 MB. Index-build minimum free space is set to 16 MB for the bounded temporary filesystem.

Each MongoDB collection is limited to 300 documents, result rows to 200, and serialized snapshots to approximately 35 KB. These are educational limits, not a production database service. Database operations share the per-backend execution semaphore with program execution. Fresh exercise fixtures are separate from personal free-query snapshots. Optimistic revision checks prevent one tab silently overwriting another tab's saved dataset.
