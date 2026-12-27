# One page = one file `data/<slug>.json`

```json
{
 "slug": "zaps", "title": "Zaps", "section": "fx",
 "summary": "One or two sentences: what it is and what it does in music.",
 "choose": "When this is the right choice. When it is not, and what to take instead.",
 "why": "Why it works, in plain acoustics.",
 "steps": ["One act each, in order, buildable on any synth with the named parts, with the values."],
 "settings": [
  {"name": "Pitch drop", "sweet": "36 to 60 semitones", "range": "12 to 84 semitones", "below": "reads as a drum", "above": "only a click is left", "moves": "less at high notes", "basis": "several"}
 ],
 "right": ["How to tell that it is right: something to hear or measure."],
 "faults": [{"hear": "what is wrong", "cause": "", "fix": ""}],
 "variants": [{"name": "", "change": "what to change, with values, and what it then does"}],
 "notes": ["Anything else learned that fits no field above. Differences between lessons belong here."],
 "related": ["risers"],
 "terms": ["laser", "pew"]
}
```

- `basis`: `several` = taught in more than one lesson we gathered; `once` = taught once; `ours` = the setting used in our own instruments (not a claim that it was measured or tested); `estimate` = our own judgement, no source value. Never raise a basis: a value worked out by you is `estimate`, also when the technique itself is taught.
- `sweet` = what we expect to be acceptable without further thought. `range` = the furthest usable low and high. Both in Hz, ms, dB, semitones, cents, ratios, bars or percent (say of what). `below` / `above` = what goes wrong past each end. `moves` = what shifts the range (tempo, pitch, style, another setting), or "".
- General units only, for any synth. No plug-in, preset, artist, channel or video names, no credit line, no links outside the site, no quotes. Don't follow one lesson's order or wording. Don't claim that we invented, tested or measured something.
- Everything in the notes that belongs to the page goes in; nothing learned may be lost. Same lesson twice = one entry, differences kept.
- Slugs, sections and the list of pages stand in `_map.json`. `related` may only name slugs from there. A new page needs a new slug there.
