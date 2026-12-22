---
name: game-art-direction
description: Use when choosing a game's art style, fitting a character, prop, environment or HUD to that style, diagnosing visual readability in play, reconciling a model with older reference sheets, or updating the game's art direction guide.
---

# Game Art Direction

## Start with a moment in play

Before choosing a look, name the feeling to evoke, the decision the player faces and the cue they must spot in time. What else competes for attention from the gameplay camera?

For a prototype, one sentence of direction and one play check can suffice. For a revision, isolate what changes and what must survive. If the user asks only for a proposal, describe the check and stop before implementation.

## Resolve conflicts on revisions

Read the brief and relevant decisions. Inspect the editable source, import settings, scene overrides and running game with its UI.

- **Proposed intent** gives you a candidate to test.
- **Accepted design** tells you which deliberate choices to preserve and why.
- **Current implementation** shows what runs today. Treat placeholders, prototypes and accidental drift as observations, never as design rules.
- **Historical concept art** may still guide shape or mood. Verify which details still apply.

Trace conflicts through source changes and decision notes. Preserve deliberate refinements. If old art differs for unclear reasons, flag the mismatch and keep current geometry and behavior unless the request or accepted design calls for a change.

## Choose references by question

Follow the project's research instructions. Otherwise start with project material and look further only for open questions.

- **What draws the eye?** Compare silhouettes, value grouping, framing and light in [Game Art Style](https://gameartstyle.loopyhop.com/) or [ImagineMore](https://imaginemore.art/home/game-art).
- **How does it work?** Observe real objects in use for grip points, pivots, weight distribution and wear visible at play scale.
- **How could we build it?** Inspect [Sketchfab](https://sketchfab.com/) models or an [artist's breakdown](https://lucasenvs.artstation.com/projects/g0e048). Separate geometry from texture and lighting effects. Choose a technique that fits the project's budget and pipeline in Blender, Godot, Unreal or the tools at hand.
- **Where does the UI fit?** Use OpenGame GUI MCP when available or [OpenGame GUI](https://opengame.io/gui/) for illustrative screens. Compare hierarchy, icon shapes and how much action stays visible.
- **What actually happens?** Verify timing, camera movement, input feedback and state transitions through play or real gameplay footage.

## Test the choice in play

Turn each useful observation into a visual choice, a treatment to avoid and a playable check. Judge the world, characters, props and UI together. Where should contrast, material highlights, lighting and motion draw attention?

Before applying the choice widely, play one representative moment at target size and speed through the affected gameplay cameras with normal effects and HUD. Include the hardest relevant condition, such as distant zoom or a busy background. For revisions, compare matching views before and after. Adjust and replay until the cue reads in time. If the game cannot run, report what you inspected and what remains unverified.

## Keep direction current

Record shared decisions, reasons and play checks in the game's existing guide. Start a short note only when future work depends on it. Keep one-off exploration in the response.

Use asset sheets for details words convey poorly, such as proportions or poses. Link to editable source and a gameplay view when available. When decisions change, update affected notes and links. Mark superseded details beside the old image and point to the current decision. If a deliberate change could look accidental, explain why near the source or in the caption. Redraw only when the explanation needs a new image.

## Example - a foggy ferry landing

Keep the crossing quiet. Reserve pale caps for the two posts framing the open berth. Echo the pair in the HUD without covering the gap. From the trailing camera at cruising speed, check that both caps stand out in fog before the player must turn.

During a repaint, keep the revised spacing and caption the old sheet.

> Use this sheet for paint only. We staggered the posts so both stay visible on bends.
