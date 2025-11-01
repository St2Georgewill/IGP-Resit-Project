import pandas as pd


# Load cleaned data
df = pd.read_excel('uk-finance-smes-cleaned.xlsx')

# Convert relevant columns to numeric, handling symbols and missing values
def to_numeric(col):
    return pd.to_numeric(col.astype(str).str.replace(r'[^\d.-]', '', regex=True), errors='coerce')

for col in ['Assets', 'Liabilities', 'Sales/Revenue', 'Market Cap', 'No. of Employees']:
    if col in df.columns:
        df[col] = to_numeric(df[col])
if 'Inventory' in df.columns:
    df['Inventory'] = to_numeric(df['Inventory'])
if 'Net Income' in df.columns:
    df['Net Income'] = to_numeric(df['Net Income'])

# --- Ratio Calculations ---
# Assumptions: columns exist for required calculations. Adjust column names as needed.
# Liquidity Ratios
# Current Ratio = Assets / Liabilities
# Quick Ratio = (Assets - Inventory) / Liabilities (if Inventory column exists)

# Profitability Ratios
# ROE = Net Income / (Assets - Liabilities) (if Net Income column exists)
# ROA = Net Income / Assets

# Leverage Ratios
# Debt-to-Equity = Liabilities / (Assets - Liabilities)

# Add calculated columns

# Calculate ratios, avoid division by zero
df['Current Ratio'] = df['Assets'] / df['Liabilities']
if 'Inventory' in df.columns:
    df['Quick Ratio'] = (df['Assets'] - df['Inventory']) / df['Liabilities']
else:
    df['Quick Ratio'] = df['Assets'] / df['Liabilities']
if 'Net Income' in df.columns:
    df['ROE'] = df['Net Income'] / (df['Assets'] - df['Liabilities'])
    df['ROA'] = df['Net Income'] / df['Assets']
else:
    df['ROE'] = None
    df['ROA'] = None
df['Debt-to-Equity'] = df['Liabilities'] / (df['Assets'] - df['Liabilities'])

# --- Comparison by SIC code or company size ---
group_col = 'Primary SIC Code' if 'Primary SIC Code' in df.columns else None
size_col = 'No. of Employees' if 'No. of Employees' in df.columns else None

if group_col:
    summary = df.groupby(group_col)[['Current Ratio', 'Quick Ratio', 'ROE', 'ROA', 'Debt-to-Equity']].mean()
    summary.to_excel('ratio_summary_by_sic.xlsx')
    print('Saved ratio summary by SIC code to ratio_summary_by_sic.xlsx')

if size_col:
    # Bin company size into small/medium/large for comparison
    max_employees = df[size_col].max()
    if pd.isna(max_employees) or max_employees <= 250:
        bins = [0, 50, 250, 1000]  # Use a default upper bin if max is too small or missing
    else:
        bins = [0, 50, 250, max_employees]
    labels = ['Small', 'Medium', 'Large']
    df['Company Size'] = pd.cut(df[size_col], bins=bins, labels=labels, include_lowest=True)
    size_summary = df.groupby('Company Size')[['Current Ratio', 'Quick Ratio', 'ROE', 'ROA', 'Debt-to-Equity']].mean()
    size_summary.to_excel('ratio_summary_by_size.xlsx')
    print('Saved ratio summary by company size to ratio_summary_by_size.xlsx')

# Save the dataframe with ratios
df.to_excel('uk-finance-smes-with-ratios.xlsx', index=False)
print('Saved full dataset with ratios to uk-finance-smes-with-ratios.xlsx')
