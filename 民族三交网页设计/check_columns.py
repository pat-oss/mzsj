import pandas as pd

df = pd.read_excel('2005成都.xlsx')
cols = df.columns.tolist()

print("=== 2005成都.xlsx 列信息 ===")
print(f"总行数: {len(df)}")
print(f"总列数: {len(cols)}")
print("\n列名列表:")
for i, col in enumerate(cols):
    print(f"{i+1}. {col}")

# 检查是否包含期望的列
expected_cols = ['r5', 'r14', 'r150', 'r17', 'r20_02', 'ren_code']
print("\n=== 检查期望的列 ===")
for col in expected_cols:
    if col in cols:
        print(f"✓ {col} 存在")
    else:
        print(f"✗ {col} 不存在")
