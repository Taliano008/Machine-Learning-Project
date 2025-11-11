import pandas as pd
from tools.visualization.charts import (
    create_bar_chart,
    create_distribution_plot,
    create_correlation_heatmap,
    create_likert_chart,
    create_one_hot_mean_chart,
    save_figure,
)

# Sample data
df = pd.DataFrame({
    'category': ['A','B','A','C','B','A','D','E','A','B'],
    'value': [10,20,15,30,5,12,8,22,18,25],
    'group': ['X','Y','X','Y','X','X','Y','X','Y','X']
})

# Bar chart
fig = create_bar_chart(df, 'category', title='Test Bar')
res = save_figure(fig, filename='test_bar')
print('Bar saved to', res)

# Distribution
fig2 = create_distribution_plot(df, 'value', title='Value Distribution')
res2 = save_figure(fig2, filename='test_distribution')
print('Distribution saved to', res2)

# Correlation heatmap
fig3 = create_correlation_heatmap(df, ['value'])
res3 = save_figure(fig3, filename='test_corr')
print('Heatmap saved to', res3)

# Likert-style data (1-5)
df['q1'] = [1,2,3,4,5,4,3,2,1,5]
fig4 = create_likert_chart(df, 'q1', title='Q1 Likert')
res4 = save_figure(fig4, filename='test_likert', return_base64=False)
print('Likert saved to', res4)

# One-hot encoded example for question 'q2' (prefix 'q2_')
df['q2_optionA'] = [1,0,1,0,1,0,0,1,0,1]
df['q2_optionB'] = [0,1,0,1,0,1,1,0,1,0]
fig5 = create_one_hot_mean_chart(df, 'q2_', title='Q2 Selections')
res5 = save_figure(fig5, filename='test_onehot')
print('One-hot saved to', res5)
