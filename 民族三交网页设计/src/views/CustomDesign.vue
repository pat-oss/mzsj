<template>
  <div class="custom-page">
    <!-- 顶部导航 -->
    <div class="page-header">
      <div class="header-inner">
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>自定义设计</el-breadcrumb-item>
        </el-breadcrumb>
        <h1 class="page-title">
          <el-icon><Setting /></el-icon>
          自定义设计中心
        </h1>
      </div>
    </div>

    <div class="page-body">
      <!-- 左侧：文件导入 -->
      <div class="left-panel">
        <div class="section-card glass-card">
          <h2 class="section-title">
            <el-icon><Upload /></el-icon>
            导入人口普查表格
          </h2>
          <p class="section-desc">支持 .xlsx / .csv 格式，系统将自动解析并计算六大指标</p>

          <div class="year-selector">
            <span class="year-label">选择数据年份：</span>
            <el-radio-group v-model="selectedYear" size="small">
              <el-radio-button label="2005">2005年</el-radio-button>
              <el-radio-button label="2015">2015年</el-radio-button>
            </el-radio-group>
          </div>

          <el-upload
            class="upload-area"
            drag
            :auto-upload="false"
            :on-change="handleFileChange"
            accept=".xlsx,.csv"
            :show-file-list="true"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或 <em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                仅支持 .xlsx / .csv 文件
              </div>
            </template>
          </el-upload>

          <!-- 解析结果 -->
          <div v-if="parsedData" class="parsed-result">
            <h3>解析结果</h3>
            <el-table :data="parsedTableData" stripe border style="width: 100%">
              <el-table-column prop="indicator" label="指标名称" />
              <el-table-column prop="value" label="计算值" />
              <el-table-column prop="weight" label="权重" />
              <el-table-column prop="weighted" label="加权贡献" />
            </el-table>
            <div class="total-result">
              <span class="total-label">三交总指数：</span>
              <span class="total-value">{{ parsedTotalIndex }}</span>
            </div>
            <el-button type="primary" @click="applyParsedData" style="margin-top: 12px;">
              应用到预测面板
            </el-button>
          </div>
        </div>

        <!-- 手动输入 -->
        <div class="section-card glass-card">
          <h2 class="section-title">
            <el-icon><Edit /></el-icon>
            手动输入指标值
          </h2>
          <div class="manual-inputs">
            <div v-for="ind in indicatorNames" :key="ind" class="input-row">
              <label class="input-label">{{ ind }}</label>
              <el-input-number
                v-model="manualInputs[ind]"
                :min="0"
                :max="1"
                :step="0.01"
                :precision="4"
                size="small"
                controls-position="right"
              />
            </div>
          </div>
          <el-button type="primary" @click="applyManualData" style="margin-top: 12px; width: 100%;">
            计算并应用到预测面板
          </el-button>
        </div>
      </div>

      <!-- 右侧：预测面板 -->
      <div class="right-panel">
        <div class="section-card glass-card prediction-panel">
          <h2 class="section-title">
            <el-icon><TrendCharts /></el-icon>
            手动调节预测
          </h2>
          <p class="section-desc">拖动滑块调节各指标预测值，实时查看总指数变化</p>

          <!-- 滑块组 -->
          <div v-for="ind in indicatorNames" :key="ind" class="slider-row">
            <div class="slider-header">
              <span class="slider-name" :style="{ color: indicatorColors[ind] }">{{ ind }}</span>
              <span class="slider-value">{{ currentIndicators[ind]?.toFixed(4) }}</span>
            </div>
            <el-slider
              v-model="currentIndicators[ind]"
              :min="0"
              :max="1"
              :step="0.0001"
              :format-tooltip="(val) => val.toFixed(4)"
              @input="onSliderChange"
            />
            <div class="slider-meta">
              <span>权重: {{ (ahpWeights[ind] * 100).toFixed(2) }}%</span>
              <span>加权贡献: {{ ((currentIndicators[ind] || 0) * ahpWeights[ind]).toFixed(4) }}</span>
            </div>
          </div>

          <!-- 预测结果对比 -->
          <div class="prediction-result glass-card">
            <h3>预测结果对比</h3>
            <div class="result-compare">
              <div class="result-item">
                <span class="result-label">原始总指数</span>
                <span class="result-val original">{{ originalIndex }}</span>
              </div>
              <div class="result-arrow">
                <el-icon><Right /></el-icon>
              </div>
              <div class="result-item">
                <span class="result-label">预测总指数</span>
                <span class="result-val predicted">{{ predictedIndex }}</span>
              </div>
              <div class="result-item">
                <span class="result-label">变化幅度</span>
                <span class="result-val" :class="indexDiff >= 0 ? 'positive' : 'negative'">
                  {{ indexDiff >= 0 ? '+' : '' }}{{ indexDiff }}
                </span>
              </div>
            </div>
          </div>

          <!-- 预测雷达图 -->
          <div ref="predictRadarRef" class="predict-radar"></div>

          <!-- 操作按钮 -->
          <div class="action-buttons">
            <el-button @click="resetPrediction">
              <el-icon><RefreshLeft /></el-icon>
              重置
            </el-button>
            <el-button type="success" @click="saveScenario">
              <el-icon><FolderAdd /></el-icon>
              保存预测场景
            </el-button>
            <el-button type="warning" @click="exportReport">
              <el-icon><Download /></el-icon>
              导出预测报告
            </el-button>
          </div>

          <!-- 已保存场景 -->
          <div v-if="savedScenarios.length > 0" class="scenarios-list">
            <h3>已保存的预测场景</h3>
            <div v-for="(scene, idx) in savedScenarios" :key="idx" class="scenario-item glass-card">
              <div class="scenario-header">
                <span class="scenario-name">{{ scene.name }}</span>
                <span class="scenario-index">{{ scene.totalIndex }}</span>
              </div>
              <div class="scenario-detail">
                <span>创建时间: {{ scene.time }}</span>
                <el-button size="small" type="primary" text @click="loadScenario(idx)">加载</el-button>
                <el-button size="small" type="danger" text @click="deleteScenario(idx)">删除</el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'
import {
  ahpWeights, indicatorColors, dimensions,
  calculateTotalIndex, calculateDimensionScore
} from '../data/index.js'

const indicatorNames = [
  '跨民族婚姻率', '居住空间融合度', '社会整合度',
  '社会互动频率', '身份认同', '语言与文化交流'
]

// ===== 文件导入相关 =====
const selectedYear = ref('2015')
const parsedData = ref(null)
const parsedTableData = computed(() => {
  if (!parsedData.value) return []
  return indicatorNames.map(ind => ({
    indicator: ind,
    value: parsedData.value[ind]?.toFixed(4) || '0',
    weight: (ahpWeights[ind] * 100).toFixed(2) + '%',
    weighted: ((parsedData.value[ind] || 0) * ahpWeights[ind]).toFixed(4)
  }))
})

const parsedTotalIndex = ref('0')
const parsedDimensionScores = ref({})

function handleFileChange(file) {
  const formData = new FormData()
  formData.append('file', file.raw)
  formData.append('year', selectedYear.value)

  fetch('http://localhost:5000/api/upload', {
    method: 'POST',
    body: formData
  })
    .then(response => response.json())
    .then(res => {
      if (res.success) {
        parsedData.value = res.data.indicators
        parsedTotalIndex.value = res.data.total_index?.toFixed(4) || '0'
        parsedDimensionScores.value = res.data.dimension_scores || {}
        ElMessage.success('文件解析成功！')
      } else {
        ElMessage.error('文件解析失败：' + res.message)
      }
    })
    .catch(err => {
      ElMessage.error('文件解析失败：' + err.message)
    })
}

function applyParsedData() {
  if (!parsedData.value) return
  for (const ind of indicatorNames) {
    currentIndicators[ind] = parsedData.value[ind] || 0
    originalIndicators[ind] = parsedData.value[ind] || 0
  }
  ElMessage.success('已应用到预测面板')
}

// ===== 手动输入 =====
const manualInputs = reactive({})
indicatorNames.forEach(ind => { manualInputs[ind] = 0 })

function applyManualData() {
  for (const ind of indicatorNames) {
    currentIndicators[ind] = manualInputs[ind] || 0
    originalIndicators[ind] = manualInputs[ind] || 0
  }
  ElMessage.success('已应用到预测面板')
}

// ===== 预测面板 =====
const currentIndicators = reactive({})
const originalIndicators = reactive({})
indicatorNames.forEach(ind => {
  currentIndicators[ind] = 0
  originalIndicators[ind] = 0
})

const predictedIndex = computed(() => calculateTotalIndex(currentIndicators).toFixed(4))
const originalIndex = computed(() => calculateTotalIndex(originalIndicators).toFixed(4))
const indexDiff = computed(() => {
  const diff = parseFloat(predictedIndex.value) - parseFloat(originalIndex.value)
  return (diff >= 0 ? '+' : '') + diff.toFixed(4)
})

const predictRadarRef = ref(null)
let predictRadar = null

function onSliderChange() {
  updatePredictRadar()
}

function initPredictRadar() {
  if (!predictRadarRef.value) return
  predictRadar = echarts.init(predictRadarRef.value)
  updatePredictRadar()
}

function updatePredictRadar() {
  if (!predictRadar) return
  const dimNames = Object.keys(dimensions)
  const originalScores = dimNames.map(d => calculateDimensionScore(originalIndicators, d))
  const predictedScores = dimNames.map(d => calculateDimensionScore(currentIndicators, d))

  predictRadar.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      backgroundColor: 'rgba(13, 71, 161, 0.9)',
      borderColor: '#42a5f5',
      textStyle: { color: '#fff' }
    },
    legend: {
      data: ['原始值', '预测值'],
      textStyle: { color: '#b0bec5' },
      bottom: 0
    },
    radar: {
      indicator: dimNames.map(d => ({ name: d, max: 1 })),
      shape: 'polygon',
      splitNumber: 5,
      axisName: { color: '#90caf9', fontSize: 13 },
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
          name: '原始值',
          value: originalScores,
          lineStyle: { color: '#42a5f5', width: 2, type: 'dashed' },
          areaStyle: { color: 'rgba(66, 165, 245, 0.1)' },
          itemStyle: { color: '#42a5f5' }
        },
        {
          name: '预测值',
          value: predictedScores,
          lineStyle: { color: '#ffa726', width: 2 },
          areaStyle: { color: 'rgba(255, 167, 38, 0.15)' },
          itemStyle: { color: '#ffa726' }
        }
      ]
    }]
  })
}

// ===== 场景管理 =====
const savedScenarios = ref([])

function saveScenario() {
  const scenario = {
    name: `场景 ${savedScenarios.value.length + 1}`,
    time: new Date().toLocaleString('zh-CN'),
    indicators: { ...currentIndicators },
    totalIndex: predictedIndex.value
  }
  savedScenarios.value.push(scenario)
  ElMessage.success('预测场景已保存')
}

function loadScenario(idx) {
  const scene = savedScenarios.value[idx]
  if (!scene) return
  for (const ind of indicatorNames) {
    currentIndicators[ind] = scene.indicators[ind] || 0
  }
  updatePredictRadar()
  ElMessage.success('已加载场景：' + scene.name)
}

function deleteScenario(idx) {
  savedScenarios.value.splice(idx, 1)
  ElMessage.info('场景已删除')
}

function resetPrediction() {
  for (const ind of indicatorNames) {
    currentIndicators[ind] = originalIndicators[ind] || 0
  }
  updatePredictRadar()
  ElMessage.info('已重置为原始值')
}

function exportReport() {
  // 生成报告文本
  let report = '=== 民族"三交"指数预测报告 ===\n'
  report += `生成时间：${new Date().toLocaleString('zh-CN')}\n\n`

  report += '--- 指标详情 ---\n'
  for (const ind of indicatorNames) {
    const orig = originalIndicators[ind]?.toFixed(4) || '0'
    const curr = currentIndicators[ind]?.toFixed(4) || '0'
    const diff = (curr - orig).toFixed(4)
    report += `${ind}：原始=${orig}，预测=${curr}，变化=${diff}\n`
  }

  report += `\n--- 总指数 ---\n`
  report += `原始总指数：${originalIndex.value}\n`
  report += `预测总指数：${predictedIndex.value}\n`
  report += `变化幅度：${indexDiff.value}\n`

  // 下载文件
  const blob = new Blob([report], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `三交指数预测报告_${new Date().toISOString().slice(0, 10)}.txt`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('报告已导出')
}

function handleResize() {
  predictRadar?.resize()
}

onMounted(() => {
  setTimeout(() => {
    initPredictRadar()
  }, 200)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  predictRadar?.dispose()
})
</script>

<style scoped>
.custom-page {
  min-height: 100vh;
}

/* 顶部 */
.page-header {
  background: rgba(0, 0, 0, 0.2);
  padding: 16px 40px;
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.header-inner {
  max-width: 1600px;
  margin: 0 auto;
}

.page-title {
  font-size: 24px;
  color: #e3f2fd;
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 主体 */
.page-body {
  display: flex;
  gap: 24px;
  padding: 24px 40px;
  max-width: 1600px;
  margin: 0 auto;
}

/* 左侧面板 */
.left-panel {
  width: 420px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 右侧面板 */
.right-panel {
  flex: 1;
}

/* 通用卡片 */
.section-card {
  padding: 24px;
}

.section-title {
  font-size: 18px;
  color: #90caf9;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-desc {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.4);
  margin-bottom: 16px;
}

/* 上传区域 */
.upload-area {
  width: 100%;
  margin-bottom: 16px;
}

.upload-area :deep(.el-upload-dragger) {
  padding: 30px;
}

.upload-area :deep(.el-upload) {
  width: 100%;
}

/* 年份选择器 */
.year-selector {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding: 12px 16px;
  background: rgba(64, 158, 255, 0.08);
  border-radius: 8px;
  border: 1px solid rgba(64, 158, 255, 0.2);
}

.year-label {
  font-size: 14px;
  color: #90caf9;
  font-weight: 500;
}

.year-selector :deep(.el-radio-button__inner) {
  background: rgba(13, 71, 161, 0.5);
  border-color: rgba(64, 158, 255, 0.3);
  color: #b0bec5;
}

.year-selector :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
  background-color: #409eff;
  border-color: #409eff;
  color: #fff;
}

/* 解析结果 */
.parsed-result h3 {
  color: #90caf9;
  font-size: 15px;
  margin-bottom: 10px;
}

.total-result {
  margin-top: 12px;
  padding: 12px;
  background: rgba(64, 158, 255, 0.1);
  border-radius: 8px;
  text-align: center;
}

.total-label {
  color: #90caf9;
  font-size: 14px;
}

.total-value {
  color: #42a5f5;
  font-size: 28px;
  font-weight: 800;
  margin-left: 8px;
}

/* 手动输入 */
.manual-inputs {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.input-label {
  font-size: 13px;
  color: #b0bec5;
  flex-shrink: 0;
}

.input-row :deep(.el-input-number) {
  width: 160px;
}

/* 预测面板 */
.prediction-panel {
  padding: 28px;
}

.slider-row {
  margin-bottom: 20px;
}

.slider-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.slider-name {
  font-size: 14px;
  font-weight: 600;
}

.slider-value {
  font-size: 16px;
  font-weight: 700;
  color: #e0e0e0;
  font-family: 'Courier New', monospace;
}

.slider-meta {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.3);
  margin-top: 2px;
}

/* 预测结果 */
.prediction-result {
  margin: 24px 0;
  padding: 20px;
  text-align: center;
}

.prediction-result h3 {
  color: #90caf9;
  margin-bottom: 16px;
}

.result-compare {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.result-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.result-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.result-val {
  font-size: 24px;
  font-weight: 800;
  color: #e0e0e0;
}

.result-val.original { color: #42a5f5; }
.result-val.predicted { color: #ffa726; }
.result-val.positive { color: #66bb6a; }
.result-val.negative { color: #ef5350; }

.result-arrow {
  color: rgba(255, 255, 255, 0.3);
  font-size: 20px;
}

/* 雷达图 */
.predict-radar {
  width: 100%;
  height: 320px;
  margin: 20px 0;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

/* 场景列表 */
.scenarios-list {
  margin-top: 24px;
}

.scenarios-list h3 {
  color: #90caf9;
  font-size: 15px;
  margin-bottom: 12px;
}

.scenario-item {
  padding: 12px 16px;
  margin-bottom: 10px;
}

.scenario-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.scenario-name {
  font-weight: 600;
  color: #e0e0e0;
}

.scenario-index {
  font-size: 18px;
  font-weight: 800;
  color: #ffa726;
}

.scenario-detail {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 6px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
}

/* 响应式 */
@media (max-width: 1024px) {
  .page-body {
    flex-direction: column;
    padding: 16px;
  }
  .left-panel {
    width: 100%;
  }
}
</style>
