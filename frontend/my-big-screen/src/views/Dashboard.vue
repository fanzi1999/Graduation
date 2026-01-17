<template>
  <div class="dashboard">
    <!-- 顶部KPI指标卡 -->
    <div class="kpi-row">
      <div class="kpi-card" v-for="(kpi, index) in kpiList" :key="index" @click="kpi.onClick">
        <div class="kpi-icon" :style="{ background: kpi.gradient }">
          <span>{{ kpi.icon }}</span>
        </div>
        <div class="kpi-info">
          <div class="kpi-value">
            <span class="kpi-number">{{ formatNumber(kpi.value) }}</span>
            <span class="kpi-unit">{{ kpi.unit }}</span>
          </div>
          <div class="kpi-label">{{ kpi.label }}</div>
          <div class="kpi-trend" :class="kpi.trend > 0 ? 'up' : 'down'">
            {{ kpi.trend > 0 ? '↑' : '↓' }} {{ Math.abs(kpi.trend) }}%
          </div>
        </div>
        <div class="kpi-spark" ref="kpiSparks"></div>
      </div>
    </div>

    <!-- 主图表区域 -->
    <div class="charts-grid">
      <!-- 左侧 -->
      <div class="chart-column left">
        <!-- 3D漏斗图 -->
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">◈</span> 用户转化漏斗</span>
            <span class="card-badge">REAL-TIME</span>
          </div>
          <div class="card-body">
            <div ref="funnelChart" class="chart-container"></div>
          </div>
        </div>

        <!-- RFM雷达图 -->
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">◇</span> 用户价值分布 (RFM)</span>
            <span class="card-action" @click="goToUsers">查看详情 →</span>
          </div>
          <div class="card-body">
            <div ref="rfmChart" class="chart-container"></div>
          </div>
        </div>
      </div>

      <!-- 中间 - 大趋势图 -->
      <div class="chart-column center">
        <div class="cyber-card large">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">▣</span> 30日GMV趋势分析</span>
            <div class="chart-legend">
              <span class="legend-item"><span class="dot gmv"></span>GMV</span>
              <span class="legend-item"><span class="dot orders"></span>订单数</span>
              <span class="legend-item"><span class="dot users"></span>用户数</span>
            </div>
          </div>
          <div class="card-body">
            <div ref="trendChart" class="chart-container large"></div>
          </div>
        </div>

        <!-- 聚类分析 -->
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">⬡</span> K-Means 用户聚类</span>
            <span class="card-action" @click="goToUsers">深度分析 →</span>
          </div>
          <div class="card-body">
            <div ref="clusterChart" class="chart-container"></div>
          </div>
        </div>
      </div>

      <!-- 右侧 -->
      <div class="chart-column right">
        <!-- 热销商品榜 -->
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">★</span> 热销商品 TOP10</span>
            <span class="card-action" @click="goToProducts">更多 →</span>
          </div>
          <div class="card-body no-padding">
            <div class="product-list">
              <div 
                class="product-item" 
                v-for="(item, index) in topProducts" 
                :key="index"
                @click="goToProductDetail(item.sku_id)"
              >
                <div class="rank" :class="getRankClass(index)">{{ index + 1 }}</div>
                <div class="product-info">
                  <div class="product-name">{{ item.sku_name }}</div>
                  <div class="product-stats">
                    <span class="sales">销量: {{ item.sales_count }}</span>
                    <span class="amount">￥{{ formatNumber(item.sales_amount) }}</span>
                  </div>
                </div>
                <div class="product-bar">
                  <div class="bar-fill" :style="{ width: item.percent + '%' }"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 实时数据流 -->
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">⚡</span> 实时数据流</span>
            <span class="card-badge pulse">LIVE</span>
          </div>
          <div class="card-body no-padding">
            <div class="data-stream">
              <div class="stream-item" v-for="(item, index) in dataStream" :key="index">
                <span class="stream-time">{{ item.time }}</span>
                <span class="stream-type" :class="item.type">{{ item.typeText }}</span>
                <span class="stream-content">{{ item.content }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import axios from 'axios'
import Papa from 'papaparse'

const router = useRouter()

// KPI数据
const kpiList = reactive([
  { icon: '💰', label: '总GMV', value: 0, unit: '元', trend: 12.5, gradient: 'rgba(96, 165, 250, 0.1)', onClick: () => {} },
  { icon: '👤', label: '付费用户', value: 0, unit: '人', trend: 8.3, gradient: 'rgba(96, 165, 250, 0.1)', onClick: () => router.push('/users') },
  { icon: '📦', label: '订单总数', value: 0, unit: '单', trend: 15.2, gradient: 'rgba(96, 165, 250, 0.1)', onClick: () => router.push('/orders') },
  { icon: '📊', label: '转化率', value: 0, unit: '%', trend: -2.1, gradient: 'rgba(96, 165, 250, 0.1)', onClick: () => {} },
])

const topProducts = ref([])
const dataStream = ref([])

// 图表引用
const funnelChart = ref(null)
const rfmChart = ref(null)
const trendChart = ref(null)
const clusterChart = ref(null)

let myFunnel, myRfm, myTrend, myCluster
let streamTimer = null

// 格式化数字
const formatNumber = (num) => {
  if (num >= 1000000) return (num / 1000000).toFixed(2) + 'M'
  if (num >= 1000) return (num / 1000).toFixed(1) + 'K'
  return num.toString()
}

// 获取排名样式
const getRankClass = (index) => {
  if (index === 0) return 'gold'
  if (index === 1) return 'silver'
  if (index === 2) return 'bronze'
  return ''
}

// 导航
const goToProducts = () => router.push('/products')
const goToUsers = () => router.push('/users')
const goToProductDetail = (id) => router.push(`/product/${id}`)

// 初始化图表
const initCharts = () => {
  if (funnelChart.value) myFunnel = echarts.init(funnelChart.value)
  if (rfmChart.value) myRfm = echarts.init(rfmChart.value)
  if (trendChart.value) myTrend = echarts.init(trendChart.value)
  if (clusterChart.value) myCluster = echarts.init(clusterChart.value)

  window.addEventListener('resize', () => {
    myFunnel?.resize()
    myRfm?.resize()
    myTrend?.resize()
    myCluster?.resize()
  })
}

// 加载数据
const loadData = async () => {
  const t = Date.now()

  try {
    // 1. 趋势数据
    const resTrend = await axios.get(`/data/trend.csv?t=${t}`)
    const trendRows = resTrend.data.trim().split('\n').slice(1)
    const dates = [], gmvs = [], orders = [], users = []
    
    trendRows.forEach(row => {
      const cols = row.split(',')
      if (cols.length >= 4) {
        dates.push(cols[0])
        gmvs.push(parseFloat(cols[1]) || 0)
        orders.push(parseInt(cols[2]) || 0)
        users.push(parseInt(cols[3]) || 0)
      }
    })

    // 更新KPI
    const totalGmv = gmvs.reduce((a, b) => a + b, 0)
    const totalOrders = orders.reduce((a, b) => a + b, 0)
    const totalUsers = users.reduce((a, b) => a + b, 0)
    kpiList[0].value = Math.round(totalGmv)
    kpiList[2].value = totalOrders

    // 趋势图
    if (myTrend) {
      myTrend.setOption({
        tooltip: { trigger: 'axis', backgroundColor: 'rgba(15, 15, 15, 0.95)', borderColor: '#60a5fa' },
        legend: { show: false },
        grid: { top: 30, bottom: 30, left: 60, right: 30 },
        xAxis: {
          data: dates,
          axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
          axisLabel: { color: '#a3a3a3', fontSize: 11 }
        },
        yAxis: [
          {
            type: 'value',
            name: 'GMV',
            nameTextStyle: { color: '#60a5fa' },
            axisLine: { show: false },
            splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
            axisLabel: { color: '#a3a3a3' }
          },
          {
            type: 'value',
            name: '订单/用户',
            nameTextStyle: { color: '#60a5fa' },
            axisLine: { show: false },
            splitLine: { show: false },
            axisLabel: { color: '#a3a3a3' }
          }
        ],
        series: [
          {
            name: 'GMV', type: 'line', smooth: true, data: gmvs,
            lineStyle: { color: '#60a5fa', width: 2 },
            areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [
              { offset: 0, color: 'rgba(96,165,250,0.2)' },
              { offset: 1, color: 'rgba(96,165,250,0)' }
            ]}},
            itemStyle: { color: '#60a5fa' }
          },
          {
            name: '订单数', type: 'bar', yAxisIndex: 1, data: orders,
            itemStyle: { color: 'rgba(96,165,250,0.4)' }, barWidth: 8
          },
          {
            name: '用户数', type: 'line', yAxisIndex: 1, data: users, smooth: true,
            lineStyle: { color: '#60a5fa', width: 2, type: 'dashed', opacity: 0.6 },
            itemStyle: { color: '#60a5fa', opacity: 0.6 }
          }
        ]
      })
    }

    // 2. 漏斗数据
    const resFunnel = await axios.get(`/data/funnel.csv?t=${t}`)
    const funnelRows = resFunnel.data.trim().split('\n').slice(1)
    const funnelData = funnelRows.map(row => {
      const cols = row.split(',')
      return { name: cols[0], value: parseInt(cols[1]) || 0 }
    }).filter(d => d.name)

    // 计算转化率
    if (funnelData.length > 1) {
      const convRate = ((funnelData[funnelData.length - 1].value / funnelData[0].value) * 100).toFixed(1)
      kpiList[3].value = parseFloat(convRate)
    }

    if (myFunnel && funnelData.length > 0) {
      myFunnel.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}人' },
        series: [{
          type: 'funnel',
          left: '10%', right: '10%', top: '10%', bottom: '10%',
          minSize: '20%', maxSize: '100%',
          sort: 'descending', gap: 4,
          label: { show: true, position: 'inside', formatter: '{b}\n{c}', fontSize: 11, color: '#fff' },
          labelLine: { show: false },
          itemStyle: {
            borderColor: '#60a5fa', borderWidth: 1,
            color: (params) => {
              const colors = ['#60a5fa', '#3b82f6', '#93c5fd', '#60a5fa', '#3b82f6']
              return colors[params.dataIndex % colors.length]
            }
          },
          emphasis: { label: { fontSize: 14 } },
          data: funnelData
        }]
      })
    }

    // 3. RFM数据
    const resRfm = await axios.get(`/data/rfm.csv?t=${t}`)
    const rfmRows = resRfm.data.trim().split('\n').slice(1)
    const rfmData = rfmRows.map(row => {
      const cols = row.split(',')
      return { name: cols[0], value: parseInt(cols[1]) || 0 }
    }).filter(d => d.name)

    kpiList[1].value = rfmData.reduce((a, b) => a + b.value, 0)

    if (myRfm && rfmData.length > 0) {
      myRfm.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
        legend: { orient: 'vertical', right: 10, top: 'center', textStyle: { color: '#999', fontSize: 11 } },
        series: [{
          type: 'pie', radius: ['35%', '65%'], center: ['40%', '50%'],
          avoidLabelOverlap: true,
          itemStyle: { borderRadius: 6, borderColor: '#0a0e17', borderWidth: 2 },
          label: { show: false },
          emphasis: {
            label: { show: true, fontSize: 14, fontWeight: 'bold', color: '#fff' },
            itemStyle: { shadowBlur: 20, shadowColor: 'rgba(0,0,0,0.5)' }
          },
          data: rfmData.map((d, i) => ({
            ...d,
            itemStyle: { color: ['#60a5fa', '#3b82f6', '#93c5fd', '#60a5fa', '#3b82f6', '#93c5fd'][i % 6] }
          }))
        }]
      })
    }

    // 4. TOP商品
    const resTop = await axios.get(`/data/top5.csv?t=${t}`)
    
    // 使用PapaParse解析CSV
    const parsed = Papa.parse(resTop.data, {
      header: true,
      skipEmptyLines: true,
      transformHeader: (header) => header.trim(),
      transform: (value) => value.trim()
    })
    
    // 验证CSV格式
    const requiredColumns = ['sku_id', 'sku_name', 'category', 'sales_num', 'sales_amount']
    const columns = parsed.meta.fields || []
    const missingColumns = requiredColumns.filter(col => !columns.includes(col))
    
    if (missingColumns.length > 0) {
      console.error('❌ TOP商品CSV文件格式错误: 缺少列', missingColumns)
      console.error('当前CSV列:', columns)
      topProducts.value = []
      return
    }
    
    // 解析数据并取前10条
    const products = parsed.data.slice(0, 10).map(row => ({
      sku_id: parseInt(row.sku_id) || 0,
      sku_name: row.sku_name || '未知商品',
      sales_count: parseInt(row.sales_num) || 0,
      sales_amount: parseFloat(row.sales_amount) || 0
    })).filter(p => p.sku_id > 0)  // 过滤无效数据
    
    // 计算最大销售额用于百分比计算
    const maxAmount = Math.max(...products.map(p => p.sales_amount), 1)
    
    // 设置topProducts，包含百分比
    topProducts.value = products.map(product => ({
      ...product,
      percent: ((product.sales_amount / maxAmount) * 100).toFixed(0)
    }))

    // 5. 聚类数据
    try {
      const resCluster = await axios.get(`/data/clustering.csv?t=${t}`)
      const clusterRows = resCluster.data.trim().split('\n').slice(1)
      const clusterData = clusterRows.map(row => {
        const cols = row.split(',')
        return { name: cols[0] || '未知', value: parseInt(cols[1]) || 0 }
      }).filter(d => d.name && d.value > 0)

      if (myCluster && clusterData.length > 0) {
        myCluster.setOption({
          tooltip: { trigger: 'item' },
          series: [{
            type: 'pie', radius: ['30%', '55%'],
            roseType: 'area',
            itemStyle: { borderRadius: 5, borderColor: '#0a0e17', borderWidth: 2 },
            label: { color: '#ccc', fontSize: 11 },
            data: clusterData.map((d, i) => ({
              ...d,
              itemStyle: { color: ['#60a5fa', '#3b82f6', '#93c5fd', '#60a5fa'][i % 4] }
            }))
          }]
        })
      }
    } catch (e) { console.warn('聚类数据加载失败') }

  } catch (error) {
    console.error('数据加载失败:', error)
  }
}

// 模拟数据流
const updateDataStream = () => {
  const types = [
    { type: 'order', text: '订单', content: () => `用户 ${Math.floor(Math.random() * 1000)} 下单 ￥${(Math.random() * 500 + 50).toFixed(0)}` },
    { type: 'payment', text: '支付', content: () => `订单 ${Math.floor(Math.random() * 10000)} 支付成功` },
    { type: 'login', text: '登录', content: () => `用户 ${Math.floor(Math.random() * 1000)} 登录系统` },
    { type: 'cart', text: '加购', content: () => `用户 ${Math.floor(Math.random() * 1000)} 加入购物车` },
  ]

  const now = new Date()
  const time = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`
  const random = types[Math.floor(Math.random() * types.length)]

  dataStream.value.unshift({
    time,
    type: random.type,
    typeText: random.text,
    content: random.content()
  })

  if (dataStream.value.length > 15) dataStream.value.pop()
}

onMounted(() => {
  setTimeout(() => {
    initCharts()
    loadData()
    setInterval(loadData, 10000)
  }, 300)

  // 模拟数据流
  for (let i = 0; i < 10; i++) updateDataStream()
  streamTimer = setInterval(updateDataStream, 2000)
})

onUnmounted(() => {
  if (streamTimer) clearInterval(streamTimer)
})
</script>

<style scoped>
.dashboard {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow: hidden;
}

/* KPI行 */
.kpi-row {
  display: flex;
  gap: 20px;
  flex-shrink: 0;
}

.kpi-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 24px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.kpi-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 3px;
  height: 100%;
  background: var(--accent);
  opacity: 0;
  transition: opacity 0.3s;
}

.kpi-card:hover {
  transform: translateY(-2px) scale(1.01);
  border-color: var(--accent);
  box-shadow: 0 8px 24px rgba(96, 165, 250, 0.15);
}

.kpi-card:hover::before {
  opacity: 1;
}

.kpi-icon {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 24px;
}

.kpi-info {
  flex: 1;
}

.kpi-value {
  display: flex;
  align-items: baseline;
  gap: 5px;
}

.kpi-number {
  font-family: 'Courier New', monospace;
  font-size: 26px;
  font-weight: 600;
  color: var(--text-primary);
}

.kpi-unit {
  font-size: 13px;
  color: var(--text-dim);
}

.kpi-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 6px;
}

.kpi-trend {
  font-size: 12px;
  margin-top: 6px;
}

.kpi-trend.up { color: var(--accent); }
.kpi-trend.down { color: #ef4444; }

/* 图表网格 */
.charts-grid {
  flex: 1;
  display: flex;
  gap: 20px;
  overflow: hidden;
}

.chart-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chart-column.left,
.chart-column.right {
  width: 25%;
}

.chart-column.center {
  flex: 1;
}

/* 简约卡片 */
.cyber-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.cyber-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}

.cyber-card.large {
  flex: 2;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border);
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

.title-icon {
  font-size: 12px;
}

.card-badge {
  font-size: 10px;
  padding: 4px 10px;
  background: rgba(96, 165, 250, 0.15);
  border: 1px solid var(--accent);
  border-radius: 6px;
  color: var(--accent);
  font-weight: 500;
}

.card-badge.pulse {
  animation: badgePulse 2s ease-in-out infinite;
  background: rgba(239, 68, 68, 0.15);
  border-color: #ef4444;
  color: #ef4444;
}

@keyframes badgePulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.card-action {
  font-size: 12px;
  color: var(--accent);
  cursor: pointer;
  transition: all 0.2s;
}

.card-action:hover {
  color: var(--accent-hover);
  transform: translateX(2px);
}

.card-body {
  flex: 1;
  padding: 12px;
  min-height: 0;
}

.card-body.no-padding {
  padding: 0;
}

.chart-container {
  width: 100%;
  height: 100%;
  min-height: 200px;
}

.chart-container.large {
  min-height: 280px;
}

.chart-legend {
  display: flex;
  gap: 15px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: var(--cyber-text-dim);
}

.legend-item .dot {
  width: 8px;
  height: 8px;
  border-radius: 2px;
}

.legend-item .dot.gmv { background: #60a5fa; }
.legend-item .dot.orders { background: #3b82f6; }
.legend-item .dot.users { background: #93c5fd; }

/* 商品列表 */
.product-list {
  padding: 8px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  margin-bottom: 6px;
  background: var(--bg-secondary);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid transparent;
}

.product-item:hover {
  background: var(--bg-card);
  border-color: var(--border);
  transform: translateX(4px);
}

.rank {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.1);
  color: #888;
}

.rank.gold { background: #fbbf24; color: #000; }
.rank.silver { background: #9ca3af; color: #000; }
.rank.bronze { background: #d97706; color: #fff; }

.product-info {
  flex: 1;
  min-width: 0;
}

.product-name {
  font-size: 13px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-stats {
  display: flex;
  gap: 12px;
  font-size: 11px;
  color: var(--text-dim);
  margin-top: 4px;
}

.product-stats .amount {
  color: var(--accent);
}

.product-bar {
  width: 60px;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: var(--accent);
  border-radius: 2px;
  transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 数据流 */
.data-stream {
  padding: 8px;
  max-height: 200px;
  overflow-y: auto;
}

.stream-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  font-size: 11px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  animation: streamIn 0.3s ease;
}

@keyframes streamIn {
  from { opacity: 0; transform: translateX(-10px); }
  to { opacity: 1; transform: translateX(0); }
}

.stream-time {
  color: var(--cyber-text-dim);
  font-family: 'Orbitron', monospace;
  font-size: 10px;
}

.stream-type {
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 10px;
  font-weight: 600;
}

.stream-type.order { background: rgba(96, 165, 250, 0.2); color: #60a5fa; }
.stream-type.payment { background: rgba(96, 165, 250, 0.2); color: #60a5fa; }
.stream-type.login { background: rgba(96, 165, 250, 0.2); color: #60a5fa; }
.stream-type.cart { background: rgba(96, 165, 250, 0.2); color: #60a5fa; }

.stream-content {
  flex: 1;
  color: var(--text-secondary);
}
</style>




