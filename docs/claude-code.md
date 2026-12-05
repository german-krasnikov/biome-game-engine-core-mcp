# Developer requests with Claude Code

These requests apply the shared verification contracts to repeatable editor-report fixtures. No game editor is opened for these cases.

![Replay of natural-language requests and verification results from five Claude Code runs.](assets/claude-code-terminal.svg)

Each short English request was sent to Claude Code 2.1.337. The outcomes summarize actual tool output. The visual replay is edited for clarity and pacing. The separate Desktop-style reel illustrates the same tasks without claiming a recorded Desktop session or native Desktop integration.

<details>
<summary>Reproduce the fixture and inspect the capture</summary>
<p>From this repository’s checkout, use Python 3.11+ and uv with the checked-in dependency lock. The report inputs are fixtures.</p>
<p>The capture used print mode with a five-task command allowlist and no other tools exposed. The replay shows the requests and observed outcomes, not the underlying commands.</p>
</details>

[Download the sanitized records](assets/claude-code-capture.json) or [open the terminal gallery](cli-gallery.md).

## 1. Does an idle compiler mean this editor change is clean?

No. The compiler was idle, but the active-scene scan reported one missing reference and two errors.

<details>
<summary>Recorded command and tool output</summary>
<pre><code>uv run --locked python docs/gallery-example.py verify</code></pre>
<pre><code>Compiler: idle
Reference scan: 1 missing, 2 errors (active scene)</code></pre>
</details>

## 2. Can we distinguish an idle compiler from missing evidence?

Yes. Missing compiler evidence maps to unavailable. An observed idle compiler maps to idle.

<details>
<summary>Recorded command and tool output</summary>
<pre><code>uv run --locked python docs/gallery-example.py compile</code></pre>
<pre><code>No compiler observation: unavailable
Observed idle compiler: idle</code></pre>
</details>

## 3. Can this selected-actor scan clear the whole scene?

No. The scan found no missing references among selected actors, but it was incomplete.

<details>
<summary>Recorded command and tool output</summary>
<pre><code>uv run --locked python docs/gallery-workflow.py limited</code></pre>
<pre><code>Reference scan: selected actors, 0 missing, incomplete.
No whole-scene result was established.</code></pre>
</details>

## 4. Reject this verification report if its reference counts are invalid.

Rejected. The count must be an integer between zero and the total reference errors.

<details>
<summary>Recorded command and tool output</summary>
<pre><code>uv run --locked python docs/gallery-workflow.py invalid</code></pre>
<pre><code>Report rejected: Expected integer counts with 0 &lt;= missing_refs &lt;= errors</code></pre>
</details>

## 5. What blocks verification when compilation fails but references look clean?

Compilation failed with two errors, even though the reference scan reported none.

<details>
<summary>Recorded command and tool output</summary>
<pre><code>uv run --locked python docs/gallery-workflow.py failed</code></pre>
<pre><code>Compilation: failed (2 errors).
Reference scan errors: 0.</code></pre>
</details>
