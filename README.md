# Ontology-Based Detection and Prioritization of Network Intrusions

## Assignment of review priorities

The frame-based ontology assigns each network flow one of four priorities. Flows assigned High or Medium enter the active review queue. Those assigned Watch remain available for further analysis, while Low requires no immediate review.

The eight production rules are applied in two stages. The first matching [rule in the sequence R2–R8](frame_ontology_core.py) determines the preliminary priority. [Rule R1](frame_ontology_v9.py) raises it from Low or Watch to Medium if the reconstruction error reaches or exceeds its threshold, ANFIS indicates a potentially unknown attack and Fuzzy ART finds no matching category. High and Medium priorities remain unchanged.

## Threshold calibration

The [configuration file](ontology_v9_config.json) contains the complete rule set and the thresholds obtained on UNSW-NB15 with **Exploits excluded from training and seed = 42**. The same rules were used throughout the study, whereas the thresholds were recalibrated for each run.

The lower thresholds for classifier confidence and the difference between the two highest class probabilities were set at the respective 25th percentiles of the known-class calibration distributions. The upper thresholds for normalized entropy and reconstruction error were set at the 75th and 95th percentiles, respectively.

On the validation set, the ANFIS threshold maximized recall for unknown attacks subject to a false positive rate of at most 5%. For Fuzzy ART, the highest tested vigilance satisfying the 5% limit on false novelty was selected. The choice parameter α and learning rate β were fixed at 0.001 and 1.0, respectively. The autoencoder used a 32-dimensional latent representation.

## Назначение приоритета проверки сетевых потоков

В зависимости от присвоенного фреймовой онтологией приоритета потоки направляются на проверку (High и Medium), остаются под наблюдением (Watch) либо не требуют оперативного анализа (Low).

Восемь продукционных правил применяются в два этапа. Предварительный приоритет определяется первым из [правил R2–R8](frame_ontology_core.py), условия которого выполнены. Затем [правило R1](frame_ontology_v9.py) позволяет повысить приоритет с Low или Watch до Medium при согласовании оценок трёх моделей. Для этого ошибка восстановления автоэнкодера должна достигать порогового значения или превышать его, ANFIS должна указывать на возможную принадлежность потока к неизвестному классу атак, а Fuzzy ART не должна обнаруживать соответствия ни одной из сформированных категорий. Ранее назначенные приоритеты High и Medium сохраняются.

## Определение пороговых значений

В [файле конфигурации](ontology_v9_config.json) приведены полный набор правил и пороговые значения, полученные на данных UNSW-NB15 **при исключении класса Exploits из обучения и seed = 42**. Во всех экспериментах использовались одни и те же правила, при этом пороги определялись заново для каждого повторения.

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
