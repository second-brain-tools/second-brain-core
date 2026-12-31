# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Until 1.0, a minor version
may change the interfaces.

## [Unreleased]

### Fixed

- **`html_to_text` no longer shows the `<summary>` of a hidden `<details>`.** A
  `<details>` hidden by the `hidden` attribute or its style (open or closed) let its
  `<summary>` text through, because it was counted the same as a closed one; only a
  closed `<details>` that nothing hides now shows its `<summary>`.

## [0.3.0] — Not ready yet

A server whose store holds items it can't read yet (notes that are still encrypted,
say) can now say how many, instead of passing over them in silence.

### Added

- **`SyncStats` counts the items a sync got no text for, by reason**
  (second-brain-joplin #119): `not_ready` and `hidden`, as the source answered
  (`Skip`). Both default to 0. An item that isn't ready is looked at again by every
  sync, so `not_ready` is how many there are now.
- **`make_healthz(counts=…)` adds numbers to `/healthz`** beside its two booleans. They
  never change the status; one that can't be had is null.

### Fixed

- The README's module table lists `errors`, which it had left out.
- The error HTTP mode gives without sign-in points to the server's
  `docs/remote-access.md`, since this library has no such page; each server has its own.

## [0.2.0] — Outside text

The text cleaner the mail server kept to itself, shared, so that a calendar server can
clean invitations the same way without a second copy.

### Added

- **`textclean`: text other people wrote, made safe to hand to a model**, moved here from
  second-brain-imap with its tests (second-brain-joplin #107): `clean`, `clean_line`,
  `tidy` and `html_to_text`, unchanged in behaviour.
  - `outside_text_notice(fields, source)`: the sentence an answer that carries such text
    puts first. Each server names its own fields, so the model reads exactly which to
    distrust.
  - `UNREADABLE_HTML` now reads "[This HTML could not be turned into text.]", not
    "This message's HTML", since the HTML may not be a message.
- **`testing.check_no_invisible_characters`**, the check that no source or test file holds
  an invisible or bidirectional character, which each server ran as its own copy. It
  splits on newlines only, so a line or paragraph separator is caught too; the copy it
  replaces split on them and missed them.

## [0.1.1] — The client's registered name

### Fixed

- **`client=` now gives the name the client registered under at sign-in** (second-brain-joplin
  #92). FastMCP's OAuth proxy hands each request the token its upstream verifier built, whose
  client id is the GitHub user's, so the registration was never found and every line fell
  back to the name in the MCP handshake. A token the proxy issued now carries the id of the
  client it was issued to (`GitHubSignIn`, which `build_auth` returns). The caller (`caller=`)
  and the allow-list read the GitHub id, as before.
  - A token that expires between the proxy's check and this one is refused, as an
    expired token is, so the client refreshes it.
  - `client=` names a sign-in, not an app: every app that reaches a server through one
    connector shares its registration, and so its name.

## [0.1.0] — First cut

The serving pieces the Second Brain servers shared as copies, written once: sign-in,
the audit log (now naming the client), HTTP serving and its guardrails, the settings
files, the error a client sees, and the security checks each server runs on itself.
With the `semantic` extra, the search engine, by meaning and by words.

### Added

- **The shared serving pieces of the Second Brain servers**, moved here from
  second-brain-joplin and second-brain-imap, which carried copies of them
  (second-brain-joplin #91):
  - `Server`, the description every piece takes, so nothing here names a product;
  - `env`: a named env file *or* a checkout's `.env`, never both, and readers that
    never raise: a bad value reads as `None`, for the server to record and refuse;
  - `auth`: GitHub sign-in with an allow-list of numeric ids;
  - `audit`: the audit line, naming a server's own failures by class; the per-caller
    rate limit; the logging set-up;
  - `remote` and `health`: HTTP options and guardrails, the transport choice, the
    middleware stack, the run calls, and `/healthz` with an optional cache;
  - `failure`: a planned failure's sentence, or a fixed one for anything else, and
    `guarded`, a tool decorator so nothing unplanned escapes a tool;
  - `recent` and `annotations`;
  - `testing`: the security regression checks each server runs on itself.
- **The audit line names the client** (`client=`; second-brain-joplin #92): the name
  it registered under at sign-in, else the name it gives in the MCP handshake (or in
  each request, on protocols without one), else the first word of its `User-Agent`,
  else `unknown`. Letters, digits and `._/-` only, at most 40 characters, so a hostile
  value can't break or forge a line. It is what the client says about itself: a hint
  for the operator, never proof, and nothing is decided by it. `this_calls_client()`
  gives it to a line a tool logs itself. The tool's name (`tool=`) is cleaned the same
  way, since a client can ask for any name.
- **The search engine, as the `semantic` extra** (second-brain-joplin #93), moved here
  from second-brain-joplin so the mail server can search by meaning too:
  - `Engine` keeps an index in step with a server's `Source` (its items, their versions,
    which are visible) and searches it. A hidden item never reaches a result: with a
    filter active, every search asks the source what is visible now, whatever the
    index holds.
  - Neutral names (`item_id`, `version`). An index file from second-brain-joplin 1.2 is
    migrated in place, in one transaction, keeping every vector (sqlite-vec); a Chroma
    index from then is rebuilt by itself.
  - The index file records its layout's version, the server that owns it (a second
    server pointed at the same directory is refused, naming the variable, not the path:
    each sync would delete the other's items), and the vectors' width (a new width under the same model name now
    rebuilds the index).
  - **A word index beside the vectors** (sqlite-vec): SQLite FTS5, ignoring case and
    accents; a word hyphenated across a line break is found joined and as written.
    `Engine.word_search` applies the same visibility rule. The Chroma store says plainly
    that it has no word search, and so does a SQLite built without FTS5.
  - An index directory is made private (0700) and the index file 0600, ones made
    before included; a full rebuild's reset is one transaction, so an interrupted
    rebuild leaves the index as it was.
  - `semantic.testing`: in-memory stand-ins (embedder, index, an index another process
    writes to, a source) for any server's tests.
- **FastMCP's "Error calling tool" log line loses its traceback** in HTTP mode. When an
  exception escaped a tool, FastMCP logged it with the exception's text, which can quote
  what was being processed. `configure_logging` (HTTP mode's log set-up) now drops the
  traceback and keeps the line; on stdio, `guarded` keeps such an exception from
  escaping in the first place.

[Unreleased]: https://github.com/second-brain-tools/second-brain-core/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/second-brain-tools/second-brain-core/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/second-brain-tools/second-brain-core/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/second-brain-tools/second-brain-core/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/second-brain-tools/second-brain-core/releases/tag/v0.1.0
