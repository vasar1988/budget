import streamlit as st
import pandas as pd
import plotly.express as px

# Настройка страницы
st.set_page_config(page_title="Учет расходов 2026", layout="wide")

st.title("📊 Мой финансовый дашборд: Май 2026")
st.markdown("---")


# Функция для загрузки данных
@st.cache_data
def load_data():

    # Читаем файл. Убедитесь, что файл data.csv лежит в той же папке!
    df = pd.read_csv("data.csv")
    # Преобразуем дату в правильный формат для Python
    df['Date'] = pd.to_datetime(df['Date'], dayfirst=True)
    return df


try:
    df = load_data()

    # --- БОКОВАЯ ПАНЕЛЬ (ФИЛЬТРЫ) ---
    st.sidebar.header("Настройки фильтров")

    # Фильтр по магазинам
    stores = st.sidebar.multiselect(
        "Выберите магазины:",
        options=df['Store'].unique(),
        default=df['Store'].unique()
    )

    # Фильтр по категориям
    categories = st.sidebar.multiselect(
        "Выберите категории:",
        options=df['Category'].unique(),
        default=df['Category'].unique()
    )

    # Применяем фильтры
    mask = df['Store'].isin(stores) & df['Category'].isin(categories)
    filtered_df = df[mask]

    # --- ГЛАВНЫЕ ПОКАЗАТЕЛИ ---
    total_spent = filtered_df['Amount'].sum()
    item_count = filtered_df.shape[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Всего потрачено", f"{total_spent:.2f} €")
    col2.metric("Куплено товаров", f"{item_count} шт.")
    col3.metric("Средний чек", f"{(total_spent / df['Date'].nunique()):.2f} €/день")

    st.markdown("---")

    # --- ГРАФИКИ ---
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Распределение по категориям")
        # Круговая диаграмма
        fig_pie = px.pie(
            filtered_df,
            values='Amount',
            names='Category',
            hole=0.4,
            color_discrete_sequence=px.colors.sequential.RdBu
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        st.subheader("Траты по дням")
        # Столбчатый график трат по датам
        daily_df = filtered_df.groupby('Date')['Amount'].sum().reset_index()
        fig_bar = px.bar(
            daily_df,
            x='Date',
            y='Amount',
            text_auto='.2f',
            color_discrete_sequence=['#00CC96']
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- ТАБЛИЦА ДАННЫХ ---
    st.subheader("Детальный список покупок")
    st.dataframe(
        filtered_df.sort_values(by='Date', ascending=False),
        use_container_width=True,
        column_config={
            "Amount": st.column_config.NumberColumn("Сумма (€)", format="%.2f"),
            "Date": st.column_config.DateColumn("Дата")
        }
    )

except Exception as e:
    st.error(f"Ошибка при загрузке данных: {e}")
    st.info("Проверьте, что файл 'data.csv' находится в той же папке, что и этот скрипт.")