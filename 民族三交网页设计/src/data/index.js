// 城市数据：北京、上海、成都 2005/2015年六指标及三交总指数
export const cityData = {
  '北京': {
    coords: [116.46, 39.92],
    years: {
      2005: {
        '居住空间融合度': 0.0678,
        '社会互动频率': 0.0615,
        '语言与文化交流': 0.9543,
        '跨民族婚姻率': 0.0777,
        '身份认同': 0.9186,
        '社会整合度': 0.4506,
        '三交总指数': 0.3608
      },
      2015: {
        '居住空间融合度': 0.0904,
        '社会互动频率': 0.0729,
        '语言与文化交流': 0.9876,
        '跨民族婚姻率': 0.0826,
        '身份认同': 0.9492,
        '社会整合度': 0.3384,
        '三交总指数': 0.3929
      }
    }
  },
  '上海': {
    coords: [121.48, 31.22],
    years: {
      2005: {
        '居住空间融合度': 0.0157,
        '社会互动频率': 0.0198,
        '语言与文化交流': 0.9383,
        '跨民族婚姻率': 0.0089,
        '身份认同': 0.1289,
        '社会整合度': 0.9127,
        '三交总指数': 0.3154
      },
      2015: {
        '居住空间融合度': 0.0294,
        '社会互动频率': 0.0341,
        '语言与文化交流': 0.9773,
        '跨民族婚姻率': 0.0230,
        '身份认同': 0.9045,
        '社会整合度': 0.6081,
        '三交总指数': 0.3961
      }
    }
  },
  '成都': {
    coords: [104.06, 30.67],
    years: {
      2005: {
        '居住空间融合度': 0.0130,
        '社会互动频率': 0.0090,
        '语言与文化交流': 0.8841,
        '跨民族婚姻率': 0.0114,
        '身份认同': 0.1356,
        '社会整合度': 0.9670,
        '三交总指数': 0.3171
      },
      2015: {
        '居住空间融合度': 0.0180,
        '社会互动频率': 0.0119,
        '语言与文化交流': 0.9020,
        '跨民族婚姻率': 0.0103,
        '身份认同': 0.9178,
        '社会整合度': 0.3463,
        '三交总指数': 0.3336
      }
    }
  }
}

// AHP最终权重
export const ahpWeights = {
  '跨民族婚姻率': 0.186635,
  '居住空间融合度': 0.182911,
  '社会整合度': 0.177360,
  '社会互动频率': 0.161974,
  '身份认同': 0.157381,
  '语言与文化交流': 0.133740
}

// 三交维度划分
export const dimensions = {
  '交往': ['跨民族婚姻率', '居住空间融合度', '社会互动频率'],
  '交流': ['语言与文化交流', '身份认同'],
  '交融': ['社会整合度']
}

// 指标颜色映射
export const indicatorColors = {
  '跨民族婚姻率': '#ef5350',
  '居住空间融合度': '#ffa726',
  '社会整合度': '#66bb6a',
  '社会互动频率': '#42a5f5',
  '身份认同': '#ab47bc',
  '语言与文化交流': '#26c6da'
}

// 计算三交总指数
export function calculateTotalIndex(indicators) {
  let total = 0
  for (const [key, weight] of Object.entries(ahpWeights)) {
    total += (indicators[key] || 0) * weight
  }
  return Math.round(total * 10000) / 10000
}

// 计算维度得分
export function calculateDimensionScore(indicators, dimensionName) {
  const dims = dimensions[dimensionName]
  let score = 0
  let totalWeight = 0
  for (const ind of dims) {
    score += (indicators[ind] || 0) * ahpWeights[ind]
    totalWeight += ahpWeights[ind]
  }
  return totalWeight > 0 ? Math.round((score / totalWeight) * 10000) / 10000 : 0
}

// 计算变化率
export function calculateChangeRate(oldVal, newVal) {
  if (oldVal === 0) return newVal > 0 ? 100 : 0
  return Math.round(((newVal - oldVal) / oldVal) * 10000) / 100
}

// 格式化百分比
export function formatPercent(val) {
  return (val * 100).toFixed(2) + '%'
}
