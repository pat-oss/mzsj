# -*- coding: utf-8 -*-
"""
民族三交体系综合评估代码
整合居住空间融合度、社会互动频率、语言与文化交流、跨民族婚姻率、
身份认同、社会整合度六个维度，按权重计算综合得分。

作者：AI Assistant
日期：2026-05-16
"""

import pandas as pd
import numpy as np
from typing import Dict, Union, Optional

# ==================== 配置权重 ====================
WEIGHTS = {
    'residential_integration': 0.1829,   # 居住空间融合度
    'social_interaction': 0.1620,        # 社会互动频率
    'language_culture': 0.1337,          # 语言与文化交流
    'inter_marriage': 0.1866,            # 跨民族婚姻率
    'identity': 0.1574,                  # 身份认同（同族率）
    'social_integration': 0.1774         # 社会整合度
}

# ==================== 辅助函数 ====================
def ethnic_code_2005(row):
    """2005年民族编码（r5）：1=汉族，其余为少数民族"""
    return row['r5'] if pd.notna(row['r5']) else None

def ethnic_code_2015(row):
    """2015年民族编码（M37）：1=汉族，其余为少数民族"""
    return row['M37'] if pd.notna(row['M37']) else None

def is_han_2005(ethnic):
    return ethnic == 1

def is_han_2015(ethnic):
    return ethnic == 1

# ==================== 居住空间融合度 ====================
def calc_residential_integration(df: pd.DataFrame, year: int) -> float:
    """
    计算居住空间融合度 = 多民族家庭数 / 总家庭数
    多民族家庭：家庭内至少有两个不同民族成员
    """
    if year == 2005:
        # 2005年：使用家庭ID识别（按户主累积）
        # 户主标志：ren_code == 1
        df['is_head'] = df['ren_code'] == 1
        df['household_id'] = df['is_head'].cumsum()
        ethnicity_col = 'r5'
    else:  # 2015
        # 2015年：使用M33 == 0 作为户主标志
        df['is_head'] = df['M33'] == 0
        df['household_id'] = df['is_head'].cumsum()
        ethnicity_col = 'M37'
    
    # 每户的民族种类数
    household_ethnicities = df.groupby('household_id')[ethnicity_col].nunique()
    total_households = len(household_ethnicities)
    if total_households == 0:
        return 0.0
    multi_ethnic = (household_ethnicities > 1).sum()
    return multi_ethnic / total_households

# ==================== 社会互动频率 ====================
def code_to_sector(code_str):
    """行业代码（四位）映射到门类（A-T）"""
    if pd.isna(code_str):
        return None
    try:
        code = str(int(code_str)).zfill(4)
        first_two = int(code[:2])
    except:
        return None
    # 基于GB/T 4754-2011
    if 1 <= first_two <= 5: return 'A'
    elif 6 <= first_two <= 12: return 'B'
    elif 13 <= first_two <= 43: return 'C'
    elif 44 <= first_two <= 46: return 'D'
    elif 47 <= first_two <= 50: return 'E'
    elif 51 <= first_two <= 52: return 'F'
    elif 53 <= first_two <= 60: return 'G'
    elif 61 <= first_two <= 62: return 'H'
    elif 63 <= first_two <= 65: return 'I'
    elif 66 <= first_two <= 69: return 'J'
    elif first_two == 70: return 'K'
    elif 71 <= first_two <= 72: return 'L'
    elif 73 <= first_two <= 75: return 'M'
    elif 76 <= first_two <= 78: return 'N'
    elif 79 <= first_two <= 81: return 'O'
    elif first_two == 82: return 'P'
    elif 83 <= first_two <= 84: return 'Q'
    elif 85 <= first_two <= 89: return 'R'
    elif 90 <= first_two <= 97: return 'S'
    elif first_two == 99: return 'T'
    else: return 'Z'

def calc_social_interaction(df: pd.DataFrame, year: int) -> float:
    """
    社会互动频率 = 1 - 行业集中度
    行业集中度 = (Σ_j (Σ_m N_jm^2 / N_j)) / N
    其中N_j为行业j总就业人数，N_jm为行业j中民族m的就业人数，N为总就业人数
    """
    if year == 2005:
        # 2005年职业代码列：r20_02
        industry_col = 'r20_02'
        ethnic_col = 'r5'
        # 仅保留有有效行业代码且有民族信息的个体
        df_work = df.dropna(subset=[industry_col, ethnic_col]).copy()
    else:
        # 2015年：M56为行业代码（文本），M57为职业，取M56
        industry_col = 'M56'
        ethnic_col = 'M37'
        df_work = df.dropna(subset=[industry_col, ethnic_col]).copy()
    
    if len(df_work) == 0:
        return 0.0
    
    # 映射行业门类
    df_work['sector'] = df_work[industry_col].apply(code_to_sector)
    df_work = df_work.dropna(subset=['sector'])
    if len(df_work) == 0:
        return 0.0
    
    # 按门类和民族分组
    grouped = df_work.groupby(['sector', ethnic_col]).size().reset_index(name='count')
    N = grouped['count'].sum()  # 总就业人数
    
    # 每个门类总人数 N_j
    sector_total = grouped.groupby('sector')['count'].sum().rename('N_j')
    grouped = grouped.merge(sector_total, on='sector')
    grouped['N_jm_sq'] = grouped['count'] ** 2
    sector_sum_sq = grouped.groupby('sector')['N_jm_sq'].sum().rename('sum_Njm_sq')
    sector_data = sector_total.to_frame().join(sector_sum_sq)
    sector_data['sum_Njm_sq_over_Nj'] = sector_data['sum_Njm_sq'] / sector_data['N_j']
    avg_concentration = sector_data['sum_Njm_sq_over_Nj'].sum() / N
    social_freq = 1 - avg_concentration
    return social_freq

# ==================== 语言与文化交流 ====================
def calc_language_culture(df: pd.DataFrame, year: int) -> float:
    """
    语言与文化交流：少数民族中识字且小学及以上学历的比例
    """
    if year == 2005:
        ethnic_col = 'r5'
        literacy_col = 'r14'   # 1=识字
        edu_col = 'r17'        # 教育程度编码，>=3为小学及以上（需确认）
        # 2005年示例中r17: 1=未上学,2=扫盲班,3=小学,... 所以小学及以上为 >=3
        df_minority = df[df[ethnic_col] != 1].copy()
        if len(df_minority) == 0:
            return 0.0
        literate = df_minority[literacy_col] == 1
        edu_qualified = df_minority[edu_col] >= 3
        qualified = literate & edu_qualified
    else:  # 2015
        ethnic_col = 'M37'
        literacy_col = 'M50'   # 1=识字
        edu_col = 'M51'        # 教育程度，>=2为小学及以上
        df_minority = df[df[ethnic_col] != 1].copy()
        if len(df_minority) == 0:
            return 0.0
        literate = df_minority[literacy_col] == 1
        edu_qualified = df_minority[edu_col] >= 2
        qualified = literate & edu_qualified
    
    total_minority = len(df_minority)
    if total_minority == 0:
        return 0.0
    qualified_count = qualified.sum()
    return qualified_count / total_minority

# ==================== 跨民族婚姻率 ====================
def calc_inter_marriage(df: pd.DataFrame, year: int) -> float:
    """
    跨民族婚姻率 = 夫妻民族不同的对数 / 总夫妻对数
    """
    if year == 2005:
        # 户主: ren_code==1, 配偶: ren_code==2
        heads = df[df['ren_code'] == 1][['id', 'r5']].copy()
        heads.columns = ['id', 'head_ethnic']
        spouses = df[df['ren_code'] == 2][['id', 'r5']].copy()
        spouses.columns = ['id', 'sp_ethnic']
        couples = pd.merge(heads, spouses, on='id', how='inner')
    else:
        # 2015: 使用家庭ID识别夫妻（户主和配偶）
        # 先构造家庭ID
        df['is_head'] = df['M33'] == 0
        df['household_id'] = df['is_head'].cumsum()
        heads = df[df['M33'] == 0][['household_id', 'M37']].copy()
        heads.columns = ['household_id', 'head_ethnic']
        spouses = df[df['M33'] == 1][['household_id', 'M37']].copy()
        spouses.columns = ['household_id', 'sp_ethnic']
        couples = pd.merge(heads, spouses, on='household_id', how='inner')
    
    if len(couples) == 0:
        return 0.0
    inter = couples['head_ethnic'] != couples['sp_ethnic']
    return inter.sum() / len(couples)

# ==================== 身份认同（同族率）====================
def calc_identity(df: pd.DataFrame, year: int) -> float:
    """
    身份认同 = 户主与子女民族相同的比例（同族率）
    """
    if year == 2005:
        # 构造家庭ID
        df['is_head'] = df['ren_code'] == 1
        df['household_id'] = df['is_head'].cumsum()
        # 户主信息
        heads = df[df['ren_code'] == 1][['household_id', 'r5', 'age']].copy()
        heads.columns = ['household_id', 'head_ethnic', 'head_age']
        # 推断子女：年龄差15-50岁（基于户主年龄）
        merged = df.merge(heads, on='household_id', how='left')
        merged['age_diff'] = merged['head_age'] - merged['age']
        children = merged[(merged['age_diff'] >= 15) & (merged['age_diff'] <= 50)].copy()
        if len(children) == 0:
            return 0.0
        same = children['r5'] == children['head_ethnic']
        return same.sum() / len(children)
    else:
        # 2015年：直接使用M33=2为子女
        df['is_head'] = df['M33'] == 0
        df['household_id'] = df['is_head'].cumsum()
        heads = df[df['M33'] == 0][['household_id', 'M37']].copy()
        heads.columns = ['household_id', 'head_ethnic']
        children = df[df['M33'] == 2][['household_id', 'M37']].copy()
        children.columns = ['household_id', 'child_ethnic']
        if len(children) == 0:
            return 0.0
        merged = children.merge(heads, on='household_id', how='inner')
        same = merged['child_ethnic'] == merged['head_ethnic']
        return same.sum() / len(merged)

# ==================== 社会整合度 ====================
def calc_social_integration(df: pd.DataFrame, year: int) -> float:
    """
    社会整合度评分 = 0.3*长期居住比例 + 0.35*(1-教育差异系数) + 0.35*(1-职业差异指数)
    """
    # 长期居住比例
    if year == 2005:
        minority = df[df['r5'] != 1]
        if len(minority) == 0:
            long_term = 0.0
        else:
            # 长期居住：r14==1 且 r150==1（r150可能是离开户口地时间？根据原始代码）
            long_term_minority = minority[(minority['r14'] == 1) & (minority['r150'] == 1)]
            long_term = len(long_term_minority) / len(minority)
        # 教育差异系数
        edu_div = calc_diversity_index(df, year, 'r17')
        # 职业差异指数（r20_02）
        occ_div = calc_diversity_index(df, year, 'r20_02')
    else:
        minority = df[df['M37'] != 1]
        if len(minority) == 0:
            long_term = 0.0
        else:
            # 长期居住：M42 in [4,5,6,7,8]（居住时间5年以上）
            long_term_codes = [4,5,6,7,8]
            minority_valid = minority.dropna(subset=['M42'])
            long_term_minority = minority_valid[minority_valid['M42'].isin(long_term_codes)]
            long_term = len(long_term_minority) / len(minority_valid) if len(minority_valid) > 0 else 0.0
        edu_div = calc_diversity_index(df, year, 'M51')
        occ_div = calc_diversity_index(df, year, 'M56')
    
    edu_integration = 1 - edu_div
    occ_integration = 1 - occ_div
    score = 0.3 * long_term + 0.35 * edu_integration + 0.35 * occ_integration
    return score

def calc_diversity_index(df: pd.DataFrame, year: int, field_name: str) -> float:
    """
    计算少数民族与汉族在某个变量上的差异指数（D指数）
    D = 0.5 * Σ |p_min - p_han|
    """
    if year == 2005:
        ethnic_col = 'r5'
        han_code = 1
    else:
        ethnic_col = 'M37'
        han_code = 1
    
    minority = df[df[ethnic_col] != han_code]
    han = df[df[ethnic_col] == han_code]
    
    minority_valid = minority.dropna(subset=[field_name])
    han_valid = han.dropna(subset=[field_name])
    
    if len(minority_valid) == 0 or len(han_valid) == 0:
        return 0.0
    
    min_dist = minority_valid[field_name].value_counts(normalize=True).sort_index()
    han_dist = han_valid[field_name].value_counts(normalize=True).sort_index()
    all_cats = min_dist.index.union(han_dist.index)
    min_dist = min_dist.reindex(all_cats, fill_value=0)
    han_dist = han_dist.reindex(all_cats, fill_value=0)
    d = 0.5 * np.sum(np.abs(min_dist - han_dist))
    return d

# ==================== 主函数 ====================
def calculate_all_indicators(file_path: str, year: int) -> Dict[str, Union[float, Dict]]:
    """
    计算所有六个维度的指标以及综合得分
    参数:
        file_path: Excel文件路径
        year: 2005 或 2015
    返回:
        dict: 包含各指标值和最终得分的字典
    """
    print(f"\n正在处理 {year} 年数据: {file_path}")
    df = pd.read_excel(file_path)
    print(f"数据行数: {len(df)}")
    
    # 1. 居住空间融合度
    res_integ = calc_residential_integration(df, year)
    print(f"居住空间融合度: {res_integ:.4f}")
    
    # 2. 社会互动频率
    soc_interact = calc_social_interaction(df, year)
    print(f"社会互动频率: {soc_interact:.4f}")
    
    # 3. 语言与文化交流
    lang_culture = calc_language_culture(df, year)
    print(f"语言与文化交流比例: {lang_culture:.4f}")
    
    # 4. 跨民族婚姻率
    marriage = calc_inter_marriage(df, year)
    print(f"跨民族婚姻率: {marriage:.4f}")
    
    # 5. 身份认同（同族率）
    identity = calc_identity(df, year)
    print(f"身份认同(同族率): {identity:.4f}")
    
    # 6. 社会整合度
    soc_integ = calc_social_integration(df, year)
    print(f"社会整合度评分: {soc_integ:.4f}")
    
    # 计算综合得分
    final_score = (
        WEIGHTS['residential_integration'] * res_integ +
        WEIGHTS['social_interaction'] * soc_interact +
        WEIGHTS['language_culture'] * lang_culture +
        WEIGHTS['inter_marriage'] * marriage +
        WEIGHTS['identity'] * identity +
        WEIGHTS['social_integration'] * soc_integ
    )
    
    results = {
        'year': year,
        'residential_integration': round(res_integ, 6),
        'social_interaction': round(soc_interact, 6),
        'language_culture': round(lang_culture, 6),
        'inter_marriage': round(marriage, 6),
        'identity': round(identity, 6),
        'social_integration': round(soc_integ, 6),
        'final_score': round(final_score, 6)
    }
    return results

def main():
    """示例：处理单个文件"""
    # 请根据实际文件路径修改
    file_path_2005 = r"C:\Users\ASUS\Desktop\上海、成都\2005年北京市微观数据.xlsx"   # 示例路径
    file_path_2015 = r"C:\Users\ASUS\Desktop\上海、成都\2015年北京市微观数据.xlsx"
    
    # 计算2005年
    res_2005 = calculate_all_indicators(file_path_2005, year=2005)
    # 计算2015年
    res_2015 = calculate_all_indicators(file_path_2015, year=2015)
    
    # 输出汇总表
    print("\n" + "="*60)
    print("民族三交体系评估结果汇总")
    print("="*60)
    print(f"{'指标':<20} {'2005年':<12} {'2015年':<12}")
    print("-"*60)
    for key in ['residential_integration', 'social_interaction', 'language_culture',
                'inter_marriage', 'identity', 'social_integration', 'final_score']:
        label_map = {
            'residential_integration': '居住空间融合度',
            'social_interaction': '社会互动频率',
            'language_culture': '语言与文化交流',
            'inter_marriage': '跨民族婚姻率',
            'identity': '身份认同(同族率)',
            'social_integration': '社会整合度',
            'final_score': '综合得分'
        }
        label = label_map[key]
        val_2005 = res_2005[key]
        val_2015 = res_2015[key]
        print(f"{label:<20} {val_2005:<12.4f} {val_2015:<12.4f}")
    print("="*60)

if __name__ == "__main__":
    main()
