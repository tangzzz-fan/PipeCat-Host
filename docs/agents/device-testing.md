# Device testing log

Real-device, Key-backed, and human-judgement checks wait here for one later pass. Code tickets keep moving unless a row is **blocks-dev**.

**blocks-dev** means a later ticket cannot be implemented until the human result is written down. Everything else is deferred verification: implement the ticket, check it off here, do not pause the frontier.

When a new item needs a phone, a paid Key, or a human choice, add a row. When the human finishes a row, set **Result** and clear **blocks-dev** if it was set.

## How to use this file

1. Agent: on any ticket that cannot be fully verified in CI or a desktop browser, add or update a row. If it **blocks-dev**, say so in the user-facing message, then continue the next unblocked ticket.
2. Human: work the open rows in one sitting. Write the result on the ticket (Comments) and here.
3. Ticket 03’s verdict goes on `.scratch/persona-studio-core/issues/03-ios-vrm-rendering-prototype.md` under `## Comments`, then update this table.

## Open

| Item | Ticket | What to do on device | blocks-dev | Result |
| --- | --- | --- | --- | --- |
| iOS VRM renderer choice | core 03 | Build both prototypes on `prototype/ios-vrm`, compare VRMKit vs WKWebView on an iPhone: frame rate, first-load time, look. Pick one and write why. | **Yes → core 12** (iOS VRM avatar). Also holds core 17 until 12 is done. Does **not** block 05–11, 13–16 code. | pending |
| iOS call smoke | core 04 | Settings: LAN backend URL, health check. Call: greet, barge-in, captions, mute, hangup, reconnect, debug overlay. Mic permission deny/allow. | No. 06 can ship against the existing call page. | pending |
| Playground live captions | core 02 | Browser with mic + provider Keys: live user transcript, word highlight, mute, barge-in. | No | pending (CI covers RTVI; Cursor browser suppresses WebRTC) |
| iOS persona list | core 06 | Open app, see names/avatars/bios, tap into a call, hangup returns to list. Unreachable backend shows an error. | No | pending |

## Later (not yet implemented)

| Item | Ticket | What to do on device | blocks-dev |
| --- | --- | --- | --- |
| iOS VRM in call | core 12 | Full-screen avatar, lipsync, expressions | No once 03’s choice is recorded |
| iOS client tools | core 14 | Reminder + location permissions | No |
| iOS camera | core 16 | Camera permission, `look_at_camera`, `client.take_photo` | No |
| Core demo script | core 17 | Full iPhone + browser pass with real Keys | Human ticket; not a code blocker |
| Advanced iOS surfaces | advanced 07, 09, 12, 17, 20, 21 | Flows, video avatar, realtime, errors, history, demo | Human tickets / later specs |

## Closed

_None yet._
