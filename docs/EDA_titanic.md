# EDA — Titanic (Getting Started)

> Train: 891 строк, test: 418 строк, фичей: 10

## 1. Class balance

- Survived=0 (Died): **61.62%**
- Survived=1 (Survived): **38.38%**

![class balance](reports/figures/titanic_class_balance.png)

## 2. Пропуски

| col | missing % |
|---|---|
| Cabin | 77.1 |
| Age | 19.87 |
| Embarked | 0.22 |

![missing](reports/figures/titanic_missingness.png)

## 3. Распределение Age

- mean: **29.7**
- median: **28.0**

![age](reports/figures/titanic_age_dist.png)

## 4. Survival rate by Sex

| Sex | survival % |
|---|---|
| female | 74.2 |
| male | 18.89 |

![sex](reports/figures/titanic_sex_survival.png)

## 5. Survival rate by Pclass

| Pclass | survival % |
|---|---|
| 1 | 62.96 |
| 2 | 47.28 |
| 3 | 24.24 |

![pclass](reports/figures/titanic_pclass_survival.png)

## 6. Survival rate by Embarked

| Embarked | survival % |
|---|---|
| nan | 100.0 |
| C | 55.36 |
| Q | 38.96 |
| S | 33.7 |

![embarked](reports/figures/titanic_embarked_survival.png)
