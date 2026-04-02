from fredapi import Fred
import pandas as pd
from sklearn.linear_model import LogisticRegression
import plotly.graph_objects as go
import streamlit as st

#data
fred = Fred(api_key=st.secrets['FRED_API_KEY'])

@st.cache_data
def load_data() :
    gs10 = fred.get_series('GS10')
    gs2 = fred.get_series('GS2')
    gs3m = fred.get_series('GS3M')
    rec = fred.get_series('USREC')

    df = pd.DataFrame({
        'GS10': gs10, 'GS2': gs2,
        'GS3M': gs3m, 'USREC': rec
    }).dropna()

    df['spread_10y2y'] = df['GS10'] - df['GS2']
    df['spread_10y3m'] = df['GS10'] - df['GS3M']
    df['spread_10y2y_lag12'] = df['spread_10y2y'].shift(12)
    df['spread_10y3m_lag12'] = df['spread_10y3m'].shift(12)
    return df.dropna()

df = load_data()

#model
X = df[['spread_10y2y_lag12', 'spread_10y3m_lag12']]
y = df['USREC']
model = LogisticRegression()
model.fit(X, y)

latest = df[['spread_10y2y_lag12', 'spread_10y3m_lag12']].iloc[[-1]]
prob = model.predict_proba(latest)[0][1]

#dashboard
st.title('Yield Curve Recession Forecaster')
st.caption(f"Data as of {df.index[-1].strftime('%B %Y')} via FRED")

#recession probability
st.subheader('12-Month Recession Probability')
gauge = go.Figure(go.Indicator(
    mode='gauge+number',
    value=prob *100,
    number={'suffix': '%', 'font': {'size': 48}},
    gauge={
        'axis': {'range': [0,100]},
        'bar': {'color': 'white'},
        'steps': [
            {'range': [0,30], 'color': 'green'},
            {'range': [30,60], 'color': 'orange'},
            {'range': [60,100], 'color': 'red'}
        ],
        'threshold': {
            'line': {'color': 'white', 'width': 4},
            'thickness': 0.75,
            'value':prob *100
        }
    }
))
gauge.update_layout(height=300, margin=dict(t=20, b=20, l=40, r=40))
st.plotly_chart(gauge, use_contairer_width=True)

if prob < 0.3:
    st.success('Low recession risk')
elif prob < 0.6:
    st.warning('Elevated recession risk')
else:
    st.error('High recession risk')

#spread chart
st.subheader('Yield Curve Spreads Over Time')
fig = go.Figure()
#add recession shading
rec_periods = df[df['USREC'] == 1]
in_recession = False
start = None
for date,row in df.iterrows():
    if row['USREC'] == 1 and not in_recession:
        start = date
        in_recession = True
    elif row['USREC'] == 0 and in_recession:
        fig.add_vrect(
            x0=start, x1=date,
            fillcolor='gray', opacity=0.3,
            layer='below', line_width=0
        )
        in_recession = False

fig.add_trace(go.Scatter(x=df.index, y=df['spread_10y2y'], name='10Y - 2Y'))
fig.add_trace(go.Scatter(x=df.index, y=df['spread_10y3m'], name='10Y - 3M'))
fig.add_hline(y=0, line_dash='dash', line_color='red', annotation_text='Inversion')
fig.update_layout(
    xaxis_title='Date',
    yaxis_title='Spread (%)',
    hovermode='x unified',
)
st.caption('Gray bars = NBER recessions | Red dashed line = inversion threshold')
annotations=[dict(text='Gray bars = NBER recessions', x=0, xref='paper',
                  y=1.05, yref='paper', showarrow=False, font=dict(size=11))]
st.plotly_chart(fig, use_container__width= True)

#Current yields
st.subheader('Current Treasury Yields')
col1, col2, col3 = st.columns(3)
col1.metric('10-year', f"{df['GS10'].iloc[-1]:.2f}%")
col2.metric('2-Year', f"{df['GS2'].iloc[-1]:.2f}%")
col3.metric('3-Month', f"{df['GS3M'].iloc[-1]:.2f}%")