<template>
  <div class="ai-report-page">
    <!-- 头部 -->
    <div class="page-header">
      <div class="header-left">
        <div class="ai-avatar">
          <div class="avatar-ring"></div>
          <span class="avatar-icon">🤖</span>
        </div>
        <div class="header-info">
          <h1 class="page-title">AI 智能业务洞察</h1>
          <p class="page-subtitle">基于 DeepSeek 大模型的自动化数据分析报告</p>
        </div>
      </div>
      <div class="header-right">
        <div class="report-meta">
          <div class="meta-item">
            <span class="meta-label">报告日期</span>
            <span class="meta-value">{{ reportDate }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">生成时间</span>
            <span class="meta-value">{{ generateTime }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">数据周期</span>
            <span class="meta-value">30天</span>
          </div>
        </div>
        <button class="refresh-btn" @click="refreshReport" :disabled="loading">
          <span class="btn-icon" :class="{ spinning: loading }">↻</span>
          {{ loading ? '生成中...' : '重新生成' }}
        </button>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="content-area">
      <!-- 左侧：AI报告 -->
      <div class="report-panel">
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title">
              <span class="title-icon pulse">⚡</span>
              智能分析报告
            </span>
            <div class="card-actions">
              <button class="action-btn" @click="copyReport">📋 复制</button>
              <button class="action-btn" @click="downloadReport">⬇️ 导出</button>
            </div>
          </div>
          <div class="card-body">
            <div class="report-content" v-if="!loading && reportContent">
              <div class="markdown-body" v-html="renderedReport"></div>
            </div>
            <div class="loading-state" v-else-if="loading">
              <div class="loading-animation">
                <div class="loading-ring"></div>
                <div class="loading-text">AI正在分析数据...</div>
              </div>
              <div class="loading-tips">
                <p>正在处理以下维度：</p>
                <ul>
                  <li :class="{ done: loadingStep > 0 }">📊 核心业务指标</li>
                  <li :class="{ done: loadingStep > 1 }">👥 用户价值分析 (RFM)</li>
                  <li :class="{ done: loadingStep > 2 }">🔄 转化漏斗分析</li>
                  <li :class="{ done: loadingStep > 3 }">🎯 用户聚类分析</li>
                  <li :class="{ done: loadingStep > 4 }">💡 业务优化建议</li>
                </ul>
              </div>
            </div>
            <div class="error-state" v-else>
              <div class="error-icon">⚠️</div>
              <div class="error-text">报告加载失败，请点击"重新生成"按钮</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：数据摘要 -->
      <div class="summary-panel">
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title">
              <span class="title-icon">📈</span>
              数据摘要
            </span>
          </div>
          <div class="card-body">
            <div class="summary-section">
              <div class="section-title">核心指标</div>
              <div class="summary-grid">
                <div class="summary-item">
                  <div class="item-icon">💰</div>
                  <div class="item-info">
                    <div class="item-value">{{ formatNumber(dataSummary.gmv) }}</div>
                    <div class="item-label">总GMV</div>
                  </div>
                </div>
                <div class="summary-item">
                  <div class="item-icon">👥</div>
                  <div class="item-info">
                    <div class="item-value">{{ dataSummary.paid_users }}</div>
                    <div class="item-label">付费用户</div>
                  </div>
                </div>
                <div class="summary-item">
                  <div class="item-icon">📦</div>
                  <div class="item-info">
                    <div class="item-value">{{ dataSummary.order_count }}</div>
                    <div class="item-label">订单数</div>
                  </div>
                </div>
                <div class="summary-item">
                  <div class="item-icon">💵</div>
                  <div class="item-info">
                    <div class="item-value">{{ formatNumber(dataSummary.avg_order_amount) }}</div>
                    <div class="item-label">平均客单价</div>
                  </div>
                </div>
              </div>
            </div>

            <div class="summary-divider"></div>

            <div class="summary-section">
              <div class="section-title">RFM用户分布</div>
              <div class="rfm-list">
                <div class="rfm-item" v-for="item in dataSummary.rfm_stats" :key="item.rfm_group">
                  <div class="rfm-name">{{ item.rfm_group }}</div>
                  <div class="rfm-bar">
                    <div class="rfm-fill" :style="{ width: getRfmPercent(item.user_count) + '%' }"></div>
                  </div>
                  <div class="rfm-count">{{ item.user_count }}人</div>
                </div>
              </div>
            </div>

            <div class="summary-divider"></div>

            <div class="summary-section">
              <div class="section-title">转化漏斗</div>
              <div class="funnel-list">
                <div class="funnel-item" v-for="(item, index) in dataSummary.funnel_stats" :key="item.step_name">
                  <div class="funnel-step">{{ index + 1 }}</div>
                  <div class="funnel-info">
                    <div class="funnel-name">{{ item.step_name }}</div>
                    <div class="funnel-rate">{{ item.conversion_rate }}%</div>
                  </div>
                  <div class="funnel-count">{{ item.uv_count }}</div>
                </div>
              </div>
            </div>

            <div class="summary-divider"></div>

            <div class="summary-section">
              <div class="section-title">技术栈</div>
              <div class="tech-tags">
                <span class="tech-tag">Hadoop</span>
                <span class="tech-tag">Spark</span>
                <span class="tech-tag">Hive</span>
                <span class="tech-tag">K-Means</span>
                <span class="tech-tag">RFM模型</span>
                <span class="tech-tag">DeepSeek</span>
              </div>
            </div>
          </div>
        </div>

        <!-- AI能力说明 -->
        <div class="cyber-card ai-capabilities">
          <div class="card-header">
            <span class="card-title">
              <span class="title-icon">🧠</span>
              AI能力说明
            </span>
          </div>
          <div class="card-body">
            <div class="capability-item">
              <div class="cap-icon">📊</div>
              <div class="cap-info">
                <div class="cap-title">数据解读</div>
                <div class="cap-desc">自动识别数据中的关键指标变化和异常值</div>
              </div>
            </div>
            <div class="capability-item">
              <div class="cap-icon">🔍</div>
              <div class="cap-info">
                <div class="cap-title">洞察发现</div>
                <div class="cap-desc">基于机器学习模型发现用户行为模式</div>
              </div>
            </div>
            <div class="capability-item">
              <div class="cap-icon">💡</div>
              <div class="cap-info">
                <div class="cap-title">智能建议</div>
                <div class="cap-desc">根据数据分析结果生成可执行的业务建议</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import axios from 'axios'
import { marked } from 'marked'

const reportDate = ref('2025-11-30')
const generateTime = ref('')
const loading = ref(false)
const loadingStep = ref(0)
const reportContent = ref('')

const dataSummary = reactive({
  gmv: 0,
  paid_users: 0,
  order_count: 0,
  avg_order_amount: 0,
  rfm_stats: [],
  funnel_stats: [],
  clustering_stats: []
})

const renderedReport = computed(() => {
  if (!reportContent.value) return ''
  return marked.parse(reportContent.value)
})

const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  return num.toLocaleString()
}

const getRfmPercent = (count) => {
  const total = dataSummary.rfm_stats.reduce((a, b) => a + (b.user_count || 0), 0)
  return total > 0 ? (count / total * 100) : 0
}

const loadReport = async () => {
  const t = Date.now()
  
  try {
    // 加载AI报告
    const resReport = await axios.get(`/data/ai_report.md?t=${t}`)
    reportContent.value = resReport.data
    generateTime.value = new Date().toLocaleString('zh-CN')
  } catch (error) {
    console.warn('AI报告加载失败:', error)
    // 生成默认报告
    reportContent.value = generateDefaultReport()
  }

  // 加载数据摘要
  try {
    const resSummary = await axios.get(`/data/data_summary.json?t=${t}`)
    Object.assign(dataSummary, resSummary.data)
  } catch (e) {
    // 从CSV加载
    await loadFromCsv()
  }
}

const loadFromCsv = async () => {
  const t = Date.now()
  
  try {
    // RFM
    const resRfm = await axios.get(`/data/rfm.csv?t=${t}`)
    const rfmRows = resRfm.data.trim().split('\n').slice(1)
    dataSummary.rfm_stats = rfmRows.map(row => {
      const cols = row.split(',')
      return { rfm_group: cols[0], user_count: parseInt(cols[1]) || 0 }
    }).filter(d => d.rfm_group)

    dataSummary.paid_users = dataSummary.rfm_stats.reduce((a, b) => a + b.user_count, 0)

    // 漏斗
    const resFunnel = await axios.get(`/data/funnel.csv?t=${t}`)
    const funnelRows = resFunnel.data.trim().split('\n').slice(1)
    dataSummary.funnel_stats = funnelRows.map(row => {
      const cols = row.split(',')
      return { 
        step_name: cols[0], 
        uv_count: parseInt(cols[1]) || 0,
        conversion_rate: parseFloat(cols[2]) || 0
      }
    }).filter(d => d.step_name)

    // 趋势（计算GMV）
    const resTrend = await axios.get(`/data/trend.csv?t=${t}`)
    const trendRows = resTrend.data.trim().split('\n').slice(1)
    let totalGmv = 0, totalOrders = 0
    trendRows.forEach(row => {
      const cols = row.split(',')
      totalGmv += parseFloat(cols[1]) || 0
      totalOrders += parseInt(cols[2]) || 0
    })
    dataSummary.gmv = totalGmv
    dataSummary.order_count = totalOrders
    dataSummary.avg_order_amount = totalOrders > 0 ? totalGmv / totalOrders : 0

  } catch (error) {
    console.warn('CSV数据加载失败:', error)
  }
}

const generateDefaultReport = () => {
  return `# 电商数据分析报告

**生成时间**: ${new Date().toLocaleString('zh-CN')}

---

## 一、核心指标概览

本报告基于过去30天的电商运营数据生成，核心业务指标表现如下：

- **总交易额(GMV)**: 正在计算中...
- **付费用户数**: 正在统计中...
- **订单总数**: 正在统计中...

---

## 二、用户价值分析 (RFM模型)

基于RFM模型对用户进行价值分层，帮助识别高价值客户群体。

**分析维度**:
- **R (Recency)**: 最近一次消费时间
- **F (Frequency)**: 消费频率
- **M (Monetary)**: 消费金额

---

## 三、用户行为洞察 (转化漏斗)

分析用户从访问到支付的完整转化路径，识别关键流失节点。

**优化建议**:
1. 优化商品详情页加载速度
2. 简化下单流程
3. 提供多种支付方式

---

## 四、业务优化建议

1. **提升转化率**: 优化购物车体验，减少用户流失
2. **用户激活**: 针对沉睡用户推出唤醒活动
3. **精准营销**: 基于用户分群进行个性化推荐

---

*本报告由轻量化数仓系统自动生成，结合AI大模型提供业务洞察*
`
}

const refreshReport = async () => {
  loading.value = true
  loadingStep.value = 0

  // 模拟加载步骤
  const steps = [1, 2, 3, 4, 5]
  for (const step of steps) {
    await new Promise(r => setTimeout(r, 800))
    loadingStep.value = step
  }

  await loadReport()
  loading.value = false
}

const copyReport = async () => {
  try {
    await navigator.clipboard.writeText(reportContent.value)
    alert('报告已复制到剪贴板')
  } catch (e) {
    console.error('复制失败:', e)
  }
}

const downloadReport = () => {
  const blob = new Blob([reportContent.value], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `AI业务报告_${reportDate.value}.md`
  a.click()
  URL.revokeObjectURL(url)
}

onMounted(() => {
  generateTime.value = new Date().toLocaleString('zh-CN')
  loadReport()
})
</script>

<style scoped>
.ai-report-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow: hidden;
}

/* 头部 */
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  background: linear-gradient(135deg, rgba(96, 165, 250, 0.1), rgba(96, 165, 250, 0.1));
  border: 1px solid var(--border);
  border-radius: 12px;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.ai-avatar {
  position: relative;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 2px solid var(--accent);
  border-radius: 50%;
  animation: ringPulse 2s ease-in-out infinite;
}

@keyframes ringPulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.5; }
}

.avatar-icon {
  font-size: 32px;
  z-index: 1;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 13px;
  color: var(--text-dim);
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 30px;
}

.report-meta {
  display: flex;
  gap: 24px;
}

.meta-item {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.meta-label {
  font-size: 10px;
  color: var(--text-dim);
  margin-bottom: 4px;
}

.meta-value {
  font-family: 'Orbitron', monospace;
  font-size: 13px;
  color: var(--accent);
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: linear-gradient(135deg, var(--accent), var(--accent));
  border: none;
  border-radius: 8px;
  color: #000;
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.refresh-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(96, 165, 250, 0.4);
}

.refresh-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-icon {
  font-size: 16px;
  transition: transform 0.3s;
}

.btn-icon.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 主内容 */
.content-area {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
}

.report-panel {
  flex: 2;
  display: flex;
}

.summary-panel {
  width: 380px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.cyber-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}

.cyber-card.ai-capabilities {
  flex: none;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: rgba(96, 165, 250, 0.05);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: var(--accent);
}

.title-icon {
  font-size: 14px;
}

.title-icon.pulse {
  animation: iconPulse 1.5s ease-in-out infinite;
}

@keyframes iconPulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.card-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 4px;
  color: var(--text-dim);
  font-size: 11px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn:hover {
  background: rgba(96, 165, 250, 0.1);
  border-color: var(--accent);
  color: var(--accent);
}

.card-body {
  flex: 1;
  padding: 16px;
  overflow: auto;
  min-height: 0;
}

/* 报告内容 */
.report-content {
  height: 100%;
  overflow-y: auto;
}

.markdown-body {
  color: var(--text-primary);
  line-height: 1.8;
  font-size: 14px;
}

.markdown-body :deep(h1) {
  font-size: 22px;
  color: var(--accent);
  border-bottom: 2px solid var(--border);
  padding-bottom: 10px;
  margin-bottom: 20px;
}

.markdown-body :deep(h2) {
  font-size: 18px;
  color: var(--accent);
  margin-top: 24px;
  margin-bottom: 12px;
}

.markdown-body :deep(h3) {
  font-size: 16px;
  color: var(--accent);
  margin-top: 16px;
}

.markdown-body :deep(strong) {
  color: var(--accent);
}

.markdown-body :deep(hr) {
  border: none;
  border-top: 1px solid var(--border);
  margin: 20px 0;
}

.markdown-body :deep(ul), .markdown-body :deep(ol) {
  padding-left: 24px;
}

.markdown-body :deep(li) {
  margin: 8px 0;
}

/* 加载状态 */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 30px;
}

.loading-animation {
  text-align: center;
}

.loading-ring {
  width: 60px;
  height: 60px;
  border: 3px solid var(--border);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

.loading-text {
  font-size: 16px;
  color: var(--accent);
}

.loading-tips {
  text-align: left;
  color: var(--text-dim);
  font-size: 13px;
}

.loading-tips ul {
  list-style: none;
  padding: 0;
  margin-top: 12px;
}

.loading-tips li {
  padding: 8px 0;
  transition: all 0.3s;
}

.loading-tips li.done {
  color: var(--accent);
}

/* 错误状态 */
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-dim);
}

.error-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

/* 数据摘要 */
.summary-section {
  margin-bottom: 16px;
}

.section-title {
  font-size: 12px;
  color: var(--accent);
  font-weight: 600;
  margin-bottom: 12px;
}

.summary-divider {
  height: 1px;
  background: var(--border);
  margin: 16px 0;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 8px;
}

.item-icon {
  font-size: 24px;
}

.item-value {
  font-family: 'Orbitron', monospace;
  font-size: 16px;
  color: var(--accent);
}

.item-label {
  font-size: 10px;
  color: var(--text-dim);
}

/* RFM列表 */
.rfm-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rfm-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.rfm-name {
  width: 100px;
  font-size: 11px;
  color: #ccc;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.rfm-bar {
  flex: 1;
  height: 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
  overflow: hidden;
}

.rfm-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--accent), var(--accent));
  border-radius: 3px;
}

.rfm-count {
  width: 50px;
  text-align: right;
  font-size: 11px;
  color: var(--accent);
  font-family: 'Orbitron', monospace;
}

/* 漏斗列表 */
.funnel-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.funnel-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 6px;
}

.funnel-step {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  color: #000;
  font-size: 12px;
  font-weight: 600;
  border-radius: 50%;
}

.funnel-info {
  flex: 1;
}

.funnel-name {
  font-size: 11px;
  color: #fff;
}

.funnel-rate {
  font-size: 10px;
  color: var(--accent);
}

.funnel-count {
  font-size: 12px;
  color: var(--accent);
  font-family: 'Orbitron', monospace;
}

/* 技术标签 */
.tech-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tech-tag {
  padding: 4px 10px;
  background: rgba(96, 165, 250, 0.1);
  border: 1px solid var(--border);
  border-radius: 4px;
  font-size: 11px;
  color: var(--accent);
}

/* AI能力 */
.capability-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  margin-bottom: 8px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 8px;
}

.cap-icon {
  font-size: 24px;
}

.cap-title {
  font-size: 13px;
  color: #fff;
  font-weight: 600;
  margin-bottom: 4px;
}

.cap-desc {
  font-size: 11px;
  color: var(--text-dim);
}
</style>




