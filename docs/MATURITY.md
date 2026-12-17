# Maturity assessment (evidence-based)

**Level reached: maturity level 5 on named public datasets** (not Apadana historian data).

Evidence: `python3 scripts/run_study.py` writes `outputs/results.json` with hold-out metrics on:

| Track | Public source | What is validated |
|---|---|---|
| Reformer tube creep rupture law | Materials Cloud compilation ([doi:10.24435/materialscloud:99-xr](https://doi.org/10.24435/materialscloud:99-xr)) | Larson–Miller-type law fit on Inconel / austenitic tests 750–1050 °C; hold-out references |
| Catalyst deactivation trend | Zenodo Fig2-5 ([doi:10.5281/zenodo.20370161](https://doi.org/10.5281/zenodo.20370161)) | Linear time-to-threshold on CO₂ conversion vs time-on-stream; held-out laboratory |
| Syngas / methanol context | TheMeCat ([doi:10.5281/zenodo.17085762](https://doi.org/10.5281/zenodo.17085762)) | Cu-based methanol catalyst literature band check |
| Joint loop | `src/apadana_twin/loop.py` | Module-ratio recommendation under tube + catalyst alert tiers |

## Not done (and why)

- No DCS historian from an operating natural-gas-to-methanol single train; plant MAPE on tube metal temperature is unknown.
- Creep tests are laboratory alloys analogous to, not identical with, reformer charge materials on a specific site.
- Public deactivation file is CO₂-hydrogenation round-robin data, not the same feed as syngas loop operation.

## Reproduce

```bash
pip install -e ".[dev]"
python3 scripts/run_study.py
pytest
```