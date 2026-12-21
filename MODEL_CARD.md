# Model Card: E-Commerce Purchase Predictor

## 1. Model Details
- Версия: logreg-v1
- Тип: LogisticRegression
- Обучение: синтетический датасет E-Commerce (1000 строк)

## 2. Intended Use
- Оценка вероятности покупки товара пользователем.
- Не использовать для автоматического управления.

## 3. Factors & Data
- Признаки: price, user_age, category.
- Данные синтетические, без персональных сведений.

## 4. Metrics & Evaluation
- Recall: 0.65
- Precision: 0.72
- F1: 0.68

## 5. Caveats & Limitations
- Модель обучена на синтетике.
- Не учитывает историю покупок пользователя.