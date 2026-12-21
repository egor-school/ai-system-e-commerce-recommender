import os
from datetime import datetime, timezone
from time import perf_counter
import pandas as pd
import streamlit as st
from api_client import request_prediction, ApiClientError

st.set_page_config(page_title="E-Commerce Purchase Predictor")
st.title("Оценка вероятности покупки товара")
st.caption("Учебная система. Не используется для реальных продаж.")

api_url = os.getenv("API_URL", "http://127.0.0.1:8000")
token = os.getenv("API_TOKEN", "")
st.session_state.setdefault("history", [])

with st.form("purchase_form"):
    user_id = st.text_input("ID пользователя", value="USR_0001")
    item_id = st.text_input("ID товара", value="PROD_001_SMARTPHONE")
    price = st.number_input("Цена, руб.", min_value=0.0, max_value=1_000_000.0, value=15000.0)
    user_age = st.number_input("Возраст", min_value=14, max_value=100, value=25)
    category = st.selectbox("Категория", ["electronics", "accessory", "gaming", "audio"])
    submitted = st.form_submit_button("Получить оценку")

if submitted:
    user_id = user_id.strip()
    if not user_id:
        st.error("Введите ID пользователя")
    else:
        payload = {
            "user_id": user_id,
            "item_id": item_id,
            "price": price,
            "user_age": user_age,
            "category": category,
        }
        row = {"requested_at": datetime.now(timezone.utc).isoformat(), **payload}
        started = perf_counter()
        try:
            with st.spinner("Выполняется расчет"):
                result = request_prediction(api_url, token, payload)
        except ApiClientError as exc:
            st.error(exc.message)
            st.warning("Результат по этому обращению не сформирован.")
            if exc.retry_after:
                st.info(f"Рекомендация Retry-After: {exc.retry_after}")
            row.update(status="error", error_code=exc.code)
        else:
            p, m = result.prediction, result.metadata
            if m.degraded:
                st.warning("Резервный режим. Нужна дополнительная проверка.")
            elif p.decision == "buy":
                st.success("Модель рекомендует покупку (высокая вероятность).")
            else:
                st.info("Модель не рекомендует покупку.")
            if p.purchase_probability is not None:
                st.metric("Вероятность покупки", f"{p.purchase_probability:.3f}")
            else:
                st.write("Численная оценка не предоставлена.")
            st.write("Решение:", p.decision)
            st.write("Источник:", m.source, "Версия:", m.model_version)
            st.write("ID обращения:", str(result.trace_id))
            st.write("Время ответа сервера:", m.timestamp_utc.isoformat())
            st.write("Длительность сервера, мс:", m.latency_ms)
            row.update(
                status="degraded" if m.degraded else "success",
                score=p.purchase_probability,
                decision=p.decision,
                source=m.source,
                model_version=m.model_version,
                trace_id=str(result.trace_id),
                server_ms=m.latency_ms,
            )
        finally:
            row["client_ms"] = (perf_counter() - started) * 1000
            st.session_state["history"].append(row)

st.subheader("История текущего сеанса")
if st.button("Очистить историю"):
    st.session_state["history"] = []
frame = pd.DataFrame(st.session_state["history"])
st.dataframe(frame)
if not frame.empty:
    st.download_button(
        "Скачать CSV",
        data=frame.to_csv(index=False).encode("utf-8-sig"),
        file_name="request_history.csv",
        mime="text/csv",
    )