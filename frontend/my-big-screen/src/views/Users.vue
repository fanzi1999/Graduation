<template>
  <div class="users-page">
    <!-- 顶部统计卡片 -->
    <div class="stats-row">
      <div class="stat-card highlight">
        <div class="stat-icon">👥</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalUsers }}</div>
          <div class="stat-label">总用户数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">💎</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.vipUsers }}</div>
          <div class="stat-label">高价值用户</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🔥</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.activeUsers }}</div>
          <div class="stat-label">活跃用户</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">⚠️</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.churnRisk }}</div>
          <div class="stat-label">流失风险</div>
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="content-grid">
      <!-- 左侧：RFM分析 -->
      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title"><span class="icon">◈</span> RFM用户价值分析</span>
          <div class="rfm-legend">
            <span class="legend-item"><span class="dot r"></span>R-最近消费</span>
            <span class="legend-item"><span class="dot f"></span>F-消费频率</span>
            <span class="legend-item"><span class="dot m"></span>M-消费金额</span>
          </div>
        </div>
        <div class="card-body">
          <div ref="rfmDetailChart" class="chart-container tall"></div>
          <div class="rfm-description">
            <div class="rfm-item" v-for="item in rfmData" :key="item.name" @click="selectRfmGroup(item)">
              <div class="rfm-color" :style="{ background: item.color }"></div>
              <div class="rfm-info">
                <div class="rfm-name">{{ item.name }}</div>
              </div>
              <div class="rfm-bar-wrapper">
                <div class="rfm-bar">
                  <div class="rfm-bar-fill" :style="{ width: item.percent + '%', background: item.color }"></div>
                </div>
                <div class="rfm-count">{{ item.value }} 人 ({{ item.percent }}%)</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 中间：K-Means聚类 -->
      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title"><span class="icon">⬡</span> K-Means智能用户聚类</span>
          <span class="badge ml">机器学习</span>
        </div>
        <div class="card-body">
          <div ref="clusterChart" class="chart-container"></div>
          <div class="cluster-insights">
            <div class="insight-title">聚类洞察</div>
            <div class="insight-item" v-for="(cluster, index) in clusterData" :key="index">
              <div class="cluster-dot" :style="{ background: cluster.color }"></div>
              <div class="cluster-info">
                <div class="cluster-name">{{ cluster.name }}</div>
                <div class="cluster-desc">{{ cluster.description }}</div>
              </div>
              <div class="cluster-count">{{ cluster.value }}人</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：用户行为漏斗 -->
      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title"><span class="icon">▼</span> 用户转化漏斗</span>
        </div>
        <div class="card-body">
          <div ref="funnelChart" class="chart-container"></div>
          <div class="funnel-stats">
            <div class="funnel-stat-item" v-for="(step, index) in funnelData" :key="index">
              <div class="step-name">{{ step.name }}</div>
              <div class="step-value">{{ step.value }}人</div>
              <div class="step-rate" v-if="index > 0">
                转化率: {{ step.rate }}%
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部：用户列表 -->
    <div class="users-list-section">
      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title"><span class="icon">📋</span> 用户明细 ({{ selectedGroup || '全部' }})</span>
          <div class="filter-group">
            <select v-model="selectedGroup" class="filter-select">
              <option value="">全部用户</option>
              <option v-for="item in rfmData" :key="item.name" :value="item.name">{{ item.name }}</option>
            </select>
          </div>
        </div>
        <div class="card-body no-padding">
          <div class="user-table">
            <div class="table-header">
              <div class="col user-id">用户ID</div>
              <div class="col nickname">昵称</div>
              <div class="col rfm-group">RFM分组</div>
              <div class="col recency">最近消费</div>
              <div class="col frequency">消费频次</div>
              <div class="col monetary">消费金额</div>
              <div class="col cluster">聚类标签</div>
            </div>
            <div class="table-body">
              <div class="table-row" v-for="user in filteredUsers" :key="user.id">
                <div class="col user-id">{{ user.id }}</div>
                <div class="col nickname">
                  <span class="user-avatar" :style="{ background: user.avatarColor }">{{ user.nickname.charAt(0) }}</span>
                  {{ user.nickname }}
                </div>
                <div class="col rfm-group">
                  <span class="rfm-tag" :style="{ background: user.rfmColor }">{{ user.rfmGroup }}</span>
                </div>
                <div class="col recency">{{ user.recency }}天前</div>
                <div class="col frequency">{{ user.frequency }}次</div>
                <div class="col monetary">￥{{ user.monetary.toLocaleString() }}</div>
                <div class="col cluster">
                  <span class="cluster-tag" :style="{ borderColor: user.clusterColor }">{{ user.cluster }}</span>
                </div>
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
import * as echarts from 'echarts'
import axios from 'axios'

const stats = reactive({
  totalUsers: 0,
  vipUsers: 0,
  activeUsers: 0,
  churnRisk: 0
})

const rfmData = ref([])
const clusterData = ref([])
const funnelData = ref([])
const users = ref([])
const selectedGroup = ref('')

const rfmDetailChart = ref(null)
const clusterChart = ref(null)
const funnelChart = ref(null)

let myRfmDetail, myCluster, myFunnel

const filteredUsers = computed(() => {
  if (!selectedGroup.value) return users.value
  return users.value.filter(u => u.rfmGroup === selectedGroup.value)
})

const selectRfmGroup = (item) => {
  selectedGroup.value = selectedGroup.value === item.name ? '' : item.name
}

const loadData = async () => {
  const t = Date.now()

  try {
    // RFM数据
    const resRfm = await axios.get(`/data/rfm.csv?t=${t}`)
    const rfmRows = resRfm.data.trim().split('\n').slice(1)
    const colors = ['#60a5fa', '#60a5fa', '#ffff00', '#60a5fa', '#ff6b00', '#9966ff']
    let total = 0

    rfmData.value = rfmRows.map((row, i) => {
      const cols = row.split(',')
      const value = parseInt(cols[1]) || 0
      total += value
      return { name: cols[0], value, color: colors[i % colors.length] }
    }).filter(d => d.name)

    rfmData.value.forEach(d => {
      d.percent = total > 0 ? ((d.value / total) * 100).toFixed(1) : 0
    })

    // 统计
    stats.totalUsers = total
    stats.vipUsers = rfmData.value.find(d => d.name.includes('重要价值'))?.value || 0
    stats.activeUsers = rfmData.value.find(d => d.name.includes('活跃') || d.name.includes('价值'))?.value || Math.floor(total * 0.3)
    stats.churnRisk = rfmData.value.find(d => d.name.includes('流失') || d.name.includes('挽留'))?.value || Math.floor(total * 0.15)

    // RFM详细图
    if (myRfmDetail) {
      myRfmDetail.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
        series: [{
          type: 'pie',
          radius: ['30%', '60%'],
          center: ['50%', '50%'],
          roseType: 'area',
          itemStyle: { borderRadius: 8, borderColor: '#0a0e17', borderWidth: 3 },
          label: { show: false },
          data: rfmData.value.map(d => ({
            name: d.name, value: d.value, itemStyle: { color: d.color }
          }))
        }]
      })
    }

    // 聚类数据
    try {
      const resCluster = await axios.get(`/data/clustering.csv?t=${t}`)
      const clusterRows = resCluster.data.trim().split('\n').slice(1)
      const clusterColors = ['#60a5fa', '#60a5fa', '#60a5fa', '#ffff00']
      const descriptions = [
        '高频高消费，品牌忠诚',
        '偶尔购买，价格敏感',
        '新用户群体，需要培养',
        '沉睡用户，需要激活'
      ]

      clusterData.value = clusterRows.map((row, i) => {
        const cols = row.split(',')
        return {
          name: cols[0] || `聚类${i + 1}`,
          value: parseInt(cols[1]) || 0,
          color: clusterColors[i % clusterColors.length],
          description: descriptions[i % descriptions.length]
        }
      }).filter(d => d.value > 0)

      if (myCluster && clusterData.value.length > 0) {
        // 散点图模拟聚类效果
        const seriesData = clusterData.value.map((c, idx) => {
          const points = []
          for (let i = 0; i < c.value; i++) {
            points.push([
              Math.random() * 30 + idx * 25,
              Math.random() * 30 + (idx % 2) * 20,
              1
            ])
          }
          return {
            name: c.name,
            type: 'scatter',
            symbolSize: 8,
            data: points.slice(0, 50), // 限制点数
            itemStyle: { color: c.color, opacity: 0.7 }
          }
        })

        myCluster.setOption({
          tooltip: { trigger: 'item' },
          legend: { data: clusterData.value.map(c => c.name), textStyle: { color: '#999' }, bottom: 10 },
          grid: { top: 20, bottom: 60, left: 40, right: 20 },
          xAxis: { 
            name: '消费频次',
            nameTextStyle: { color: '#666' },
            axisLine: { lineStyle: { color: 'rgba(0,240,255,0.2)' } },
            splitLine: { lineStyle: { color: 'rgba(0,240,255,0.05)' } }
          },
          yAxis: { 
            name: '消费金额',
            nameTextStyle: { color: '#666' },
            axisLine: { lineStyle: { color: 'rgba(0,240,255,0.2)' } },
            splitLine: { lineStyle: { color: 'rgba(0,240,255,0.05)' } }
          },
          series: seriesData
        })
      }
    } catch (e) {
      console.warn('聚类数据加载失败')
    }

    // 漏斗数据
    const resFunnel = await axios.get(`/data/funnel.csv?t=${t}`)
    const funnelRows = resFunnel.data.trim().split('\n').slice(1)
    let prevValue = 0

    funnelData.value = funnelRows.map((row, index) => {
      const cols = row.split(',')
      const value = parseInt(cols[1]) || 0
      const rate = index > 0 && prevValue > 0 ? ((value / prevValue) * 100).toFixed(1) : '-'
      prevValue = value
      return { name: cols[0], value, rate }
    }).filter(d => d.name)

    if (myFunnel && funnelData.value.length > 0) {
      myFunnel.setOption({
        tooltip: { trigger: 'item' },
        series: [{
          type: 'funnel',
          left: '15%', right: '15%', top: '10%', bottom: '10%',
          minSize: '20%', maxSize: '100%',
          gap: 5, sort: 'descending',
          label: { show: true, position: 'inside', formatter: '{b}', color: '#fff', fontSize: 12 },
          itemStyle: {
            borderWidth: 0,
            color: (params) => {
              const colors = ['#60a5fa', '#ff6b00', '#ffff00', '#60a5fa', '#60a5fa']
              return colors[params.dataIndex % colors.length]
            }
          },
          emphasis: { label: { fontSize: 14 } },
          data: funnelData.value.map(d => ({ name: d.name, value: d.value }))
        }]
      })
    }

    // 生成模拟用户列表
    generateMockUsers()

  } catch (error) {
    console.error('数据加载失败:', error)
  }
}

const generateMockUsers = () => {
  const names = ['张伟', '王芳', '李娜', '刘洋', '陈静', '杨阳', '赵磊', '黄丽', '周杰', '吴敏']
  const clusters = ['高价值用户', '活跃用户', '潜在用户', '流失风险']
  const clusterColors = ['#60a5fa', '#60a5fa', '#60a5fa', '#ffff00']

  users.value = Array(50).fill(0).map((_, i) => {
    const rfm = rfmData.value[Math.floor(Math.random() * rfmData.value.length)] || { name: '普通用户', color: '#666' }
    const clusterIdx = Math.floor(Math.random() * clusters.length)
    return {
      id: `U${100000 + i}`,
      nickname: names[Math.floor(Math.random() * names.length)] + Math.floor(Math.random() * 1000),
      avatarColor: `hsl(${Math.random() * 360}, 60%, 50%)`,
      rfmGroup: rfm.name,
      rfmColor: rfm.color,
      recency: Math.floor(Math.random() * 60) + 1,
      frequency: Math.floor(Math.random() * 20) + 1,
      monetary: Math.floor(Math.random() * 10000) + 100,
      cluster: clusters[clusterIdx],
      clusterColor: clusterColors[clusterIdx]
    }
  })
}

onMounted(() => {
  setTimeout(() => {
    if (rfmDetailChart.value) myRfmDetail = echarts.init(rfmDetailChart.value)
    if (clusterChart.value) myCluster = echarts.init(clusterChart.value)
    if (funnelChart.value) myFunnel = echarts.init(funnelChart.value)
    loadData()
  }, 300)
})
</script>

<style scoped>
.users-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow: hidden;
}

.stats-row {
  display: flex;
  gap: 20px;
  flex-shrink: 0;
}

.stat-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 16px 20px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
}

.stat-card.highlight {
  background: linear-gradient(135deg, rgba(96, 165, 250, 0.1), rgba(96, 165, 250, 0.1));
  border-color: var(--accent);
}

.stat-icon { font-size: 32px; }

.stat-value {
  font-family: 'Orbitron', monospace;
  font-size: 24px;
  color: var(--accent);
}

.stat-label {
  font-size: 12px;
  color: var(--text-dim);
}

.content-grid {
  display: flex;
  gap: 20px;
  flex: 1;
  min-height: 0;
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

.icon { font-size: 12px; }

.badge {
  padding: 3px 8px;
  background: rgba(96, 165, 250, 0.2);
  border: 1px solid var(--accent);
  border-radius: 4px;
  font-size: 10px;
  color: var(--accent);
}

.badge.ml { background: rgba(96, 165, 250, 0.2); border-color: var(--accent); color: var(--accent); }

.rfm-legend {
  display: flex;
  gap: 12px;
  font-size: 10px;
  color: var(--text-dim);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.legend-item .dot {
  width: 8px;
  height: 8px;
  border-radius: 2px;
}

.legend-item .dot.r { background: #60a5fa; }
.legend-item .dot.f { background: #60a5fa; }
.legend-item .dot.m { background: #ffff00; }

.card-body {
  flex: 1;
  padding: 12px;
  overflow: auto;
  min-height: 0;
}

.card-body.no-padding { padding: 0; }

.chart-container {
  height: 200px;
}

.chart-container.tall {
  height: 180px;
}

/* RFM描述列表 */
.rfm-description {
  margin-top: 12px;
}

.rfm-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  margin-bottom: 6px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
}

.rfm-item:hover {
  background: rgba(96, 165, 250, 0.1);
}

.rfm-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.rfm-info { flex: 1; }

.rfm-name {
  font-size: 12px;
  color: #fff;
}

.rfm-bar-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rfm-bar {
  width: 80px;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.rfm-bar-fill {
  height: 100%;
  border-radius: 2px;
}

.rfm-count {
  font-size: 10px;
  color: var(--text-dim);
  white-space: nowrap;
  min-width: 80px;
}

/* 聚类洞察 */
.cluster-insights {
  margin-top: 12px;
}

.insight-title {
  font-size: 12px;
  color: var(--accent);
  margin-bottom: 8px;
}

.insight-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  margin-bottom: 4px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 6px;
}

.cluster-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.cluster-info { flex: 1; }

.cluster-name {
  font-size: 11px;
  color: #fff;
}

.cluster-desc {
  font-size: 10px;
  color: var(--text-dim);
}

.cluster-count {
  font-size: 12px;
  color: var(--accent);
  font-family: 'Orbitron', monospace;
}

/* 漏斗统计 */
.funnel-stats {
  margin-top: 12px;
}

.funnel-stat-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  margin-bottom: 4px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 6px;
}

.step-name {
  flex: 1;
  font-size: 11px;
  color: #fff;
}

.step-value {
  font-size: 12px;
  color: var(--accent);
  font-family: 'Orbitron', monospace;
}

.step-rate {
  font-size: 10px;
  color: var(--accent);
}

/* 用户列表 */
.users-list-section {
  flex: 1;
  min-height: 300px;
  max-height: 500px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.filter-group {
  display: flex;
  gap: 10px;
}

.filter-select {
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 4px;
  color: #fff;
  font-size: 12px;
  outline: none;
}

.user-table {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.table-header {
  display: flex;
  padding: 10px 16px;
  background: rgba(96, 165, 250, 0.1);
  font-size: 11px;
  color: var(--accent);
  font-weight: 600;
}

.table-body {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  min-height: 0;
  max-height: 100%;
}

.table-row {
  display: flex;
  padding: 10px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  font-size: 12px;
}

.table-row:hover {
  background: rgba(96, 165, 250, 0.03);
}

.col.user-id { width: 10%; font-family: monospace; color: #666; }
.col.nickname { width: 18%; display: flex; align-items: center; gap: 8px; }
.col.rfm-group { width: 15%; }
.col.recency { width: 12%; color: var(--text-dim); }
.col.frequency { width: 12%; color: var(--accent); }
.col.monetary { width: 15%; color: var(--accent); }
.col.cluster { width: 18%; }

.user-avatar {
  width: 24px;
  height: 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 11px;
  color: #fff;
  font-weight: 600;
}

.rfm-tag {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
  color: #000;
}

.cluster-tag {
  padding: 2px 8px;
  border: 1px solid;
  border-radius: 4px;
  font-size: 10px;
  background: transparent;
  color: inherit;
}
</style>




