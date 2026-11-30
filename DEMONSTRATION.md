# University demonstration

**THE UNANSWERED** · Md Pares Mahmud · Software Technology final project

## Three-minute walkthrough

1. **0:00–0:30.** Launch the Windows executable. Introduce the premise and show Story Mode and the audio settings.
2. **0:30–1:20.** Start the prologue. Move around the apartment, approach the coffee table and read the phone. Open the journal and show the contextual objective and hint controls.
3. **1:20–2:10.** Use a previously prepared checkpoint to show the Truth Board or timeline. Explain how a record can verify, contradict, or leave a claim unresolved. Show the feedback for a rejected deduction.
4. **2:10–3:00.** Show the Endings gallery from a prepared profile. Describe how deterministic evidence checks, scene data, and versioned JSON saves work together. Finish with the testing summary.

## Implementation and testing

Python and Pygame Zero run an offline campaign with a prologue, seven chapters, four endings, credits and replay galleries. Pygame handles 2× pixel rendering, collision and audio. Authored JSON defines room geometry, interactions, dialogue and evidence. Local checkpoint files track campaign progress. Separate files retain difficulty, audio settings and ending unlocks.

The regression suite exercises campaign progression, all endings, both guidance modes, puzzle validation, migration, settings, and asset fallbacks. Native render checks cover room and character assets. Personal playtesting and a listening pass are separate from automated checks. [Development and verification record](DEVELOPMENT_STATUS.md)
