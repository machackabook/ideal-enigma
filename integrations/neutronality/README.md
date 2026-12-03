# N16-12 Symbolic Transducer

A reversible byte-to-symbol stream format for the UNIOMNI / Neutronality pipeline.

- 16 Myanmar/Burmese glyphs encode each hexadecimal nibble.
- Two glyphs represent one byte.
- U+00B7 interpunct separates byte pairs.
- Declared byte length and CRC-32 detect truncation and accidental corruption.
- UTF-8 helpers preserve multilingual text.
- Optional visual token metadata maps byte values to HSL hue for rendering.

**Security boundary:** N16-12 is serialization, not encryption, authentication, compression, or a cryptographic primitive. CRC-32 detects accidental corruption but is not a cryptographic signature. Use the CRYPTIC mesh runtime's AES-256-GCM for confidentiality and authenticity. HSL/RGB gradients are presentation metadata, never secret material.

Run tests with:
\`\`\`bash
python3 -m unittest discover -s integrations/neutronality/tests -v
\`\`\`
