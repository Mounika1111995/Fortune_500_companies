
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import requests
from bs4 import BeautifulSoup
import re

#scrape the real website
# URL Template for  fortune 500 companies 
url1='https://www.screener.in/screens/355742/top-500-companies/'


# http header: a real browser avoid 403 blocks
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:106.0) Gecko/20100101 Firefox/106.0',
}

def get_page(page_num:int)->list[dict]:
    ''' Scrape a single page and return list of company rows.'''
    url=f"{url1}?page={page_num}"
    page1=requests.get(url,headers=headers,timeout=15)   # go get url web page
    soup=BeautifulSoup(page1.text)             # takes the Raw html string using Beautifulsoup class and stored in soup variable

    # get all companies data
    # get all column names
    columns=[th.get_text(strip=True) for th in soup.find_all("th")]
    
    # get all rows
    rows=[]
    for c in soup.find_all("tr")[1:]:   ## skip header row   
         cells=c.find_all("td")              ## it is find all td tag data
         if len(cells)<2:                ## skip Empty rows and repeated header rows
              continue                    ## safety skip rows, no crash the program
         row={}
         for j, k in enumerate(cells):
                if j<len(columns):
                    a_tag=k.find("a")               ## it is find all 'a' tag   
                    if a_tag and j==1:
                        row["URL"]="https://www.screener.in" + a_tag["href"]    # the Name column also grab the URL
                    row[columns[j]]=k.get_text(strip=True)    # save text under the column name
            
         rows.append(row)
    return rows
def scrape_all_pages(Max_pages:int=500)->pd.DataFrame:    # it takes maximum pages and return output dataframe
    '''Scrape all pages and retunrn the a data frame'''
    all_rows=[]                                           # store rows from all pages
    for page in range(1,Max_pages+1):
        print(f'scraping page {page}....')
        try:
            rows=get_page(page)   # we are calling get page function
            if not rows:
                print(f"No data found on page {page}.")   # No more pages exist
                break
            all_rows.extend(rows)       # append all rows from current page
        except requests.HTTPError as e:     # status code: 404,500 client code error
            print(f"HTTP error on page{page}:{e}")
            break
        except Exception as e:
            print(f'Error on page (page):{e}')
            break                    # stops scraping gracefully
    df=pd.DataFrame(all_rows)
    return df

## main program
df=scrape_all_pages(Max_pages=20)
print(f"Total companies scraped: {len(df)}")  
print(df.head())

# save to csv file
df.to_csv("Top500_companies.csv",index=True)
print('saved_Top_500_companies.csv' )
               

# ******** Data Loading and Cleaning the data ********

df=pd.read_csv('Top500_companies.csv')  # Loads the raw csv file into a pandas DataFrame called df

# Basic Inspection
print("Shape of the file:",df.shape)   
print(df.head())
print(df.drop('Unnamed: 0',axis=1,inplace=True))
print(df.shape)
print("Columns:",df.columns.tolist())
print('Information of file:',df.info())

# clean column names(Remove extra spaces if any)
df.columns=df.columns.str.strip()

# convert all financial column from text to numeric columns
numeric_columns=['CMPRs.', 'P/E', 'Mar CapRs.Cr.', 'Div Yld%', 
                   'NP QtrRs.Cr.', 'Qtr Profit Var%', 'Sales QtrRs.Cr.', 
                   'Qtr Sales Var%', 'ROCE%', 'ROE 5Yr%', 'ROE 3Yr%', 'ROE 7Yr%']

for i in numeric_columns:
    df[i]=pd.to_numeric(df[i],errors='coerce')

# handle missing values()
print("\nMissing Values:\n",df.isnull().sum())

# we drop only if important columns are missing
critical_cols=['CMPRs.','Mar CapRs.Cr.','P/E','ROE 5Yr%','ROCE%']     # Most important columns  for analysis 
df_clean=df.dropna(subset=critical_cols)      # Delets any row that is missing values in any of these critical columns
print('\n Shape After dropping critical missing rows:',df_clean.shape)
print('Rows Removed:',df.shape[0]-df_clean.shape[0])       # Calculate and print how many rows were deleted

# check remaining missing values
print('\n Missing values ofter cleaning:\n')
print(df_clean.isnull().sum())


# Fill very few remaining missing values with median
for j in numeric_columns:
    if df_clean[j].isnull().sum()>0:
        median_val=df_clean[j].median()
        df_clean[j]=df_clean[j].fillna(median_val)
        print(f"filled{df_clean.isnull().sum()} missing values in {j}")
        
print("\n Final Shape:",df_clean.shape)
print("\n Final missing values:\n",df_clean.isnull().sum())

# save cleadned file
df_clean.to_csv("Top500_companies_cleaned.csv", index=False)
print("✅ Saved cleaned file: Top500_companies_cleaned.csv")

df=df_clean.copy()   # use cleaned data from now on


#  ********* EXPLORATORY DATA ANALYSIS(EDA) **********
print("\n Starting EDA.....")

print("\n *** Descriptive Statistics ***")
print(df.describe().round(2))     # Shows count,mean,std,min,25%,50%,75%,max values for every numeric column

# Top 10 companies by market capital
top10=df.nlargest(10,'Mar CapRs.Cr.')[['Name', 'Mar CapRs.Cr.', 'CMPRs.', 'P/E', 'Div Yld%','ROE 5Yr%', 'ROCE%']]


# Visualizations
plt.figure(figsize=(18,22),facecolor='lightgrey')

# Plot1: Market capital Distribution
plt.subplot(2,3,1,facecolor='lightblue')
sns.histplot(df['Mar CapRs.Cr.'],bins=50,color='green',edgecolor='black',kde=True)
plt.xscale('log')
plt.title('Market Capitalization Distribution',fontweight='bold',fontsize=20)
plt.xlabel('Market Cap(Cr)',fontsize=15,color='purple')

# plot2: P/E Ratio
plt.subplot(2,3,2,facecolor='lightgreen')
sns.histplot(df['P/E'],bins=40,color='maroon',edgecolor='black',kde=True)
plt.title('P/E Ratio Distribution',fontweight='bold',fontsize=20)
plt.xlabel('P/E',fontsize=15,color='purple')

# plot3: ROCE
plt.subplot(2,3,3,facecolor='lightblue')
sns.histplot(df['ROCE%'],bins=30,color='red',edgecolor='black',kde=True)
plt.title('ROCE % Distribution',fontweight='bold',fontsize=20)
plt.xlabel('ROCE %',fontsize=15,color='purple')

# plot 4: ROE 5Yr
plt.subplot(2,3,4,facecolor='lightgreen')
sns.histplot(df['ROE 5Yr%'],bins=30,color='darkblue',edgecolor='black',kde=True)
plt.title('ROE 5 Year % Distribution',fontweight='bold',fontsize=20)
plt.xlabel('ROE 5Yr %',fontsize=15,color='purple')

# plot 5: Dividend Yield
plt.subplot(2,3,5,facecolor='lightblue')
sns.histplot(df['Div Yld%'],bins=30,color='yellow',edgecolor='black',kde=True)
plt.title('Dividend Yield % Distribution',fontweight='bold',fontsize=20)
plt.xlabel('Div Yield %',fontsize=15,color='purple')

# plot 6: Quaterly Profit Growth
plt.subplot(2,3,6,facecolor='lightgreen')
sns.histplot(df['Qtr Profit Var%'],bins=30,color='orange',edgecolor='black',kde=True)
plt.title('Quaterly Profit Growth % Distribution',fontweight='bold',fontsize=20)
plt.xlabel('QoQ Profit Var %',fontsize=15,color='purple')

plt.tight_layout()
plt.show()


# correlation Heat Map
plt.figure(figsize=(10,8))
corr_cols=['P/E', 'Mar CapRs.Cr.', 'Div Yld%', 'ROCE%','ROE 5Yr%', 'ROE 3Yr%', 'Qtr Profit Var%']
sns.heatmap(df[corr_cols].corr(),annot=True,cmap='coolwarm',center=0,fmt='.2f')
plt.title('Correlation Matrix - Key Financial Metrics',fontweight='bold',fontsize=20 )
plt.show()


# Scatter plot: ROCE vs P/E(buble size= Market Cap)
plt.figure(figsize=(12,6))
sns.scatterplot(data=df,x='ROCE%',y='P/E',size='Mar CapRs.Cr.',hue='Div Yld%',alpha=0.7,palette='viridis')
plt.title('ROCE VS P/E (Bubble size=Market Cap)',fontweight='bold',fontsize=20)
plt.xlabel('ROCE %',fontsize=15,color='purple')
plt.ylabel('P/E Ratio',fontsize=15,color='purple')
plt.show()


# ******* INVESTMENT SCREENING FILTERS *******

print("\n Investment Screening Filters")

# Filter 1: Quality Compounders
quality=df[
    (df["ROE 5Yr%"]>20) &        # Consistent high return on equity
    (df['ROCE%']>15) &           # Efficient copital allocation
    (df['P/E']<35) &             # Not to Expensive
    (df['Div Yld%']>0.5)         # Pays some dividend
].nlargest(15,'Mar CapRs.Cr.')

print("\n1. Quality Compounders (High ROE + Good ROCE + Reasonable P/E):")
print(quality[['Name', 'Mar CapRs.Cr.', 'P/E', 'ROCE%', 'ROE 5Yr%', 'Div Yld%']])


# Filter 2: value stocks
value=df[
    (df['P/E']<18) &                 # plotlow p/E Ratio
    (df['Div Yld%']> 1.5) &
    (df['ROE 5Yr%']> 12)
].nlargest(10,'Mar CapRs.Cr.')

print("\n2. Value Stocks (Low P/E + High Dividend):")
print(value[['Name', 'Mar CapRs.Cr.', 'P/E', 'Div Yld%', 'ROE 5Yr%']])

# Filter 3: High Growth
growth=df[
    (df['Qtr Profit Var%']>20) &       # Strong recent profit growth
    (df['ROE 5Yr%'] > 18) &            # Good long term priftability
    (df['P/E']<40)                     # Not EXtremely expensive
    ].nlargest(10,'Mar CapRs.Cr.')

print("\n3. High Growth Companies:")
print(growth[['Name', 'Mar CapRs.Cr.', 'P/E', 'Qtr Profit Var%', 'ROE 5Yr%']])


# Save all Screened lists
quality.to_csv("Screened_Quality_Compounders.csv", index=False)
value.to_csv("Screened_Value_Stocks.csv", index=False)
growth.to_csv("Screened_High_Growth.csv", index=False)
print("\n✅ All screened files saved!")

# ***** FINAL SUMMARY *****
print('/n'+'*'*40)
print(' EDA PROJECT COMPLETED SUCCESSFULLY!')
print('FIles created:')
print("   • Top500_companies.csv")
print("   • Top500_companies_cleaned.csv")
print("   • Screened_Quality_Compounders.csv")
print("   • Screened_Value_Stocks.csv")
print("   • Screened_High_Growth.csv")
print("="*40)

# %%


# %%


# %%



