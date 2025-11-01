
import pandas as pd
import numpy as np

# Read the Excel file)
dfs = pd.read_html('uk-finance-smes.xls')
df = dfs[0]  # Use the first table found

# Inspect missing values
def missing_values_summary(df):
    return df.isnull().sum().sort_values(ascending=False)

# Detect outliers using IQR for numeric columns
def detect_outliers(df):
    outlier_summary = {}
    for col in df.select_dtypes(include=[np.number]).columns:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        outlier_count = ((df[col] < lower) | (df[col] > upper)).sum()
        outlier_summary[col] = outlier_count
    return outlier_summary

# Fill missing values (example: median for numeric, mode for categorical)
def fill_missing(df):
    for col in df.columns:
        if df[col].dtype in [np.float64, np.int64]:
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])
    return df

# Standardize numeric columns (z-score)
def standardize_numeric(df):
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = (df[numeric_cols] - df[numeric_cols].mean()) / df[numeric_cols].std()
    return df

# Group by SIC code and region, create summary tables
def group_and_summarize(df):
    group_cols = []
    if 'SIC' in df.columns:
        group_cols.append('SIC')
    if 'Region' in df.columns:
        group_cols.append('Region')
    if group_cols:
        summary = df.groupby(group_cols).agg(['mean', 'median', 'count'])
        summary.to_excel('summary_by_group.xlsx')
        return summary
    return None

# Main cleaning pipeline
def clean_preprocess_standardize():
    print('Missing values summary:')
    print(missing_values_summary(df))
    print('\nOutlier summary:')
    print(detect_outliers(df))
    df_clean = fill_missing(df)
    df_clean = standardize_numeric(df_clean)
    summary = group_and_summarize(df_clean)
    if summary is not None:
        print('\nSummary table saved as summary_by_group.xlsx')
    else:
        print('\nNo grouping columns found for summary.')
    df_clean.to_excel('uk-finance-smes-cleaned.xlsx', index=False)
    print('Cleaned and standardized data saved as uk-finance-smes-cleaned.xlsx')

if __name__ == '__main__':
    clean_preprocess_standardize()
