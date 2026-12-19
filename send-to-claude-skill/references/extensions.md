# Extending Send to Claude

Written against runtime contract 0.2.111. Before adding any of these, call the Artifact tool with action `capabilities` and read the contract for the version you publish with. Declaring a new capability means republishing with the full set (anything not restated is revoked).

## 1. Keep history
In `sendToClaude`, also write the same record to `reviews/<ISO time>` and keep `reviews/latest` as a pointer. Documents are capped at 256 KiB, so one record per send is fine. Claude can list them with `read_db`, `db_op: "list"`, `collection: "reviews"`. Remember uploaded assets are not deleted, so history grows storage.

## 2. Claude replies into the page
Claude writes `reviews/reply` with `write_db` (`set`), for example `{ forAt, summary, fixed:[...], needsInput:[...] }`. The page subscribes once with `db.doc('reviews/reply').onSnapshot(...)` and shows it in the flag panel. Set the text with `textContent`. Claude can only write to artifacts the user owns, so this does not work on a colleague's copy.

## 3. Skip typing the trigger sentence
`const room = await claude.use('room')`. If `await room.canSendToClaudeSession()` is `"available"`, add a button that calls, synchronously inside the click, `room.sendToClaudeSession({ pack: 'reviews/latest', at })`. The default `deliver: "stage"` puts it in the user's composer as an attachment they can see and remove. Data is at most 4 KiB of JSON, so send a pointer, never the images. Declare `capabilities: { room: {} }`.

## 4. Let the page triage on its own
`sample` lets the page ask Claude a question and show the answer, for example grouping flags by part or turning notes into a checklist. Declare `capabilities: { sample: {} }`, call on a click, send instructions and data together (it has no memory), and never use `modelTier: "quick"` for advice. This runs as the viewer, not as this conversation.

## 5. Send more than renders
`sceneZip` builds its files and then saves. Split it into build and save and pass the files to the same upload and record code, using a different record such as `reviews/scene`. Keep file names and types in the record so Claude can map them with `map_pack.py`.

## 6. Comments
`comments` lets people leave threads on the page and send a thread to Claude. Claude reads them with the Artifact tool's `comments` action and answers with `reply`. This suits free-text feedback that is not tied to a frame.
