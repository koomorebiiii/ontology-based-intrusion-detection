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

## Обнаружение сетевых вторжений и определение приоритета проверки с помощью онтологии

Онтология содержит восемь продукционных правил. [Базовый модуль](frame_ontology_core.py) определяет предварительный приоритет события по правилам R2–R8. Затем [модуль V9](frame_ontology_v9.py) применяет правило R1. Приоритет повышается с Low или Watch до Medium при одновременном выполнении трёх условий. Ошибка восстановления автоэнкодера достигает порога аномальности, ANFIS указывает на возможную неизвестную атаку, а Fuzzy ART выявляет новый образец поведения.

[Файл конфигурации](ontology_v9_config.json) содержит все восемь правил и значения порогов для **эксперимента с исключением класса Exploits при seed = 42**. Пороги определялись отдельно для каждого эксперимента по калибровочной выборке известных классов. Для уверенности классификатора и разности двух наибольших вероятностей использовался 25-й процентиль, для энтропии — 75-й, для ошибки восстановления — 95-й.

Порог ANFIS выбирался по максимальной полноте выявления неизвестных атак при доле ложных срабатываний до 5 %. Для Fuzzy ART выбиралось наибольшее из проверенных значений параметра бдительности, при котором доля известных потоков, ошибочно отнесённых к новым, не превышала 5 %. Параметр выбора α и скорость обучения β были фиксированы и составляли 0,001 и 1,0 соответственно. В данном эксперименте размерность скрытого пространства автоэнкодера составляла 32.

Чтобы сохранить исходные пути импорта, клонируйте репозиторий в каталог `ontology` и выполните приведённый выше пример на Python из родительского каталога.
