<template>
  <div class="city-detail-page">
    <!-- 面包屑导航 -->
    <div class="breadcrumb-bar">
      <div class="breadcrumb-inner">
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>{{ cityName }}</el-breadcrumb-item>
        </el-breadcrumb>
      </div>
    </div>

    <!-- 城市标题 -->
    <div class="city-header">
      <h1 class="city-title">
        <el-icon><Location /></el-icon>
        {{ cityName }} — 民族"三交"指数详情
      </h1>
      <el-button @click="$router.push('/')">
        <el-icon><Back /></el-icon>
        返回首页
      </el-button>
    </div>

    <!-- 总指数卡片 -->
    <div class="total-index-section">
      <div class="total-card glass-card">
        <div class="total-label">三交总指数</div>
        <div class="total-values">
          <div class="total-item">
            <span class="year">2005年</span>
            <span class="index-val">{{ data2005['三交总指数'] }}</span>
          </div>
          <div class="total-arrow">
            <el-icon :class="totalChange > 0 ? 'up' : 'down'">
              <Top v-if="totalChange > 0" />
              <Bottom v-else />
            </el-icon>
            <span :class="totalChange > 0 ? 'change-up' : 'change-down'">
              {{ totalChange > 0 ? '+' : '' }}{{ totalChange.toFixed(2) }}%
            </span>
          </div>
          <div class="total-item">
            <span class="year">2015年</span>
            <span class="index-val highlight">{{ data2015['三交总指数'] }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 六指标卡片 -->
    <div class="indicators-section">
      <h2 class="section-title">
        <el-icon><DataLine /></el-icon>
        六大核心指标
      </h2>
      <div class="indicator-grid">
        <div
          v-for="ind in indicatorNames"
          :key="ind"
          class="indicator-card glass-card"
        >
          <div class="ind-header" :style="{ borderLeftColor: indicatorColors[ind] }">
            <span class="ind-name">{{ ind }}</span>
            <el-tag size="small" :type="getChangeType(ind)">
              {{ getChangeText(ind) }}
            </el-tag>
          </div>
          <div class="ind-values">
            <div class="ind-val-item">
              <span class="ind-year">2005</span>
              <span class="ind-num">{{ data2005[ind] }}</span>
            </div>
            <div class="ind-val-item">
              <span class="ind-year">2015</span>
              <span class="ind-num highlight">{{ data2015[ind] }}</span>
            </div>
          </div>
          <div class="ind-weight">权重: {{ (ahpWeights[ind] * 100).toFixed(2) }}%</div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="charts-section">
      <div class="chart-row">
        <!-- 柱状对比图 -->
        <div class="chart-card glass-card">
          <h3 class="chart-title">2005 vs 2015 各指标对比</h3>
          <div ref="barChartRef" class="chart-container"></div>
        </div>

        <!-- 维度雷达图 -->
        <div class="chart-card glass-card">
          <h3 class="chart-title">三交维度雷达图（2015）</h3>
          <div ref="radarChartRef" class="chart-container"></div>
        </div>
      </div>

      <!-- 折线趋势图 -->
      <div class="chart-card glass-card full-width">
        <h3 class="chart-title">各指标变化趋势（2005→2015）</h3>
        <div ref="lineChartRef" class="chart-container-wide"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import * as echarts from 'echarts'
import {
  cityData, ahpWeights, indicatorColors, dimensions,
  calculateChangeRate, calculateDimensionScore
} from '../data/index.js'

const route = useRoute()
const cityName = computed(() => route.params.name)
const data = computed(() => cityData[cityName.value])
const data2005 = computed(() => data.value?.years[2005] || {})
const data2015 = computed(() => data.value?.years[2015] || {})

const barChartRef = ref(null)
const radarChartRef = ref(null)
const lineChartRef = ref(null)
let barChart = null
let radarChart = null
let lineChart = null

const indicatorNames = [
  '跨民族婚姻率', '居住空间融合度', '社会整合度',
  '社会互动频率', '身份认同', '语言与文化交流'
]

const totalChange = computed(() => {
  return calculateChangeRate(data2005.value['三交总指数'], data2015.value['三交总指数'])
})

function getChangeType(ind) {
  const rate = calculateChangeRate(data2005.value[ind], data2015.value[ind])
  if (rate > 5) return 'success'
  if (rate > 0) return 'warning'
  if (rate === 0) return 'info'
  return 'danger'
}

function getChangeText(ind) {
  const rate = calculateChangeRate(data2005.value[ind], data2015.value[ind])
  return (rate > 0 ? '+' : '') + rate.toFixed(2) + '%'
}

// 柱状图
function initBarChart() {
  if (!barChartRef.value) return
  barChart = echarts.init(barChartRef.value)

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(13, 71, 161, 0.9)',
      borderColor: '#42a5f5',
      textStyle: { color: '#fff' }
    },
    legend: {
      data: ['2005年', '2015年'],
      textStyle: { color: '#b0bec5' },
      top: 5
    },
    grid: { left: 80, right: 30, top: 40, bottom: 60 },
    xAxis: {
      type: 'category',
      data: indicatorNames.map(n => n.length > 5 ? n.substring(0, 5) + '...' : n),
      axisLabel: {
        color: '#90a4ae',
        rotate: 20,
        fontSize: 11
      },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#90a4ae' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: [
      {
        name: '2005年',
        type: 'bar',
        data: indicatorNames.map(n => data2005.value[n]),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(66, 165, 245, 0.8)' },
            { offset: 1, color: 'rgba(66, 165, 245, 0.2)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '30%'
      },
      {
        name: '2015年',
        type: 'bar',
        data: indicatorNames.map(n => data2015.value[n]),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(239, 83, 80, 0.8)' },
            { offset: 1, color: 'rgba(239, 83, 80, 0.2)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '30%'
      }
    ]
  }
  barChart.setOption(option)
}

// 雷达图
function initRadarChart() {
  if (!radarChartRef.value) return
  radarChart = echarts.init(radarChartRef.value)

  const dimNames = Object.keys(dimensions)
  const scores2005 = dimNames.map(d => calculateDimensionScore(data2005.value, d))
  const scores2015 = dimNames.map(d => calculateDimensionScore(data2015.value, d))

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      backgroundColor: 'rgba(13, 71, 161, 0.9)',
      borderColor: '#42a5f5',
      textStyle: { color: '#fff' }
    },
    legend: {
      data: ['2005年', '2015年'],
      textStyle: { color: '#b0bec5' },
      bottom: 5
    },
    radar: {
      indicator: dimNames.map(d => ({ name: d, max: 1 })),
      shape: 'polygon',
      splitNumber: 5,
      axisName: { color: '#90caf9', fontSize: 14 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      splitArea: {
        areaStyle: {
          color: ['rgba(64,158,255,0.02)', 'rgba(64,158,255,0.05)',
                  'rgba(64,158,255,0.02)', 'rgba(64,158,255,0.05)',
                  'rgba(64,158,255,0.02)']
        }
      },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.15)' } }
    },
    series: [{
      type: 'radar',
      data: [
        {
          name: '2005年',
          value: scores2005,
          lineStyle: { color: '#42a5f5', width: 2 },
          areaStyle: { color: 'rgba(66, 165, 245, 0.15)' },
          itemStyle: { color: '#42a5f5' }
        },
        {
          name: '2015年',
          value: scores2015,
          lineStyle: { color: '#ef5350', width: 2 },
          areaStyle: { color: 'rgba(239, 83, 80, 0.15)' },
          itemStyle: { color: '#ef5350' }
        }
      ]
    }]
  }
  radarChart.setOption(option)
}

// 折线图
function initLineChart() {
  if (!lineChartRef.value) return
  lineChart = echarts.init(lineChartRef.value)

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(13, 71, 161, 0.9)',
      borderColor: '#42a5f5',
      textStyle: { color: '#fff' }
    },
    legend: {
      data: indicatorNames,
      textStyle: { color: '#b0bec5', fontSize: 11 },
      top: 0,
      type: 'scroll'
    },
    grid: { left: 60, right: 30, top: 50, bottom: 40 },
    xAxis: {
      type: 'category',
      data: ['2005年', '2015年'],
      axisLabel: { color: '#90a4ae', fontSize: 13 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#90a4ae' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: indicatorNames.map((name, i) => ({
      name,
      type: 'line',
      data: [data2005.value[name], data2015.value[name]],
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { width: 2, color: Object.values(indicatorColors)[i] },
      itemStyle: { color: Object.values(indicatorColors)[i] }
    }))
  }
  lineChart.setOption(option)
}

function handleResize() {
  barChart?.resize()
  radarChart?.resize()
  lineChart?.resize()
}

onMounted(() => {
  setTimeout(() => {
    initBarChart()
    initRadarChart()
    initLineChart()
  }, 100)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  barChart?.dispose()
  radarChart?.dispose()
  lineChart?.dispose()
})
</script>

<style scoped>
.city-detail-page {
  min-height: 100vh;
  padding: 0 40px 40px;
}

/* 面包屑 */
.breadcrumb-bar {
  background: rgba(0, 0, 0, 0.15);
  padding: 12px 0;
  margin-bottom: 20px;
}

.breadcrumb-inner {
  max-width: 1400px;
  margin: 0 auto;
}

/* 城市标题 */
.city-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.city-title {
  font-size: 26px;
  font-weight: 700;
  color: #e3f2fd;
  display: flex;
  align-items: center;
  gap: 10px;
}

/* 总指数 */
.total-index-section {
  margin-bottom: 28px;
}

.total-card {
  padding: 24px 32px;
  text-align: center;
}

.total-label {
  font-size: 14px;
  color: #90caf9;
  margin-bottom: 16px;
  letter-spacing: 2px;
}

.total-values {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 40px;
}

.total-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.total-item .year {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.5);
}

.total-item .index-val {
  font-size: 36px;
  font-weight: 800;
  color: #e0e0e0;
}

.total-item .index-val.highlight {
  color: #42a5f5;
}

.total-arrow {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.total-arrow .el-icon {
  font-size: 20px;
}

.total-arrow .up { color: #66bb6a; }
.total-arrow .down { color: #ef5350; }

.change-up { color: #66bb6a; font-size: 16px; font-weight: 600; }
.change-down { color: #ef5350; font-size: 16px; font-weight: 600; }

/* 指标区域 */
.section-title {
  font-size: 20px;
  color: #90caf9;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.indicator-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 32px;
}

.indicator-card {
  padding: 16px;
  transition: all 0.3s ease;
}

.indicator-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(64, 158, 255, 0.15);
}

.ind-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-left: 12px;
  border-left: 3px solid;
  margin-bottom: 12px;
}

.ind-name {
  font-size: 14px;
  font-weight: 600;
  color: #e0e0e0;
}

.ind-values {
  display: flex;
  gap: 20px;
  margin-bottom: 8px;
}

.ind-val-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ind-year {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.4);
}

.ind-num {
  font-size: 22px;
  font-weight: 700;
  color: #b0bec5;
}

.ind-num.highlight {
  color: #42a5f5;
}

.ind-weight {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.3);
}

/* 图表区域 */
.charts-section {
  margin-bottom: 32px;
}

.chart-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.chart-card {
  flex: 1;
  padding: 20px;
}

.chart-card.full-width {
  width: 100%;
}

.chart-title {
  font-size: 16px;
  color: #90caf9;
  margin-bottom: 12px;
}

.chart-container {
  width: 100%;
  height: 350px;
}

.chart-container-wide {
  width: 100%;
  height: 300px;
}

/* 响应式 */
@media (max-width: 1024px) {
  .city-detail-page {
    padding: 0 16px 16px;
  }
  .indicator-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .chart-row {
    flex-direction: column;
  }
}
</style>
