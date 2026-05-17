# -*- coding: utf-8 -*-
"""
首都民族"三交"指数 - Flask后端API
提供指标计算、文件解析、预测计算等接口
整合六大指标计算公式（基于人口普查微观数据）
计算逻辑来自总代码.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import io

app = Flask(__name__)
CORS(app)

WEIGHTS = {
    'residential_integration': 0.1829,
    'social_interaction': 0.1620,
    'language_culture': 0.1337,
    'inter_marriage': 0.1866,
    'identity': 0.1574,
    'social_integration': 0.1774
}

AHP_WEIGHTS = {
    '跨民族婚姻率': 0.186635,
    '居住空间融合度': 0.182911,
    '社会整合度': 0.177360,
    '社会互动频率': 0.161974,
    '身份认同': 0.157381,
    '语言与文化交流': 0.133740
}

DIMENSIONS = {
    '交往': ['跨民族婚姻率', '居住空间融合度', '社会互动频率'],
    '交流': ['语言与文化交流', '身份认同'],
    '交融': ['社会整合度']
}

SOCIAL_INTEGRATION_WEIGHTS = {
    '长期居住比例': 0.30,
    '教育差异系数': 0.35,
    '职业差异指数': 0.35
}

EDU_TO_YEARS = {
    1: 0, 2: 6, 3: 9, 4: 12, 5: 15, 6: 16, 7: 19
}

CITY_DATA = {
    '北京': {
        'coords': [116.46, 39.92],
        '2005': {
            '居住空间融合度': 0.0678, '社会互动频率': 0.0615,
            '语言与文化交流': 0.9543, '跨民族婚姻率': 0.0777,
            '身份认同': 0.9186, '社会整合度': 0.4506,
            '三交总指数': 0.3608
        },
        '2015': {
            '居住空间融合度': 0.0904, '社会互动频率': 0.0729,
            '语言与文化交流': 0.9876, '跨民族婚姻率': 0.0826,
            '身份认同': 0.9492, '社会整合度': 0.3384,
            '三交总指数': 0.3929
        }
    },
    '上海': {
        'coords': [121.48, 31.22],
        '2005': {
            '居住空间融合度': 0.0157, '社会互动频率': 0.0198,
            '语言与文化交流': 0.9383, '跨民族婚姻率': 0.0089,
            '身份认同': 0.1289, '社会整合度': 0.9127,
            '三交总指数': 0.3154
        },
        '2015': {
            '居住空间融合度': 0.0294, '社会互动频率': 0.0341,
            '语言与文化交流': 0.9773, '跨民族婚姻率': 0.0230,
            '身份认同': 0.9045, '社会整合度': 0.6081,
            '三交总指数': 0.3961
        }
    },
    '成都': {
        'coords': [104.06, 30.67],
        '2005': {
            '居住空间融合度': 0.0130, '社会互动频率': 0.0090,
            '语言与文化交流': 0.8841, '跨民族婚姻率': 0.0114,
            '身份认同': 0.1356, '社会整合度': 0.9670,
            '三交总指数': 0.3171
        },
        '2015': {
            '居住空间融合度': 0.0180, '社会互动频率': 0.0119,
            '语言与文化交流': 0.9020, '跨民族婚姻率': 0.0103,
            '身份认同': 0.9178, '社会整合度': 0.3463,
            '三交总指数': 0.3336
        }
    }
}


def code_to_sector(code_str):
    if pd.isna(code_str):
        return None
    try:
        code = str(int(code_str)).zfill(4)
        first_two = int(code[:2])
    except:
        return None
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


def calc_residential_integration(df, year):
    if year == 2005:
        df = df.copy()
        df['is_head'] = df['ren_code'] == 1
        df['household_id'] = df['is_head'].cumsum()
        ethnicity_col = 'r5'
    else:
        df = df.copy()
        df['is_head'] = df['M33'] == 0
        df['household_id'] = df['is_head'].cumsum()
        ethnicity_col = 'M37'

    household_ethnicities = df.groupby('household_id')[ethnicity_col].nunique()
    total_households = len(household_ethnicities)
    if total_households == 0:
        return 0.0
    multi_ethnic = (household_ethnicities > 1).sum()
    return multi_ethnic / total_households


def calc_social_interaction(df, year):
    if year == 2005:
        industry_col = 'r20_02'
        ethnic_col = 'r5'
        df_work = df.dropna(subset=[industry_col, ethnic_col]).copy()
    else:
        industry_col = 'M56'
        ethnic_col = 'M37'
        df_work = df.dropna(subset=[industry_col, ethnic_col]).copy()

    if len(df_work) == 0:
        return 0.0

    df_work['sector'] = df_work[industry_col].apply(code_to_sector)
    df_work = df_work.dropna(subset=['sector'])
    if len(df_work) == 0:
        return 0.0

    grouped = df_work.groupby(['sector', ethnic_col]).size().reset_index(name='count')
    N = grouped['count'].sum()

    sector_total = grouped.groupby('sector')['count'].sum().rename('N_j')
    grouped = grouped.merge(sector_total, on='sector')
    grouped['N_jm_sq'] = grouped['count'] ** 2
    sector_sum_sq = grouped.groupby('sector')['N_jm_sq'].sum().rename('sum_Njm_sq')
    sector_data = sector_total.to_frame().join(sector_sum_sq)
    sector_data['sum_Njm_sq_over_Nj'] = sector_data['sum_Njm_sq'] / sector_data['N_j']
    avg_concentration = sector_data['sum_Njm_sq_over_Nj'].sum() / N
    social_freq = 1 - avg_concentration
    return social_freq


def calc_language_culture(df, year):
    if year == 2005:
        ethnic_col = 'r5'
        literacy_col = 'r14'
        edu_col = 'r17'
        df_minority = df[df[ethnic_col] != 1].copy()
        if len(df_minority) == 0:
            return 0.0
        literate = df_minority[literacy_col] == 1
        edu_qualified = df_minority[edu_col] >= 3
        qualified = literate & edu_qualified
    else:
        ethnic_col = 'M37'
        literacy_col = 'M50'
        edu_col = 'M51'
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


def calc_inter_marriage(df, year):
    if year == 2005:
        heads = df[df['ren_code'] == 1][['id', 'r5']].copy()
        heads.columns = ['id', 'head_ethnic']
        spouses = df[df['ren_code'] == 2][['id', 'r5']].copy()
        spouses.columns = ['id', 'sp_ethnic']
        couples = pd.merge(heads, spouses, on='id', how='inner')
    else:
        df = df.copy()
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


def calc_identity(df, year):
    if year == 2005:
        df = df.copy()
        df['is_head'] = df['ren_code'] == 1
        df['household_id'] = df['is_head'].cumsum()
        heads = df[df['ren_code'] == 1][['household_id', 'r5', 'age']].copy()
        heads.columns = ['household_id', 'head_ethnic', 'head_age']
        merged = df.merge(heads, on='household_id', how='left')
        merged['age_diff'] = merged['head_age'] - merged['age']
        children = merged[(merged['age_diff'] >= 15) & (merged['age_diff'] <= 50)].copy()
        if len(children) == 0:
            return 0.0
        same = children['r5'] == children['head_ethnic']
        return same.sum() / len(children)
    else:
        df = df.copy()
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


def calc_diversity_index(df, year, field_name):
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


def calc_social_integration(df, year):
    results = {}

    if year == 2005:
        minority = df[df['r5'] != 1]
        if len(minority) == 0:
            long_term = 0.0
        else:
            if 'r150' in minority.columns:
                long_term_minority = minority[(minority['r14'] == 1) & (minority['r150'] == 1)]
            else:
                long_term_minority = minority[minority['r14'] == 1]
            long_term = len(long_term_minority) / len(minority) if len(minority) > 0 else 0
        edu_div = calc_diversity_index(df, year, 'r17')
        occ_div = calc_diversity_index(df, year, 'r20_02')
    else:
        minority = df[df['M37'] != 1]
        if len(minority) == 0:
            long_term = 0.0
        else:
            long_term_codes = [4, 5, 6, 7, 8]
            minority_valid = minority.dropna(subset=['M42'])
            long_term_minority = minority_valid[minority_valid['M42'].isin(long_term_codes)]
            long_term = len(long_term_minority) / len(minority_valid) if len(minority_valid) > 0 else 0.0
        edu_div = calc_diversity_index(df, year, 'M51')
        occ_div = calc_diversity_index(df, year, 'M56')

    edu_integration = 1 - edu_div
    occ_integration = 1 - occ_div
    score = 0.3 * long_term + 0.35 * edu_integration + 0.35 * occ_integration

    results['长期居住比例'] = long_term
    results['教育差异系数'] = edu_div
    results['职业差异指数'] = occ_div

    return score, results


def calculate_all_indicators(file_path_or_df, year):
    if isinstance(file_path_or_df, str):
        df = pd.read_excel(file_path_or_df)
    else:
        df = file_path_or_df

    res_integ = calc_residential_integration(df, year)
    soc_interact = calc_social_interaction(df, year)
    lang_culture = calc_language_culture(df, year)
    marriage = calc_inter_marriage(df, year)
    identity = calc_identity(df, year)
    soc_integ, sub_results = calc_social_integration(df, year)

    final_score = (
        WEIGHTS['residential_integration'] * res_integ +
        WEIGHTS['social_interaction'] * soc_interact +
        WEIGHTS['language_culture'] * lang_culture +
        WEIGHTS['inter_marriage'] * marriage +
        WEIGHTS['identity'] * identity +
        WEIGHTS['social_integration'] * soc_integ
    )

    indicators = {
        'year': year,
        '居住空间融合度': round(res_integ, 6),
        '社会互动频率': round(soc_interact, 6),
        '语言与文化交流': round(lang_culture, 6),
        '跨民族婚姻率': round(marriage, 6),
        '身份认同': round(identity, 6),
        '社会整合度': round(soc_integ, 6),
        'final_score': round(final_score, 6)
    }

    details = {
        '居住空间融合度': {'raw': round(res_integ, 6)},
        '社会互动频率': {'raw': round(soc_interact, 6)},
        '语言与文化交流': {'raw': round(lang_culture, 6)},
        '跨民族婚姻率': {'raw': round(marriage, 6)},
        '身份认同': {'raw': round(identity, 6)},
        '社会整合度': {'raw': round(soc_integ, 6), 'sub_indicators': sub_results}
    }

    return indicators, details


def calculate_total_index(indicators):
    total = 0
    for key, weight in AHP_WEIGHTS.items():
        total += indicators.get(key, 0) * weight
    return round(total, 4)


def calculate_dimension_score(indicators, dimension_name):
    dims = DIMENSIONS.get(dimension_name, [])
    score = 0
    total_weight = 0
    for ind in dims:
        score += indicators.get(ind, 0) * AHP_WEIGHTS[ind]
        total_weight += AHP_WEIGHTS[ind]
    return round(score / total_weight, 4) if total_weight > 0 else 0


@app.route('/api/cities', methods=['GET'])
def get_cities():
    result = {}
    for name, data in CITY_DATA.items():
        result[name] = {
            'coords': data['coords'],
            '2005': data['2005'],
            '2015': data['2015']
        }
    return jsonify({'success': True, 'data': result})


@app.route('/api/city/<city_name>', methods=['GET'])
def get_city_detail(city_name):
    if city_name not in CITY_DATA:
        return jsonify({'success': False, 'message': f'未找到城市: {city_name}'}), 404
    return jsonify({'success': True, 'data': CITY_DATA[city_name]})


@app.route('/api/calculate', methods=['POST'])
def calculate_index():
    indicators = request.json.get('indicators', {})
    total_index = calculate_total_index(indicators)

    dimension_scores = {}
    for dim_name in DIMENSIONS:
        dimension_scores[dim_name] = calculate_dimension_score(indicators, dim_name)

    weighted_contributions = {}
    for ind, weight in AHP_WEIGHTS.items():
        weighted_contributions[ind] = round(indicators.get(ind, 0) * weight, 6)

    return jsonify({
        'success': True,
        'data': {
            'total_index': total_index,
            'dimension_scores': dimension_scores,
            'weighted_contributions': weighted_contributions,
            'weights': AHP_WEIGHTS
        }
    })


@app.route('/api/predict', methods=['POST'])
def predict():
    body = request.json
    original = body.get('original', {})
    predicted = body.get('predicted', {})

    original_index = calculate_total_index(original)
    predicted_index = calculate_total_index(predicted)
    diff = round(predicted_index - original_index, 4)

    dimension_changes = {}
    for dim_name in DIMENSIONS:
        orig_score = calculate_dimension_score(original, dim_name)
        pred_score = calculate_dimension_score(predicted, dim_name)
        dimension_changes[dim_name] = {
            'original': orig_score,
            'predicted': pred_score,
            'change': round(pred_score - orig_score, 4)
        }

    indicator_changes = {}
    for ind in AHP_WEIGHTS:
        orig_val = original.get(ind, 0)
        pred_val = predicted.get(ind, 0)
        indicator_changes[ind] = {
            'original': orig_val,
            'predicted': pred_val,
            'change': round(pred_val - orig_val, 4),
            'change_percent': round((pred_val - orig_val) / orig_val * 100, 2) if orig_val != 0 else 0
        }

    return jsonify({
        'success': True,
        'data': {
            'original_index': original_index,
            'predicted_index': predicted_index,
            'index_diff': diff,
            'dimension_changes': dimension_changes,
            'indicator_changes': indicator_changes
        }
    })


@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '未找到上传文件'}), 400

    file = request.files['file']
    if not file.filename:
        return jsonify({'success': False, 'message': '文件名为空'}), 400

    year = request.form.get('year', '2015')
    try:
        year = int(year)
    except ValueError:
        year = 2015

    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(file.read()))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(file.read()))
        else:
            return jsonify({'success': False, 'message': '不支持的文件格式，请上传 .xlsx 或 .csv'}), 400

        indicator_names = list(AHP_WEIGHTS.keys())
        indicators = {}

        if '指标名称' in df.columns and '指标数值' in df.columns:
            for _, row in df.iterrows():
                name = str(row['指标名称']).strip().replace('*', '')
                if name in indicator_names:
                    try:
                        indicators[name] = float(row['指标数值'])
                    except (ValueError, TypeError):
                        pass

        if not indicators:
            for ind in indicator_names:
                if ind in df.columns:
                    try:
                        indicators[ind] = float(df[ind].iloc[0])
                    except (ValueError, TypeError, IndexError):
                        pass

        if indicators and len(indicators) >= 3:
            total_index = calculate_total_index(indicators)
            dimension_scores = {}
            for dim_name in DIMENSIONS:
                dimension_scores[dim_name] = calculate_dimension_score(indicators, dim_name)

            return jsonify({
                'success': True,
                'mode': 'summary',
                'data': {
                    'indicators': indicators,
                    'total_index': total_index,
                    'dimension_scores': dimension_scores,
                    'file_name': file.filename,
                    'rows_parsed': len(df)
                }
            })

        calc_indicators, details = calculate_all_indicators(df, year)

        mapped_indicators = {
            '居住空间融合度': calc_indicators['居住空间融合度'],
            '社会互动频率': calc_indicators['社会互动频率'],
            '语言与文化交流': calc_indicators['语言与文化交流'],
            '跨民族婚姻率': calc_indicators['跨民族婚姻率'],
            '身份认同': calc_indicators['身份认同'],
            '社会整合度': calc_indicators['社会整合度']
        }

        total_index = calculate_total_index(mapped_indicators)
        dimension_scores = {}
        for dim_name in DIMENSIONS:
            dimension_scores[dim_name] = calculate_dimension_score(mapped_indicators, dim_name)

        success_count = sum(1 for v in mapped_indicators.values() if v is not None)

        return jsonify({
            'success': True,
            'mode': 'microdata',
            'year': year,
            'data': {
                'indicators': mapped_indicators,
                'total_index': total_index,
                'details': details,
                'dimension_scores': dimension_scores,
                'file_name': file.filename,
                'rows_parsed': len(df),
                'success_count': success_count
            }
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'文件解析失败: {str(e)}'}), 500


@app.route('/api/weights', methods=['GET'])
def get_weights():
    return jsonify({'success': True, 'data': AHP_WEIGHTS})


@app.route('/api/dimensions', methods=['GET'])
def get_dimensions():
    return jsonify({'success': True, 'data': DIMENSIONS})


@app.route('/api/formulas', methods=['GET'])
def get_formulas():
    formulas = {
        '居住空间融合度': {
            'definition': '多民族家庭（同一户内存在至少两个不同民族）占所有家庭户的比例',
            'formula': '多民族户数 / 总户数',
            'fields_2005': 'ren_code(与户主关系), r5(民族)',
            'fields_2015': 'M33(与户主关系), M37(民族)'
        },
        '社会互动频率': {
            'definition': '跨民族就业共享率，1减去加权平均的行业民族集中度',
            'formula': '1 - Σ_j(Σ_m(Nj,m²/Nj)) / N',
            'fields_2005': 'r5(民族), r20_02(行业)',
            'fields_2015': 'M37(民族), M56(行业)'
        },
        '语言与文化交流': {
            'definition': '少数民族中识字且小学及以上学历的比例',
            'formula': '识字且教育程度≥小学的少数民族人数 / 少数民族总人口',
            'fields_2005': 'r5(民族), r14(识字), r17(教育程度)',
            'fields_2015': 'M37(民族), M50(识字), M51(教育程度)'
        },
        '跨民族婚姻率': {
            'definition': '已婚夫妻中，夫妻双方民族不同的对数占比',
            'formula': '夫妻民族不同的对数 / 夫妻总对数',
            'fields_2005': 'ren_code(与户主关系), r5(民族)',
            'fields_2015': 'M33(与户主关系), M37(民族)'
        },
        '身份认同': {
            'definition': '户主与子女民族相同的比例，反映民族认同的代际传递稳定性',
            'formula': '子女民族与户主民族相同的对数 / 户主-子女总对数',
            'fields_2005': 'ren_code(与户主关系), r5(民族), age(年龄)',
            'fields_2015': 'M33(与户主关系), M37(民族)'
        },
        '社会整合度': {
            'definition': '由长期居住比例、教育差异系数、职业差异指数三个子指标加权合成',
            'formula': '0.3×长期居住比例 + 0.35×(1-教育差异系数) + 0.35×(1-职业差异指数)',
            'fields_2005': 'r5(民族), r14(居住时间), r17(教育程度), r20_02(职业)',
            'fields_2015': 'M37(民族), M42(居住时间), M51(教育程度), M56(职业)'
        }
    }
    return jsonify({'success': True, 'data': formulas})


if __name__ == '__main__':
    print("=" * 60)
    print("  首都民族'三交'指数后端服务")
    print("  API地址: http://localhost:5000")
    print("  接口列表:")
    print("    GET  /api/cities          - 获取所有城市数据")
    print("    GET  /api/city/<name>     - 获取城市详情")
    print("    POST /api/calculate       - 计算总指数")
    print("    POST /api/predict         - 预测对比")
    print("    POST /api/upload          - 上传文件解析")
    print("    GET  /api/weights         - 获取AHP权重")
    print("    GET  /api/dimensions      - 获取维度划分")
    print("    GET  /api/formulas        - 获取计算公式说明")
    print("=" * 60)
    app.run(debug=True, port=5000)