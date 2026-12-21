# Ontology-Based Detection and Prioritization of Network Intrusions

This repository accompanies the paper *Ontology-Based Detection and Prioritization of Network Intrusions*. It contains the rules and calibrated thresholds used to assign review priorities to network flows from previously computed model outputs.

## Repository structure

The `ontology/` directory contains the production-rule implementation. The `results/` directory contains calibrated configurations grouped by held-out class and random seed (42, 43, 44), rather than raw predictions or trained models.

## Abbreviations

AE — autoencoder; MLP — multilayer perceptron; ANFIS — adaptive neuro-fuzzy inference system; Fuzzy ART — fuzzy adaptive resonance theory; DoS — denial of service; LOCO — leave-one-class-out. AU and AK denote ANFIS Unknown and Known; FK denotes Fuzzy ART Known. Strong denotes satisfaction of all three classifier uncertainty criteria.

## Assignment of review priorities

The frame-based ontology assigns each network flow one of four priorities. Flows assigned High or Medium enter the active review queue. Those assigned Watch remain available for further analysis, while Low requires no immediate review.

The eight production rules are applied in two stages. The first matching [rule in the sequence R2–R8](ontology/frame_ontology_core.py) determines the preliminary priority. [Rule R1](ontology/frame_ontology_v9.py) raises it from Low or Watch to Medium if the reconstruction error reaches or exceeds its threshold, ANFIS indicates a potentially unknown attack and Fuzzy ART finds no matching category. High and Medium priorities remain unchanged.

## Threshold calibration

Each configuration records the eight production rules and the thresholds used in one UNSW-NB15 experiment. The rules remained fixed across both held-out classes and all three random seeds. Thresholds were calibrated separately for each run.

| Held-out class | Seed 42 | Seed 43 | Seed 44 |
|---|---|---|---|
| DoS | [42](results/DoS/seed_42/config.json) | [43](results/DoS/seed_43/config.json) | [44](results/DoS/seed_44/config.json) |
| Exploits | [42](results/Exploits/seed_42/config.json) | [43](results/Exploits/seed_43/config.json) | [44](results/Exploits/seed_44/config.json) |

The lower thresholds for classifier confidence and the difference between the two highest class probabilities were set at the respective 25th percentiles of the known-class calibration distributions. The upper thresholds for normalized entropy and reconstruction error were set at the 75th and 95th percentiles, respectively.

On the validation set, the ANFIS threshold maximized recall for unknown attacks subject to a false positive rate of at most 5%. For Fuzzy ART, vigilance ρ was searched from 0.50 to 0.95 inclusive in increments of 0.01 (46 candidate values). The highest tested vigilance satisfying the 5% limit on false novelty was selected. The choice parameter α and learning rate β were fixed at 0.001 and 1.0, respectively. The autoencoder used a 32-dimensional latent representation.

When reapplying the rules to stored outputs, retain the original ANFIS and Fuzzy ART predictions. Restore single-precision scores (`float32`) before comparing them with the full-precision thresholds in the configuration. Rounding near a threshold can change the assigned priority.

## Структура репозитория

В каталоге `ontology/` находится реализация продукционных правил, в `results/` — калиброванные конфигурации, сгруппированные по исключённому классу и seed (42, 43, 44). Исходные прогнозы и обученные модели не включены.

## Сокращения

AE — автоэнкодер; MLP — многослойный перцептрон; ANFIS — адаптивная нейро-нечёткая система вывода; Fuzzy ART — нечёткая теория адаптивного резонанса; DoS — отказ в обслуживании; LOCO — исключение одного класса из обучения. AU и AK обозначают решения ANFIS Unknown и Known, FK — соответствие известной категории Fuzzy ART. Strong означает выполнение всех трёх критериев неопределённости классификатора.

## Назначение приоритета проверки сетевых потоков

В репозитории представлены материалы к статье *Ontology-Based Detection and Prioritization of Network Intrusions*. Приведённые правила и пороговые значения позволяют воспроизвести назначение приоритета проверки сетевых потоков по сохранённым выходным данным моделей.

В зависимости от присвоенного фреймовой онтологией приоритета потоки направляются на проверку (High и Medium), остаются под наблюдением (Watch) либо не требуют оперативного анализа (Low).

Восемь продукционных правил применяются в два этапа. Предварительный приоритет определяется первым из [правил R2–R8](ontology/frame_ontology_core.py), условия которого выполнены. Если потоку присвоен приоритет Low или Watch, [правило R1](ontology/frame_ontology_v9.py) повышает его до Medium при одновременном выполнении трёх условий. Ошибка восстановления автоэнкодера достигает порога или превышает его, ANFIS указывает на возможную принадлежность потока к неизвестному классу атак, а Fuzzy ART не находит соответствия ни одной из сформированных категорий. Приоритеты High и Medium сохраняются.

## Определение пороговых значений

В каждом файле приведены восемь продукционных правил и пороговые значения для соответствующего эксперимента на данных UNSW-NB15. При исключении из обучения класса DoS или Exploits набор правил сохранялся, а пороги определялись отдельно для каждого начального значения генератора псевдослучайных чисел (seed).

| Исключённый класс | Seed 42 | Seed 43 | Seed 44 |
|---|---|---|---|
| DoS | [42](results/DoS/seed_42/config.json) | [43](results/DoS/seed_43/config.json) | [44](results/DoS/seed_44/config.json) |
| Exploits | [42](results/Exploits/seed_42/config.json) | [43](results/Exploits/seed_43/config.json) | [44](results/Exploits/seed_44/config.json) |

По распределениям оценок на калибровочной выборке известных классов определялись нижние пороги уверенности классификатора и разности двух наибольших вероятностей классов. Для обоих показателей использовался 25-й процентиль соответствующего распределения. Верхние пороги нормированной энтропии и ошибки восстановления определялись по 75-му и 95-му процентилям соответственно.

На валидационной выборке порог ANFIS выбирался по максимуму полноты выявления неизвестных атак при доле ложных срабатываний до 5 %. Для Fuzzy ART параметр бдительности ρ перебирался от 0,50 до 0,95 включительно с шагом 0,01 (46 значений). Из рассмотренных значений выбиралось наибольшее, при котором доля известных потоков, ошибочно отнесённых к новым, не превышала 5 %. Параметр выбора α и скорость обучения β составляли 0,001 и 1,0 соответственно. Автоэнкодер формировал 32-мерное представление входных данных.

При повторном применении правил к сохранённым данным используются исходные решения ANFIS и Fuzzy ART. Перед сравнением с порогами из файла конфигурации следует восстановить исходную точность оценок (`float32`). Округление значений вблизи порога может изменить приоритет проверки.

## Initialization / Инициализация

The example initializes the rule engine for the Exploits holdout with seed 42. Run the example from the repository root.

В примере инициализируется механизм вывода для эксперимента с исключением Exploits при seed = 42. Пример выполняется из корневого каталога репозитория.

```python
import json
from pathlib import Path
from ontology.frame_ontology_v9 import FrameOntologyEngineV9, thresholds_from_dict

config = json.loads(Path("results/Exploits/seed_42/config.json").read_text(encoding="utf-8"))
engine = FrameOntologyEngineV9(thresholds_from_dict(config["thresholds"]))
```
