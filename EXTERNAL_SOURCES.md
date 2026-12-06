# Sources and data disclosure

## Supplied materials

- Official challenge: `Cahier_des_charges_MindShift3.0_GDSC_EN.pdf`, GDSC ENET'Com, December 5-6, 2026. Reviewed sections 1-5 and data dictionary; pre-selection visually checked on PDF page 6 (printed page 5). SHA256 `21c6a32cbb73d19dce76297aa31e458a159553917d1cfa35edcfa3ab203f1907`.
- Team proposal: `EcoMind_Enterprise_Cahier_des_charges_EN.pdf`. This is a team product specification, explicitly not the official competition brief. Additional product requests are tracked separately from official mandatory criteria.
- Existing code: user-provided `ecomind.zip`, imported while retaining scientific module names and calculations, with documented correctness/security fixes.
- Required data: `master_environmental_dataset.csv`, supplied by the organisers through the user. Raw SHA256 and processing details in `docs/dataset_provenance.json`. No external environmental dataset was added. No redistribution permission was supplied, so neither the CSV nor derived Parquet is committed. Obtain it from the organisers and place it as documented in README.
- Original presentation: `EcoMind_Enterprise_Presentation_FR_Editable.pptx`. Final version reuses all 16 slides and design, updates implementation, feature names and reproduced results, and replaces unverified global statistics with the official qualitative context. The original in Downloads is unchanged.
- `eval/prompts.csv`: synthetic prompts from the supplied prototype. Expected local answers and automated test inputs are synthetic; they contain no private company data. Demo users and company are generated locally for the recording.

## Technical and positioning references

Reviewed December 6, 2026. These sources support API compatibility and presentation positioning, not environmental calculation inputs.

- [OpenAI reasoning guide](https://developers.openai.com/api/docs/guides/reasoning) and [GPT-5 model documentation](https://developers.openai.com/api/docs/models/gpt-5): reasoning effort and dated model API mapping. Availability requires operator verification; no live request was made.
- [LiteLLM documentation](https://docs.litellm.ai/): model gateway and budget management. The deck presents a brief positioning comparison, not an exhaustive feature audit.
- [Portkey documentation](https://portkey.ai/docs/introduction/what-is-portkey): unified gateway, visibility and control.
- [Cloudflare AI Gateway documentation](https://developers.cloudflare.com/ai-gateway/): analytics, caching and rate control.

Python/JavaScript dependencies are listed in requirements and the lock file. The local presentation maintenance script requires the Codex bundled Artifact Tool; that library is not needed to run EcoMind. There is no web retrieval, RAG, semantic cache, local trained model or external business-data integration in this prototype. Future integrations in the team proposal are not claimed as implemented.
