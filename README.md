# Ontology-Based Detection and Prioritization of Network Intrusions

The ontology uses eight production rules. [The core engine](frame_ontology_core.py) applies R2–R8 to assign a preliminary priority. [The V9 engine](frame_ontology_v9.py) then applies R1. A Low or Watch event moves to Medium only when reconstruction error is high, ANFIS indicates an unknown attack and Fuzzy ART indicates novelty.

[The configuration](ontology_v9_config.json) lists all eight rules and the calibrated thresholds for the **Exploits holdout, seed 42**. Thresholds were recalibrated for each experiment. Confidence and margin use the 25th percentile of known-class calibration flows, entropy the 75th and reconstruction error the 95th. ANFIS maximizes unknown-class recall under a 5% false-positive limit. Fuzzy ART selects the highest tested vigilance meeting the 5% false-novelty limit. Its fixed parameters are α = 0.001 and β = 1.0. The autoencoder has 32 latent units in this example.

To preserve the original Python imports, clone into a directory named `ontology` and run Python from its parent directory.

```python
import json
from pathlib import Path
from ontology.frame_ontology_v9 import FrameOntologyEngineV9, thresholds_from_dict

config = json.loads(Path("ontology/ontology_v9_config.json").read_text())
engine = FrameOntologyEngineV9(thresholds_from_dict(config["thresholds"]))
```
