---
title: Scoped AI voice assistants must retrieve facts, not generate them
diataxis: Explanation
domain: AI-LLM
topic: Voice-Assistants
source: DEV.to Tech News
source_url: https://dev.to/techveus/adding-an-ai-voice-assistant-to-a-school-app-what-actually-takes-the-time-5a0i
date: 2027-01-01
keywords:
- knowledge-base
- Voice-Assistants
- AI-LLM
- explanations
---
# Scoped AI voice assistants must retrieve facts, not generate them

For an assistant that answers questions about attendance, fees, exam dates, homework, or other stored records, the central architectural rule is: **retrieve the fact; generate only the phrasing**. A model must not invent a number, date, or record merely because it can sound confident.

![Scoped voice assistant data flow](scoped-voice-assistant-architecture.svg)

## Reference architecture

The article describes a pipeline with these stages:

1. Capture audio and perform speech recognition, potentially on the device.
2. Transcribe the user's request.
3. Send the text and a constrained system prompt to the model.
4. Resolve record-specific answers against data already held by the application, or hand the request off.
5. Speak the answer back and expose whether the assistant heard the request before the full answer is ready.

On-device speech recognition can reduce per-use cost and avoid sending audio to a hosted service. The model still needs a narrow scope: answering questions about a timetable is testable; answering questions about an entire school app without defined refusal behavior is not.

## Failure modes that dominate implementation effort

- **Unbounded answers:** constrain the assistant to stored data and explicit refusal or handoff behavior.
- **Silence detection:** tune end-of-speech with real speech; aggressive detection truncates sentences, while excessive patience leaves the interface waiting.
- **Latency:** measure transcription, model retrieval/generation, and speech synthesis separately. A one-second voice pause feels broken even when a typed chatbot would be acceptable.
- **Network failure:** return an explicit unavailable state instead of appearing to hang, and keep the rest of the application usable.
- **Cost at real volume:** estimate usage before launch; a smaller model may be sufficient when the task is tightly scoped.

## Tests that matter

Test the boundaries rather than only the happy path:

- Ask for a fee or date that is not present in the stored data.
- Ask a question outside the assistant's scope.
- Interrupt the assistant while it is speaking.
- Drop the network during a reply.
- Compare every returned number or date with the source record.

For a related local pipeline, see [Building a Reliable Self-Hosted Voice Assistant Pipeline](../../../how-to/aillm/voiceassistants/howto-microwakeword-voice-assistant-pipeline.md).

## References

- [Adding an AI voice assistant to a school app: what actually takes the time](https://dev.to/techveus/adding-an-ai-voice-assistant-to-a-school-app-what-actually-takes-the-time-5a0i) — original RSS article
