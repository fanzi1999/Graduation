<template>
  <div class="product-detail-page">
    <!-- 返回按钮 -->
    <div class="back-bar">
      <button class="back-btn" @click="goBack">← 返回商品列表</button>
      <span class="product-id">商品ID: {{ productId }}</span>
    </div>

    <!-- 商品基本信息 -->
    <div class="info-row">
      <div class="product-card">
        <div class="product-image">
          <div class="image-placeholder">{{ product.sku_name?.charAt(0) || '?' }}</div>
        </div>
        <div class="product-main-info">
          <h1 class="product-title">{{ product.sku_name }}</h1>
          <div class="product-meta">
            <span class="meta-item">分类: {{ product.category }}</span>
            <span class="meta-item">品牌: {{ product.brand }}</span>
            <span class="meta-item">上架时间: {{ product.create_time }}</span>
          </div>
          <div class="product-price">
            <span class="current-price">￥{{ product.price }}</span>
            <span class="original-price">￥{{ product.original_price }}</span>
          </div>
        </div>
      </div>

      <div class="stats-cards">
        <div class="stat-mini-card">
          <div class="stat-mini-icon">📦</div>
          <div class="stat-mini-info">
            <div class="stat-mini-value">{{ product.sales_count }}</div>
            <div class="stat-mini-label">总销量</div>
          </div>
        </div>
        <div class="stat-mini-card">
          <div class="stat-mini-icon">💰</div>
          <div class="stat-mini-info">
            <div class="stat-mini-value">￥{{ formatNumber(product.sales_amount) }}</div>
            <div class="stat-mini-label">总销售额</div>
          </div>
        </div>
        <div class="stat-mini-card">
          <div class="stat-mini-icon">👥</div>
          <div class="stat-mini-info">
            <div class="stat-mini-value">{{ product.buyer_count }}</div>
            <div class="stat-mini-label">购买人数</div>
          </div>
        </div>
        <div class="stat-mini-card">
          <div class="stat-mini-icon">⭐</div>
          <div class="stat-mini-info">
            <div class="stat-mini-value">{{ product.avg_rating }}</div>
            <div class="stat-mini-label">平均评分</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="charts-row">
      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title">📈 销售趋势</span>
        </div>
        <div class="card-body">
          <div ref="salesTrendChart" class="chart-container"></div>
        </div>
      </div>

      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title">🌍 买家地域分布</span>
        </div>
        <div class="card-body">
          <div ref="regionChart" class="chart-container"></div>
        </div>
      </div>

      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title">👤 买家画像</span>
        </div>
        <div class="card-body">
          <div ref="buyerChart" class="chart-container"></div>
        </div>
      </div>
    </div>

    <!-- 买家列表 -->
    <div class="buyers-section">
      <div class="cyber-card">
        <div class="card-header">
          <span class="card-title">🛒 购买记录 (近期)</span>
          <span class="record-count">共 {{ buyers.length || 0 }} 条记录</span>
        </div>
        <div class="card-body no-padding">
          <div class="buyers-table">
            <div class="table-header">
              <div class="col order-id">订单号</div>
              <div class="col buyer-name">买家昵称</div>
              <div class="col buyer-level">会员等级</div>
              <div class="col quantity">购买数量</div>
              <div class="col amount">支付金额</div>
              <div class="col time">下单时间</div>
              <div class="col region">收货地区</div>
            </div>
            <div class="table-body">
              <div class="table-row" v-for="buyer in buyers" :key="buyer.order_id">
                <div class="col order-id">{{ buyer.order_id }}</div>
                <div class="col buyer-name">
                  <span class="avatar">{{ buyer.nickname?.charAt(0) }}</span>
                  {{ buyer.nickname }}
                </div>
                <div class="col buyer-level">
                  <span class="level-badge" :class="'level-' + buyer.level">{{ buyer.level_text }}</span>
                </div>
                <div class="col quantity">{{ buyer.quantity }}</div>
                <div class="col amount">￥{{ buyer.amount }}</div>
                <div class="col time">{{ buyer.order_time }}</div>
                <div class="col region">{{ buyer.region }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

const productId = ref(route.params.id)

const product = reactive({
  sku_id: '',
  sku_name: '',
  category: '数码3C',
  brand: 'Apple',
  price: 0,
  original_price: 0,
  sales_count: 0,
  sales_amount: 0,
  buyer_count: 0,
  avg_rating: 0,
  create_time: '2025-10-01'
})

const buyers = ref([])

const salesTrendChart = ref(null)
const regionChart = ref(null)
const buyerChart = ref(null)
let mySalesTrend, myRegion, myBuyer

const formatNumber = (num) => {
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  return num?.toLocaleString() || '0'
}

const goBack = () => router.push('/products')

const loadProductData = async () => {
  try {
    const t = Date.now()
    const res = await axios.get(`/data/products_detail.json?t=${t}`)
    const allProducts = res.data
    
    // 根据productId查找商品
    const productData = allProducts[productId.value]
    
    if (!productData) {
      console.error(`商品ID ${productId.value} 不存在`)
      // 使用默认数据
      product.sku_id = productId.value
      product.sku_name = '商品不存在'
      product.category = '未知分类'
      product.brand = '未知品牌'
      product.price = 0
      product.original_price = 0
      product.sales_count = 0
      product.sales_amount = 0
      product.buyer_count = 0
      product.avg_rating = 0
      product.create_time = '2025-10-01'
      return
    }
    
    // 填充商品信息
    product.sku_id = productData.sku_id
    product.sku_name = productData.sku_name
    product.category = productData.category
    product.brand = productData.brand
    product.price = productData.price
    product.original_price = productData.original_price
    product.sales_count = productData.sales_count
    product.sales_amount = productData.sales_amount
    product.buyer_count = productData.buyer_count
    product.avg_rating = productData.avg_rating
    product.create_time = productData.create_time
    
    // 生成模拟买家数据
    const names = ['张三', '李四', '王五', '赵六', '钱七', '孙八', '周九', '吴十', '郑十一', '冯十二']
    const regions = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '西安', '南京', '重庆']
    const levels = [
      { level: 1, text: '普通会员' },
      { level: 2, text: '银牌会员' },
      { level: 3, text: '金牌会员' },
      { level: 4, text: 'VIP会员' },
    ]

    // 生成模拟买家数据
    const buyerArray = []
    const buyerCount = Math.min(20, Math.max(5, Math.floor(product.sales_count / 20)))
    
    for (let i = 0; i < buyerCount; i++) {
      const lv = levels[Math.floor(Math.random() * levels.length)]
      const d = new Date()
      d.setDate(d.getDate() - Math.floor(Math.random() * 30))
      
      buyerArray.push({
        order_id: `ORD${Date.now()}${i}`,
        nickname: names[Math.floor(Math.random() * names.length)] + Math.floor(Math.random() * 1000),
        level: lv.level,
        level_text: lv.text,
        quantity: Math.floor(Math.random() * 3) + 1,
        amount: (product.price * (Math.floor(Math.random() * 3) + 1)).toLocaleString(),
        order_time: d.toLocaleDateString('zh-CN'),
        region: regions[Math.floor(Math.random() * regions.length)]
      })
    }
    
    buyers.value = buyerArray
  } catch (error) {
    console.error('加载商品数据失败:', error)
    // 使用默认数据
    product.sku_id = productId.value
    product.sku_name = '商品加载失败'
    product.category = '未知分类'
    product.brand = '未知品牌'
    product.price = 0
    product.original_price = 0
    product.sales_count = 0
    product.sales_amount = 0
    product.buyer_count = 0
    product.avg_rating = 0
    product.create_time = '2025-10-01'
  }
}

const generateMockData = async () => {
  await loadProductData()
}

const initCharts = () => {
  // 销售趋势图
  if (salesTrendChart.value) {
    mySalesTrend = echarts.init(salesTrendChart.value)
    const days = [], sales = [], amounts = []
    for (let i = 29; i >= 0; i--) {
      const d = new Date()
      d.setDate(d.getDate() - i)
      days.push(`${d.getMonth() + 1}/${d.getDate()}`)
      sales.push(Math.floor(Math.random() * 50 + 10))
      amounts.push(Math.floor(Math.random() * 50000 + 10000))
    }

    mySalesTrend.setOption({
      tooltip: { trigger: 'axis' },
      grid: { top: 40, bottom: 30, left: 50, right: 50 },
      legend: { data: ['销量', '销售额'], textStyle: { color: '#999' } },
      xAxis: {
        data: days,
        axisLine: { lineStyle: { color: 'rgba(0,240,255,0.2)' } },
        axisLabel: { color: '#666', fontSize: 10 }
      },
      yAxis: [
        { type: 'value', name: '销量', splitLine: { lineStyle: { color: 'rgba(0,240,255,0.1)' } } },
        { type: 'value', name: '销售额', splitLine: { show: false } }
      ],
      series: [
        { name: '销量', type: 'bar', data: sales, itemStyle: { color: '#60a5fa' }, barWidth: 8 },
        { name: '销售额', type: 'line', yAxisIndex: 1, data: amounts, smooth: true, lineStyle: { color: '#60a5fa' }, itemStyle: { color: '#60a5fa' } }
      ]
    })
  }

  // 地域分布图
  if (regionChart.value) {
    myRegion = echarts.init(regionChart.value)
    const regionData = [
      { name: '北京', value: 320 },
      { name: '上海', value: 280 },
      { name: '广州', value: 250 },
      { name: '深圳', value: 220 },
      { name: '杭州', value: 180 },
      { name: '成都', value: 150 },
      { name: '其他', value: 400 },
    ]

    myRegion.setOption({
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: ['35%', '65%'],
        center: ['50%', '50%'],
        roseType: 'radius',
        label: { color: '#ccc', fontSize: 11 },
        data: regionData,
        itemStyle: {
          borderColor: '#0a0e17',
          borderWidth: 2,
          color: (params) => {
            const colors = ['#60a5fa', '#60a5fa', '#60a5fa', '#ffff00', '#ff6b00', '#9966ff', '#666']
            return colors[params.dataIndex % colors.length]
          }
        }
      }]
    })
  }

  // 买家画像图
  if (buyerChart.value) {
    myBuyer = echarts.init(buyerChart.value)
    myBuyer.setOption({
      tooltip: {},
      radar: {
        indicator: [
          { name: '消费能力', max: 100 },
          { name: '购买频次', max: 100 },
          { name: '品牌忠诚', max: 100 },
          { name: '价格敏感', max: 100 },
          { name: '新品偏好', max: 100 },
        ],
        axisLine: { lineStyle: { color: 'rgba(0,240,255,0.3)' } },
        splitLine: { lineStyle: { color: 'rgba(0,240,255,0.2)' } },
        splitArea: { areaStyle: { color: ['rgba(0,240,255,0.02)', 'rgba(0,240,255,0.05)'] } }
      },
      series: [{
        type: 'radar',
        data: [{
          value: [85, 72, 68, 45, 78],
          name: '买家特征',
          areaStyle: { color: 'rgba(0,240,255,0.3)' },
          lineStyle: { color: '#60a5fa', width: 2 },
          itemStyle: { color: '#60a5fa' }
        }]
      }]
    })
  }
}

onMounted(async () => {
  await generateMockData()
  setTimeout(initCharts, 300)
})
</script>

<style scoped>
.product-detail-page {
  height: 100%;
  overflow-y: auto;
  padding-right: 10px;
}

.back-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.back-btn {
  padding: 8px 16px;
  background: transparent;
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--accent);
  cursor: pointer;
  transition: all 0.3s;
}

.back-btn:hover {
  background: rgba(96, 165, 250, 0.1);
}

.product-id {
  font-family: 'Orbitron', monospace;
  font-size: 12px;
  color: var(--text-dim);
}

.info-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.product-card {
  flex: 2;
  display: flex;
  gap: 20px;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
}

.product-image {
  width: 150px;
  height: 150px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, rgba(96, 165, 250, 0.1), rgba(96, 165, 250, 0.1));
  border-radius: 8px;
}

.image-placeholder {
  font-size: 48px;
  font-weight: 700;
  color: var(--accent);
}

.product-main-info {
  flex: 1;
}

.product-title {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
  margin-bottom: 12px;
}

.product-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.meta-item {
  font-size: 13px;
  color: var(--text-dim);
}

.product-price {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.current-price {
  font-family: 'Orbitron', monospace;
  font-size: 32px;
  font-weight: 700;
  color: #ef4444;
}

.original-price {
  font-size: 16px;
  color: var(--text-dim);
  text-decoration: line-through;
}

.stats-cards {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.stat-mini-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
}

.stat-mini-icon {
  font-size: 28px;
}

.stat-mini-value {
  font-family: 'Orbitron', monospace;
  font-size: 18px;
  color: var(--accent);
}

.stat-mini-label {
  font-size: 11px;
  color: var(--text-dim);
}

.charts-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.cyber-card {
  flex: 1;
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
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--accent);
}

.record-count {
  font-size: 12px;
  color: var(--text-dim);
}

.card-body {
  padding: 12px;
}

.card-body.no-padding {
  padding: 0;
}

.chart-container {
  height: 250px;
}

/* 买家表格 */
.buyers-table {
  width: 100%;
}

.table-header {
  display: flex;
  padding: 12px 16px;
  background: rgba(96, 165, 250, 0.1);
  font-size: 12px;
  color: var(--accent);
  font-weight: 600;
}

.table-body {
  max-height: 300px;
  overflow-y: auto;
}

.table-row {
  display: flex;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  font-size: 12px;
}

.table-row:hover {
  background: rgba(96, 165, 250, 0.03);
}

.col.order-id { width: 15%; font-family: monospace; color: #666; }
.col.buyer-name { width: 15%; display: flex; align-items: center; gap: 8px; }
.col.buyer-level { width: 12%; }
.col.quantity { width: 10%; text-align: center; }
.col.amount { width: 15%; color: var(--accent); }
.col.time { width: 15%; color: var(--text-dim); }
.col.region { width: 10%; }

.avatar {
  width: 24px;
  height: 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--accent), var(--accent));
  border-radius: 50%;
  font-size: 11px;
  color: #000;
  font-weight: 600;
}

.level-badge {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
}

.level-badge.level-1 { background: rgba(150, 150, 150, 0.3); color: #999; }
.level-badge.level-2 { background: rgba(192, 192, 192, 0.3); color: #c0c0c0; }
.level-badge.level-3 { background: rgba(255, 215, 0, 0.3); color: #ffd700; }
.level-badge.level-4 { background: rgba(96, 165, 250, 0.3); color: #60a5fa; }
</style>




