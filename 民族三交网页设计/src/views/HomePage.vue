<template>
  <div class="home-page">
    <!-- 顶部标题栏 -->
    <header class="header">
      <div class="header-content">
        <div class="title-group">
          <h1 class="main-title">首都民族"三交"指数构建与示范效应研究</h1>
          <p class="sub-title">Capital Ethnic "Three Interactions" Index Construction & Demonstration Effect Research</p>
        </div>
        <el-button type="primary" size="large" @click="goCustom" class="custom-btn">
          <el-icon><Setting /></el-icon>
          自定义设计
        </el-button>
      </div>
    </header>

    <!-- 主体区域 -->
    <div class="main-content">
      <!-- 地图区域 -->
      <div class="map-container glass-card">
        <div ref="mapRef" class="map-chart"></div>
        <!-- 城市点击提示 -->
        <div class="map-hint">
          <el-icon><Location /></el-icon>
          点击城市标记查看详情
        </div>
      </div>

      <!-- 右侧浮动卡片 -->
      <div class="side-panel">
        <div class="panel-title">
          <el-icon><DataAnalysis /></el-icon>
          三城市综合指数概览
        </div>

        <div
          v-for="(info, name) in citySummary"
          :key="name"
          class="city-summary-card glass-card"
          @click="goCity(name)"
        >
          <div class="city-header">
            <span class="city-name">{{ name }}</span>
            <el-tag :type="getTagType(info.change)" size="small">
              {{ info.change > 0 ? '+' : '' }}{{ info.change.toFixed(2) }}%
            </el-tag>
          </div>
          <div class="city-index-row">
            <div class="index-item">
              <span class="label">2005年</span>
              <span class="value">{{ info.index2005 }}</span>
            </div>
            <el-icon class="arrow-icon"><Right /></el-icon>
            <div class="index-item">
              <span class="label">2015年</span>
              <span class="value highlight">{{ info.index2015 }}</span>
            </div>
          </div>
          <div class="city-bar">
            <div class="bar-fill" :style="{ width: info.index2015 * 100 + '%' }"></div>
          </div>
        </div>

        <!-- AHP权重展示 -->
        <div class="weight-card glass-card">
          <div class="panel-title-sm">AHP指标权重</div>
          <div v-for="(weight, name) in ahpWeights" :key="name" class="weight-row">
            <span class="weight-name">{{ name }}</span>
            <div class="weight-bar-bg">
              <div
                class="weight-bar-fill"
                :style="{ width: weight * 500 + '%', background: indicatorColors[name] }"
              ></div>
            </div>
            <span class="weight-val">{{ (weight * 100).toFixed(2) }}%</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部信息 -->
    <footer class="footer">
      <p>数据来源：第六次全国人口普查 | 指标体系：AHP层次分析法</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { cityData, ahpWeights, indicatorColors } from '../data/index.js'

const router = useRouter()
const mapRef = ref(null)
let chartInstance = null

// 城市概览数据
const citySummary = computed(() => {
  const result = {}
  for (const [name, data] of Object.entries(cityData)) {
    const i2005 = data.years[2005]['三交总指数']
    const i2015 = data.years[2015]['三交总指数']
    result[name] = {
      index2005: i2005,
      index2015: i2015,
      change: ((i2015 - i2005) / i2005) * 100
    }
  }
  return result
})

function getTagType(change) {
  if (change > 5) return 'success'
  if (change > 0) return 'warning'
  return 'danger'
}

function goCity(name) {
  router.push(`/city/${name}`)
}

function goCustom() {
  router.push('/custom')
}

// 初始化地图
async function initMap() {
  if (!mapRef.value) return

  chartInstance = echarts.init(mapRef.value)

  try {
    // 加载中国地图GeoJSON
    const response = await fetch('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json')
    const chinaJson = await response.json()
    echarts.registerMap('china', chinaJson)
  } catch (e) {
    console.warn('地图数据加载失败，使用备用方案', e)
    // 使用内置简化地图
    return
  }

  // 城市散点数据
  const scatterData = Object.entries(cityData).map(([name, data]) => ({
    name,
    value: [...data.coords, data.years[2015]['三交总指数']],
    coords: data.coords
  }))

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(13, 71, 161, 0.9)',
      borderColor: '#42a5f5',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 14 },
      formatter: (params) => {
        if (params.seriesType === 'scatter') {
          return `<strong>${params.name}</strong><br/>2015年三交总指数：${params.value[2]}`
        }
        return params.name
      }
    },
    geo: {
      map: 'china',
      roam: true,
      zoom: 1.2,
      center: [104.5, 36],
      label: { show: false },
      itemStyle: {
        areaColor: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(30, 60, 120, 0.6)' },
            { offset: 1, color: 'rgba(15, 30, 70, 0.8)' }
          ]
        },
        borderColor: 'rgba(64, 158, 255, 0.3)',
        borderWidth: 1,
        shadowColor: 'rgba(0, 0, 0, 0.5)',
        shadowBlur: 10
      },
      emphasis: {
        itemStyle: {
          areaColor: 'rgba(64, 158, 255, 0.3)',
          borderColor: '#42a5f5',
          borderWidth: 2
        },
        label: { show: false }
      }
    },
    series: [
      {
        name: '城市标记',
        type: 'effectScatter',
        coordinateSystem: 'geo',
        data: scatterData,
        symbolSize: (val) => Math.max(val[2] * 80, 16),
        showEffectOn: 'render',
        rippleEffect: {
          brushType: 'stroke',
          scale: 4,
          period: 4
        },
        label: {
          show: true,
          position: 'right',
          formatter: '{b}',
          color: '#e0e0e0',
          fontSize: 14,
          fontWeight: 'bold',
          textShadowColor: '#000',
          textShadowBlur: 4
        },
        itemStyle: {
          color: (params) => {
            const colors = { '北京': '#ef5350', '上海': '#ffa726', '成都': '#66bb6a' }
            return colors[params.name] || '#42a5f5'
          },
          shadowBlur: 10,
          shadowColor: 'rgba(255,255,255,0.3)'
        }
      }
    ]
  }

  chartInstance.setOption(option)

  // 点击事件
  chartInstance.on('click', (params) => {
    if (params.name && cityData[params.name]) {
      goCity(params.name)
    }
  })
}

// 窗口大小变化时重绘
function handleResize() {
  chartInstance?.resize()
}

onMounted(() => {
  initMap()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* ===== 头部 ===== */
.header {
  padding: 20px 40px;
  background: rgba(0, 0, 0, 0.2);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.header-content {
  max-width: 1600px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.main-title {
  font-size: 28px;
  font-weight: 700;
  background: linear-gradient(90deg, #e3f2fd, #90caf9, #42a5f5);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 2px;
}

.sub-title {
  font-size: 12px;
  color: rgba(144, 202, 249, 0.6);
  margin-top: 4px;
  letter-spacing: 1px;
}

.custom-btn {
  padding: 12px 28px !important;
  font-size: 16px !important;
  border-radius: 12px !important;
  background: linear-gradient(135deg, #1565c0, #0d47a1) !important;
  box-shadow: 0 4px 20px rgba(21, 101, 192, 0.4) !important;
  transition: all 0.3s ease !important;
}

.custom-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 25px rgba(21, 101, 192, 0.6) !important;
}

/* ===== 主体 ===== */
.main-content {
  flex: 1;
  display: flex;
  gap: 24px;
  padding: 24px 40px;
  max-width: 1600px;
  margin: 0 auto;
  width: 100%;
}

.map-container {
  flex: 1;
  position: relative;
  min-height: 600px;
  padding: 16px;
}

.map-chart {
  width: 100%;
  height: 100%;
  min-height: 560px;
}

.map-hint {
  position: absolute;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%);
  color: rgba(144, 202, 249, 0.7);
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 6px;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

/* ===== 右侧面板 ===== */
.side-panel {
  width: 340px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel-title {
  font-size: 18px;
  font-weight: 600;
  color: #90caf9;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
}

.panel-title-sm {
  font-size: 14px;
  font-weight: 600;
  color: #90caf9;
  margin-bottom: 12px;
}

/* 城市概览卡片 */
.city-summary-card {
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.city-summary-card:hover {
  transform: translateX(-4px);
  border-color: rgba(64, 158, 255, 0.4);
  box-shadow: 0 4px 20px rgba(64, 158, 255, 0.15);
}

.city-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.city-name {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
}

.city-index-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.index-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.index-item .label {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.5);
}

.index-item .value {
  font-size: 20px;
  font-weight: 700;
  color: #e0e0e0;
}

.index-item .value.highlight {
  color: #42a5f5;
}

.arrow-icon {
  color: rgba(255, 255, 255, 0.3);
  font-size: 16px;
}

.city-bar {
  height: 4px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 2px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #1565c0, #42a5f5);
  border-radius: 2px;
  transition: width 1s ease;
}

/* 权重卡片 */
.weight-card {
  padding: 16px;
}

.weight-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.weight-name {
  font-size: 12px;
  color: #b0bec5;
  width: 90px;
  flex-shrink: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.weight-bar-bg {
  flex: 1;
  height: 6px;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 3px;
  overflow: hidden;
}

.weight-bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.8s ease;
}

.weight-val {
  font-size: 11px;
  color: #78909c;
  width: 42px;
  text-align: right;
  flex-shrink: 0;
}

/* ===== 底部 ===== */
.footer {
  text-align: center;
  padding: 16px;
  color: rgba(255, 255, 255, 0.3);
  font-size: 12px;
}

/* ===== 响应式 ===== */
@media (max-width: 1024px) {
  .main-content {
    flex-direction: column;
    padding: 16px;
  }
  .side-panel {
    width: 100%;
  }
  .header-content {
    flex-direction: column;
    gap: 12px;
    text-align: center;
  }
  .main-title {
    font-size: 22px;
  }
}
</style>
