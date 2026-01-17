<template>
  <div class="orders-page">
    <!-- 顶部统计 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon">📦</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalOrders.toLocaleString() }}</div>
          <div class="stat-label">总订单数</div>
        </div>
        <div class="stat-trend up">↑ 15.2%</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">💰</div>
        <div class="stat-content">
          <div class="stat-value">￥{{ formatNumber(stats.totalAmount) }}</div>
          <div class="stat-label">总交易额</div>
        </div>
        <div class="stat-trend up">↑ 12.8%</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">✅</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.completedRate }}%</div>
          <div class="stat-label">完成率</div>
        </div>
        <div class="stat-trend up">↑ 3.5%</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">⏱️</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.avgDelivery }}h</div>
          <div class="stat-label">平均配送时长</div>
        </div>
        <div class="stat-trend down">↓ 8.2%</div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="content-area">
      <!-- 左侧：订单列表 -->
      <div class="left-panel">
        <div class="cyber-card full">
          <div class="card-header">
            <span class="card-title"><span class="icon">◈</span> 订单流水</span>
            <div class="filter-group">
              <select v-model="orderStatus" class="filter-select">
                <option value="">全部状态</option>
                <option value="pending">待支付</option>
                <option value="paid">已支付</option>
                <option value="shipped">已发货</option>
                <option value="completed">已完成</option>
                <option value="cancelled">已取消</option>
              </select>
              <input v-model="searchQuery" placeholder="搜索订单号/用户..." class="search-input" />
            </div>
          </div>
          <div class="card-body no-padding">
            <div class="order-table">
              <div class="table-header">
                <div class="col order-id">订单号</div>
                <div class="col buyer">买家信息</div>
                <div class="col products">商品</div>
                <div class="col amount">订单金额</div>
                <div class="col status">状态</div>
                <div class="col time">下单时间</div>
                <div class="col action">操作</div>
              </div>
              <div class="table-body">
                <div 
                  class="table-row" 
                  v-for="order in filteredOrders" 
                  :key="order.id"
                  :class="{ selected: selectedOrder?.id === order.id }"
                  @click="selectOrder(order)"
                >
                  <div class="col order-id">{{ order.id }}</div>
                  <div class="col buyer">
                    <div class="buyer-info">
                      <span class="buyer-avatar" :style="{ background: order.buyer.avatarColor }">
                        {{ order.buyer.name.charAt(0) }}
                      </span>
                      <div class="buyer-detail">
                        <div class="buyer-name">{{ order.buyer.name }}</div>
                        <div class="buyer-level">{{ order.buyer.level }}</div>
                      </div>
                    </div>
                  </div>
                  <div class="col products">
                    <div class="product-preview">
                      <span class="product-count">{{ order.products.length }}件商品</span>
                      <span class="product-first">{{ order.products[0]?.name }}</span>
                    </div>
                  </div>
                  <div class="col amount">
                    <span class="amount-value">￥{{ order.amount.toLocaleString() }}</span>
                  </div>
                  <div class="col status">
                    <span class="status-badge" :class="order.status">{{ order.statusText }}</span>
                  </div>
                  <div class="col time">{{ order.time }}</div>
                  <div class="col action">
                    <button class="detail-btn" @click.stop="showOrderDetail(order)">详情</button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：详情面板 -->
      <div class="right-panel">
        <!-- 订单详情 -->
        <div class="cyber-card" v-if="selectedOrder">
          <div class="card-header">
            <span class="card-title"><span class="icon">📋</span> 订单详情</span>
            <span class="order-status" :class="selectedOrder.status">{{ selectedOrder.statusText }}</span>
          </div>
          <div class="card-body">
            <div class="detail-section">
              <div class="detail-label">订单号</div>
              <div class="detail-value mono">{{ selectedOrder.id }}</div>
            </div>
            
            <div class="detail-divider"></div>
            
            <div class="detail-section">
              <div class="section-title">买家信息</div>
              <div class="buyer-card">
                <div class="buyer-avatar large" :style="{ background: selectedOrder.buyer.avatarColor }">
                  {{ selectedOrder.buyer.name.charAt(0) }}
                </div>
                <div class="buyer-info-detail">
                  <div class="buyer-name">{{ selectedOrder.buyer.name }}</div>
                  <div class="buyer-meta">
                    <span>{{ selectedOrder.buyer.level }}</span>
                    <span>|</span>
                    <span>{{ selectedOrder.buyer.phone }}</span>
                  </div>
                  <div class="buyer-address">{{ selectedOrder.buyer.address }}</div>
                </div>
              </div>
            </div>
            
            <div class="detail-divider"></div>
            
            <div class="detail-section">
              <div class="section-title">商品清单</div>
              <div class="product-list">
                <div class="product-item" v-for="product in selectedOrder.products" :key="product.id">
                  <div class="product-image">{{ product.name.charAt(0) }}</div>
                  <div class="product-info">
                    <div class="product-name">{{ product.name }}</div>
                    <div class="product-sku">SKU: {{ product.sku }}</div>
                  </div>
                  <div class="product-qty">x{{ product.qty }}</div>
                  <div class="product-price">￥{{ product.price }}</div>
                </div>
              </div>
            </div>
            
            <div class="detail-divider"></div>
            
            <div class="amount-summary">
              <div class="amount-row">
                <span>商品小计</span>
                <span>￥{{ selectedOrder.subtotal }}</span>
              </div>
              <div class="amount-row">
                <span>运费</span>
                <span>￥{{ selectedOrder.shipping }}</span>
              </div>
              <div class="amount-row">
                <span>优惠</span>
                <span class="discount">-￥{{ selectedOrder.discount }}</span>
              </div>
              <div class="amount-row total">
                <span>实付金额</span>
                <span>￥{{ selectedOrder.amount }}</span>
              </div>
            </div>
          </div>
        </div>

        <div class="cyber-card empty-state" v-else>
          <div class="empty-icon">📦</div>
          <div class="empty-text">点击左侧订单查看详情</div>
        </div>

        <!-- 订单趋势图 -->
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="icon">📊</span> 今日订单趋势</span>
          </div>
          <div class="card-body">
            <div ref="orderTrendChart" class="chart-container"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import * as echarts from 'echarts'

const stats = reactive({
  totalOrders: 2847,
  totalAmount: 4523680,
  completedRate: 94.5,
  avgDelivery: 18.5
})

const orders = ref([])
const selectedOrder = ref(null)
const orderStatus = ref('')
const searchQuery = ref('')

const orderTrendChart = ref(null)
let myTrend

const formatNumber = (num) => {
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  return num?.toLocaleString() || '0'
}

const filteredOrders = computed(() => {
  return orders.value.filter(order => {
    const matchStatus = !orderStatus.value || order.status === orderStatus.value
    const matchSearch = !searchQuery.value || 
      order.id.includes(searchQuery.value) || 
      order.buyer.name.includes(searchQuery.value)
    return matchStatus && matchSearch
  })
})

const selectOrder = (order) => {
  selectedOrder.value = order
}

const showOrderDetail = (order) => {
  selectedOrder.value = order
}

const generateMockOrders = () => {
  const names = ['张伟', '李娜', '王芳', '刘洋', '陈静', '杨阳', '赵磊', '黄丽', '周杰', '吴敏']
  const levels = ['普通会员', '银牌会员', '金牌会员', 'VIP会员']
  const products = [
    { name: 'iPhone 15 Pro', price: 7999 },
    { name: 'MacBook Air M2', price: 8999 },
    { name: 'OPPO Find X7', price: 4999 },
    { name: '大疆无人机', price: 3999 },
    { name: 'AirPods Pro', price: 1899 },
    { name: 'Apple Watch', price: 2999 },
  ]
  const statuses = [
    { key: 'pending', text: '待支付' },
    { key: 'paid', text: '已支付' },
    { key: 'shipped', text: '已发货' },
    { key: 'completed', text: '已完成' },
    { key: 'cancelled', text: '已取消' },
  ]
  const cities = ['北京市朝阳区xxx街道', '上海市浦东新区xxx路', '广州市天河区xxx小区', '深圳市南山区xxx大厦']

  orders.value = Array(50).fill(0).map((_, i) => {
    const statusItem = statuses[Math.floor(Math.random() * statuses.length)]
    const orderProducts = Array(Math.floor(Math.random() * 3) + 1).fill(0).map((_, j) => {
      const p = products[Math.floor(Math.random() * products.length)]
      return {
        id: `SKU${1000 + j}`,
        name: p.name,
        sku: `SKU${Math.floor(Math.random() * 10000)}`,
        price: p.price,
        qty: Math.floor(Math.random() * 2) + 1
      }
    })
    
    const subtotal = orderProducts.reduce((a, b) => a + b.price * b.qty, 0)
    const shipping = Math.random() > 0.7 ? 0 : Math.floor(Math.random() * 20 + 10)
    const discount = Math.floor(Math.random() * 100)
    
    const d = new Date()
    d.setDate(d.getDate() - Math.floor(Math.random() * 30))

    return {
      id: `ORD${20251100000 + i}`,
      buyer: {
        name: names[Math.floor(Math.random() * names.length)] + Math.floor(Math.random() * 100),
        level: levels[Math.floor(Math.random() * levels.length)],
        phone: `138****${Math.floor(Math.random() * 10000).toString().padStart(4, '0')}`,
        address: cities[Math.floor(Math.random() * cities.length)],
        avatarColor: `hsl(${Math.random() * 360}, 60%, 50%)`
      },
      products: orderProducts,
      subtotal,
      shipping,
      discount,
      amount: subtotal + shipping - discount,
      status: statusItem.key,
      statusText: statusItem.text,
      time: d.toLocaleDateString('zh-CN') + ' ' + d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    }
  })
}

const initTrendChart = () => {
  if (!orderTrendChart.value) return
  myTrend = echarts.init(orderTrendChart.value)

  const hours = []
  const orderCounts = []
  const amounts = []

  for (let i = 0; i < 24; i++) {
    hours.push(`${i}:00`)
    orderCounts.push(Math.floor(Math.random() * 100 + 20))
    amounts.push(Math.floor(Math.random() * 50000 + 10000))
  }

  myTrend.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: 30, bottom: 30, left: 50, right: 50 },
    xAxis: {
      data: hours,
      axisLine: { lineStyle: { color: 'rgba(0,240,255,0.2)' } },
      axisLabel: { color: '#666', fontSize: 10 }
    },
    yAxis: [
      { 
        type: 'value', name: '订单数', 
        axisLine: { show: false },
        splitLine: { lineStyle: { color: 'rgba(0,240,255,0.1)' } },
        axisLabel: { color: '#666' }
      },
      { 
        type: 'value', name: '金额',
        axisLine: { show: false },
        splitLine: { show: false },
        axisLabel: { color: '#666' }
      }
    ],
    series: [
      {
        name: '订单数', type: 'bar', data: orderCounts,
        itemStyle: { color: 'rgba(96, 165, 250, 0.6)' }, barWidth: 10
      },
      {
        name: '金额', type: 'line', yAxisIndex: 1, data: amounts, smooth: true,
        lineStyle: { color: '#60a5fa', width: 2 },
        itemStyle: { color: '#60a5fa' },
        areaStyle: { color: 'rgba(96, 165, 250, 0.1)' }
      }
    ]
  })
}

onMounted(() => {
  generateMockOrders()
  setTimeout(initTrendChart, 300)
})
</script>

<style scoped>
.orders-page {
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

.stat-icon { font-size: 28px; }

.stat-content { flex: 1; }

.stat-value {
  font-family: 'Orbitron', monospace;
  font-size: 22px;
  color: var(--accent);
}

.stat-label {
  font-size: 12px;
  color: var(--text-dim);
}

.stat-trend {
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 4px;
}

.stat-trend.up { background: rgba(96, 165, 250, 0.2); color: var(--accent); }
.stat-trend.down { background: rgba(255, 0, 68, 0.2); color: #ef4444; }

.content-area {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
}

.left-panel {
  flex: 2;
  display: flex;
}

.right-panel {
  width: 400px;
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

.cyber-card.full { flex: 1; }

.cyber-card.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.empty-icon { font-size: 48px; margin-bottom: 12px; opacity: 0.5; }
.empty-text { color: var(--text-dim); }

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

.order-status {
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
}

.order-status.completed { background: rgba(96, 165, 250, 0.15); color: var(--accent); }
.order-status.paid { background: rgba(96, 165, 250, 0.15); color: var(--accent); }
.order-status.shipped { background: rgba(251, 191, 36, 0.15); color: #fbbf24; }
.order-status.pending { background: rgba(251, 191, 36, 0.15); color: #fbbf24; }
.order-status.cancelled { background: rgba(239, 68, 68, 0.15); color: #ef4444; }

.filter-group {
  display: flex;
  gap: 10px;
}

.filter-select, .search-input {
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 4px;
  color: #fff;
  font-size: 12px;
  outline: none;
}

.search-input { width: 150px; }

.card-body {
  flex: 1;
  padding: 12px;
  overflow: auto;
  min-height: 0;
}

.card-body.no-padding { padding: 0; }

/* 订单表格 */
.order-table {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.table-header {
  display: flex;
  padding: 10px 16px;
  background: rgba(96, 165, 250, 0.1);
  font-size: 11px;
  color: var(--accent);
  font-weight: 600;
  flex-shrink: 0;
}

.table-body {
  flex: 1;
  overflow-y: auto;
}

.table-row {
  display: flex;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  cursor: pointer;
  transition: all 0.2s;
}

.table-row:hover { background: rgba(96, 165, 250, 0.03); }
.table-row.selected { background: rgba(96, 165, 250, 0.08); border-left: 3px solid var(--accent); }

.col.order-id { width: 15%; font-family: monospace; color: #888; font-size: 11px; }
.col.buyer { width: 18%; }
.col.products { width: 20%; }
.col.amount { width: 12%; }
.col.status { width: 10%; }
.col.time { width: 15%; color: var(--text-dim); font-size: 11px; }
.col.action { width: 10%; }

.buyer-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.buyer-avatar {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 12px;
  color: #fff;
  font-weight: 600;
}

.buyer-avatar.large {
  width: 40px;
  height: 40px;
  font-size: 16px;
}

.buyer-name { font-size: 12px; color: #fff; }
.buyer-level { font-size: 10px; color: var(--text-dim); }

.product-preview {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.product-count { font-size: 11px; color: var(--accent); }
.product-first { font-size: 10px; color: var(--text-dim); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.amount-value {
  font-family: 'Orbitron', monospace;
  font-size: 13px;
  color: var(--accent);
}

.status-badge {
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 10px;
}

.status-badge.completed { background: rgba(96, 165, 250, 0.2); color: var(--accent); }
.status-badge.paid { background: rgba(96, 165, 250, 0.2); color: var(--accent); }
.status-badge.shipped { background: rgba(255, 136, 0, 0.2); color: var(--cyber-warning); }
.status-badge.pending { background: rgba(255, 255, 0, 0.2); color: var(--accent); }
.status-badge.cancelled { background: rgba(255, 0, 68, 0.2); color: #ef4444; }

.detail-btn {
  padding: 4px 10px;
  background: transparent;
  border: 1px solid var(--accent);
  border-radius: 4px;
  color: var(--accent);
  font-size: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.detail-btn:hover {
  background: var(--accent);
  color: #000;
}

/* 订单详情 */
.detail-section {
  margin-bottom: 16px;
}

.detail-label {
  font-size: 11px;
  color: var(--text-dim);
  margin-bottom: 4px;
}

.detail-value {
  font-size: 14px;
  color: #fff;
}

.detail-value.mono {
  font-family: 'Orbitron', monospace;
  color: var(--accent);
}

.detail-divider {
  height: 1px;
  background: var(--border);
  margin: 16px 0;
}

.section-title {
  font-size: 12px;
  color: var(--accent);
  margin-bottom: 12px;
  font-weight: 600;
}

.buyer-card {
  display: flex;
  gap: 12px;
  padding: 12px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 8px;
}

.buyer-info-detail { flex: 1; }
.buyer-meta { font-size: 11px; color: var(--text-dim); margin: 4px 0; display: flex; gap: 8px; }
.buyer-address { font-size: 11px; color: #999; }

.product-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 6px;
}

.product-image {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, rgba(96, 165, 250, 0.2), rgba(96, 165, 250, 0.2));
  border-radius: 6px;
  font-size: 14px;
  color: var(--accent);
}

.product-info { flex: 1; }
.product-name { font-size: 12px; color: #fff; }
.product-sku { font-size: 10px; color: var(--text-dim); }
.product-qty { font-size: 11px; color: #888; }
.product-price { font-size: 12px; color: var(--accent); font-family: 'Orbitron', monospace; }

.amount-summary {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 8px;
  padding: 12px;
}

.amount-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 12px;
  color: var(--text-dim);
}

.amount-row .discount { color: var(--accent); }

.amount-row.total {
  border-top: 1px solid var(--border);
  margin-top: 8px;
  padding-top: 12px;
  font-size: 14px;
  font-weight: 600;
  color: var(--accent);
}

.chart-container {
  height: 200px;
}
</style>




