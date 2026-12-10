# HEX4D415A Arabic Transcript QA

A dependency-free text comparison tool extracted from the local Arabic narration workflow. Compare an expected script against a transcript supplied by your speech recognition system. No audio, voices, model weights or external APIs included.

## Usage (Python 3.12+)

Download the release source or clone the repository. From its directory:

```python
from arabic_transcript_qa import assess

result = assess("\u0644\u0627 \u062a\u0630\u0647\u0628", "\u062a\u0630\u0647\u0628")
print(result["word_error_rate"])
print(result["critical_differences"])
assert result["approved"] is False
```

CLI: `python arabic_transcript_qa.py script.txt transcript.json` where the second file contains a JSON object with a string field named transcript.

## Features

- Unicode normalization, diacritic removal and selected Arabic letter normalization.
- Word error rate calculated with token-level edit distance.
- Heuristic flags for differences involving numbers or selected Arabic terms.
- Input limits: 50,000 characters and 1,000 normalized words per input.
- Human listening is always required; the tool never approves narration.

## Limits

Text-only screening, not phoneme alignment or pronunciation measurement. Normalization may hide meaningful distinctions (including diacritics); the critical-word list is incomplete, and sequence-diff highlights are heuristic, not necessarily the optimal edit alignment. No dialect accuracy, ASR accuracy, or clinical claims. Word error rate may exceed 1 for insertions. Process only trusted local files with the CLI; callers own file access and privacy.

Tests: `python -m unittest -v`. No runtime third-party dependencies.

## License

Apache-2.0. See LICENSE and NOTICE.

## Commercial roadmap

Arabic Voice Engine: planned USD 99 per workstation, perpetual license for a specified major version. The full commercial product is not released or available for purchase. This module is free.
## 0.2.0-beta.1: assess_segments reports per-segment transcript differences and caller-specified normalized term/phrase occurrence changes. Caller aligns segments. No ASR, diacritic accuracy or pronunciation approval.
