# Ontology-Based Detection and Prioritization of Network Intrusions

## Assignment of review priorities

The frame-based ontology assigns each network flow one of four priorities. Flows assigned High or Medium enter the active review queue. Those assigned Watch remain available for further analysis, while Low requires no immediate review.

The eight production rules are applied in two stages. The first matching [rule in the sequence R2–R8](frame_ontology_core.py) determines the preliminary priority. [Rule R1](frame_ontology_v9.py) raises it from Low or Watch to Medium if the reconstruction error reaches or exceeds its threshold, ANFIS indicates a potentially unknown attack and Fuzzy ART finds no matching category. High and Medium priorities remain unchanged.

## Threshold calibration

Each configuration records the eight production rules and the thresholds used in one UNSW-NB15 experiment. The rules remained fixed across both held-out classes and all three random seeds. Thresholds were calibrated separately for each run.

| Held-out class | Seed 42 | Seed 43 | Seed 44 |
|---|---|---|---|
| DoS | [42](DoS_seed_42.json) | [43](DoS_seed_43.json) | [44](DoS_seed_44.json) |
| Exploits | [42](ontology_v9_config.json) | [43](Exploits_seed_43.json) | [44](Exploits_seed_44.json) |

The lower thresholds for classifier confidence and the difference between the two highest class probabilities were set at the respective 25th percentiles of the known-class calibration distributions. The upper thresholds for normalized entropy and reconstruction error were set at the 75th and 95th percentiles, respectively.

On the validation set, the ANFIS threshold maximized recall for unknown attacks subject to a false positive rate of at most 5%. For Fuzzy ART, the highest tested vigilance satisfying the 5% limit on false novelty was selected. The choice parameter α and learning rate β were fixed at 0.001 and 1.0, respectively. The autoencoder used a 32-dimensional latent representation.

## Назначение приоритета проверки сетевых потоков

В зависимости от присвоенного фреймовой онтологией приоритета потоки направляются на проверку (High и Medium), остаются под наблюдением (Watch) либо не требуют оперативного анализа (Low).

Восемь продукционных правил применяются в два этапа. Предварительный приоритет определяется первым из [правил R2–R8](frame_ontology_core.py), условия которого выполнены. Затем [правило R1](frame_ontology_v9.py) позволяет повысить приоритет с Low или Watch до Medium при согласовании оценок трёх моделей. Для этого ошибка восстановления автоэнкодера должна достигать порогового значения или превышать его, ANFIS должна указывать на возможную принадлежность потока к неизвестному классу атак, а Fuzzy ART не должна обнаруживать соответствия ни одной из сформированных категорий. Ранее назначенные приоритеты High и Medium сохраняются.

## Определение пороговых значений

В каждом файле приведены восемь продукционных правил и пороговые значения для соответствующего эксперимента на данных UNSW-NB15. При исключении из обучения класса DoS или Exploits набор правил сохранялся, а пороги определялись отдельно для каждого начального значения генератора псевдослучайных чисел (seed).

| Исключённый класс | Seed 42 | Seed 43 | Seed 44 |
|---|---|---|---|
| DoS | [42](DoS_seed_42.json) | [43](DoS_seed_43.json) | [44](DoS_seed_44.json) |
| Exploits | [42](ontology_v9_config.json) | [43](Exploits_seed_43.json) | [44](Exploits_seed_44.json) |

По распределениям оценок на калибровочной выборке известных классов определялись нижние пороги уверенности классификатора и разности двух наибольших вероятностей классов. Для обоих показателей использовался 25-й процентиль соответствующего распределения. Верхние пороги нормированной энтропии и ошибки восстановления определялись по 75-му и 95-му процентилям соответственно.

На валидационной выборке порог ANFIS выбирался по максимуму полноты выявления неизвестных атак при доле ложных срабатываний до 5 %. Для Fuzzy ART из рассмотренных значений параметра бдительности выбиралось наибольшее, при котором доля известных потоков, ошибочно отнесённых к новым, не превышала 5 %. Параметр выбора α и скорость обучения β составляли 0,001 и 1,0 соответственно. Автоэнкодер формировал 32-мерное представление входных данных.

## Initialization / Инициализация

Clone the repository into a directory named `ontology` and run the example from its parent directory.

Для сохранения путей импорта репозиторий следует клонировать в каталог `ontology`, а пример выполнить из родительского каталога.

```python
import json
from pathlib import Path
from ontology.frame_ontology_v9 import FrameOntologyEngineV9, thresholds_from_dict

config = json.loads(Path("ontology/ontology_v9_config.json").read_text())
engine = FrameOntologyEngineV9(thresholds_from_dict(config["thresholds"]))
```
