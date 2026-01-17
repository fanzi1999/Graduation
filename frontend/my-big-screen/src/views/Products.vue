<template>
  <div class="products-page">
    <!-- 顶部统计 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-value">
          <router-link to="/products/all" class="stat-link">{{ stats.totalProducts }}</router-link>
        </div>
        <div class="stat-label">商品总数</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ formatMoney(stats.totalSales) }}</div>
        <div class="stat-label">总销售额</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.totalOrders }}</div>
        <div class="stat-label">总订单数</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ formatMoney(stats.avgPrice) }}</div>
        <div class="stat-label">平均客单价</div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="content-area">
      <!-- 左侧：商品列表 -->
      <div class="left-panel">
        <div class="cyber-card full-height">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">◈</span> 商品销售排行</span>
            <div class="search-box">
              <select v-model="selectedCategory" class="category-select">
                <option value="">全部类别</option>
                <option v-for="cat in availableCategories" :key="cat" :value="cat">{{ cat }}</option>
              </select>
              <input v-model="searchQuery" placeholder="搜索商品..." class="search-input" />
            </div>
          </div>
          <div class="card-body">
            <div class="product-table">
              <div class="table-header">
                <div class="col rank">排名</div>
                <div class="col name">商品名称</div>
                <div class="col category">分类</div>
                <div class="col sales">销量</div>
                <div class="col amount">销售额</div>
                <div class="col action">操作</div>
              </div>
              <div class="table-body">
                <div 
                  class="table-row" 
                  v-for="(product, index) in filteredProducts" 
                  :key="product.sku_id"
                  :class="{ selected: selectedProduct?.sku_id === product.sku_id }"
                  @click="selectProduct(product)"
                >
                  <div class="col rank">
                    <span class="rank-badge" :class="getRankClass(index)">{{ index + 1 }}</span>
                  </div>
                  <div class="col name">{{ product.sku_name }}</div>
                  <div class="col category">{{ product.category }}</div>
                  <div class="col sales">{{ product.sales_count }}</div>
                  <div class="col amount">￥{{ formatNumber(product.sales_amount) }}</div>
                  <div class="col action">
                    <button class="detail-btn" @click.stop="goToDetail(product.sku_id)">详情</button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：详情面板 -->
      <div class="right-panel">
        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">◇</span> 商品详情</span>
          </div>
          <div class="card-body" v-if="selectedProduct">
            <div class="detail-section">
              <div class="detail-name">{{ selectedProduct.sku_name }}</div>
              <div class="detail-category">{{ selectedProduct.category }}</div>
            </div>
            <div class="detail-stats">
              <div class="detail-stat">
                <div class="stat-icon">📦</div>
                <div class="stat-info">
                  <div class="stat-num">{{ selectedProduct.sales_count }}</div>
                  <div class="stat-desc">销量</div>
                </div>
              </div>
              <div class="detail-stat">
                <div class="stat-icon">💰</div>
                <div class="stat-info">
                  <div class="stat-num">￥{{ formatNumber(selectedProduct.sales_amount) }}</div>
                  <div class="stat-desc">销售额</div>
                </div>
              </div>
            </div>
            <div class="mini-chart" ref="miniChart"></div>
            <button class="full-detail-btn" @click="goToDetail(selectedProduct.sku_id)">
              查看完整分析 →
            </button>
          </div>
          <div class="card-body empty" v-else>
            <div class="empty-icon">📊</div>
            <div class="empty-text">点击左侧商品查看详情</div>
          </div>
        </div>

        <div class="cyber-card">
          <div class="card-header">
            <span class="card-title"><span class="title-icon">▣</span> 品类分布</span>
          </div>
          <div class="card-body">
            <div ref="categoryChart" class="chart-container"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import axios from 'axios'
import Papa from 'papaparse'

const router = useRouter()

const stats = reactive({
  totalProducts: 0,
  totalSales: 0,
  totalOrders: 0,
  avgPrice: 0
})

const products = ref([])
const selectedProduct = ref(null)
const searchQuery = ref('')
const selectedCategory = ref('')

const categoryChart = ref(null)
const miniChart = ref(null)
let myCategoryChart, myMiniChart

const formatNumber = (num) => {
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  return num?.toLocaleString() || '0'
}

const formatMoney = (num) => '￥' + formatNumber(num)

const getRankClass = (index) => {
  if (index === 0) return 'gold'
  if (index === 1) return 'silver'
  if (index === 2) return 'bronze'
  return ''
}

const availableCategories = computed(() => {
  const categories = new Set()
  products.value.forEach(p => {
    if (p.category) categories.add(p.category)
  })
  return Array.from(categories).sort()
})

const filteredProducts = computed(() => {
  let result = products.value
  
  // 按类别筛选
  if (selectedCategory.value) {
    result = result.filter(p => p.category === selectedCategory.value)
  }
  
  // 按关键词筛选
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(p => 
      p.sku_name.toLowerCase().includes(query) ||
      (p.category && p.category.toLowerCase().includes(query))
    )
  }
  
  return result
})

const selectProduct = (product) => {
  selectedProduct.value = product
  updateMiniChart(product)
}

const goToDetail = (id) => router.push(`/product/${id}`)

const updateMiniChart = (product) => {
  if (!myMiniChart) {
    myMiniChart = echarts.init(miniChart.value)
  }
  
  // 生成模拟7天数据
  const days = []
  const data = []
  for (let i = 6; i >= 0; i--) {
    const d = new Date()
    d.setDate(d.getDate() - i)
    days.push(`${d.getMonth() + 1}/${d.getDate()}`)
    data.push(Math.floor(Math.random() * 100 + 50))
  }

  myMiniChart.setOption({
    grid: { top: 10, bottom: 20, left: 30, right: 10 },
    xAxis: { 
      data: days, 
      axisLine: { lineStyle: { color: 'rgba(0,240,255,0.2)' } },
      axisLabel: { color: '#666', fontSize: 10 }
    },
    yAxis: { 
      show: false 
    },
    series: [{
      type: 'bar',
      data: data,
      itemStyle: { 
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#60a5fa' },
          { offset: 1, color: 'rgba(96,165,250,0.2)' }
        ])
      },
      barWidth: 12
    }]
  })
}

const loadData = async () => {
  const t = Date.now()
  
  try {
    // 加载Top20商品数据
    const res = await axios.get(`/data/top5.csv?t=${t}`)
    const csvText = res.data
    
    // 使用PapaParse解析CSV
    const parsed = Papa.parse(csvText, {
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
      console.error('❌ CSV文件格式错误: 缺少列', missingColumns)
      console.error('当前CSV列:', columns)
      console.error('期望的列:', requiredColumns)
      // 显示错误提示（可以添加UI提示）
      alert(`CSV文件格式错误: 缺少列 ${missingColumns.join(', ')}\n当前列: ${columns.join(', ')}`)
      return
    }
    
    // 验证数据并转换
    products.value = parsed.data.map((row, index) => {
      // 检查category是否为字符串且不是纯数字
      const category = row.category || '未知分类'
      if (!isNaN(category) && category.trim() !== '') {
        console.warn(`⚠️ 第${index + 1}行: category字段是数字 "${category}", 应该是类别名称`)
      }
      
      return {
        sku_id: parseInt(row.sku_id) || 0,
        sku_name: row.sku_name || '未知商品',
        category: category,  // 确保是字符串
        sales_count: parseInt(row.sales_num) || 0,
        sales_amount: parseFloat(row.sales_amount) || 0
      }
    }).filter(p => p.sku_id > 0)  // 过滤掉无效数据
    
    console.log(`✅ 成功加载 ${products.value.length} 个商品`)
    
    // 加载所有商品数量（从products_detail.json获取）
    try {
      const detailRes = await axios.get(`/data/products_detail.json?t=${t}`)
      const allProducts = detailRes.data
      stats.totalProducts = Object.keys(allProducts).length
      console.log(`✅ 商品总数: ${stats.totalProducts}`)
    } catch (e) {
      console.warn('⚠️ 无法加载products_detail.json, 使用Top20数量')
      stats.totalProducts = products.value.length
    }

    // 计算统计
    stats.totalSales = products.value.reduce((a, b) => a + b.sales_amount, 0)
    stats.totalOrders = products.value.reduce((a, b) => a + b.sales_count, 0)
    stats.avgPrice = stats.totalOrders > 0 ? stats.totalSales / stats.totalOrders : 0

    // 品类分布图（过滤掉数字类型的category）
    const categoryData = {}
    products.value.forEach(p => {
      // 如果category是纯数字，标记为未知分类
      const category = (typeof p.category === 'string' && !p.category.match(/^\d+$/)) 
        ? p.category 
        : '未知分类'
      categoryData[category] = (categoryData[category] || 0) + p.sales_amount
    })

    if (myCategoryChart) {
      myCategoryChart.setOption({
        tooltip: { trigger: 'item' },
        series: [{
          type: 'pie',
          radius: ['40%', '70%'],
          data: Object.entries(categoryData).map(([name, value]) => ({ name, value })),
          label: { color: '#ccc', fontSize: 11 },
          itemStyle: {
            borderColor: '#0a0e17',
            borderWidth: 2,
            color: (params) => {
              const colors = ['#60a5fa', '#3b82f6', '#93c5fd', '#60a5fa', '#3b82f6', '#93c5fd', '#60a5fa', '#3b82f6']
              return colors[params.dataIndex % colors.length]
            }
          }
        }]
      })
    }
  } catch (error) {
    console.error('数据加载失败:', error)
  }
}

onMounted(() => {
  setTimeout(() => {
    if (categoryChart.value) {
      myCategoryChart = echarts.init(categoryChart.value)
    }
    loadData()
  }, 300)
})
</script>

<style scoped>
.products-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stats-row {
  display: flex;
  gap: 20px;
  flex-shrink: 0;
}

.stat-card {
  flex: 1;
  padding: 20px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  text-align: center;
}

.stat-value {
  font-family: 'Orbitron', monospace;
  font-size: 24px;
  color: var(--accent);
  margin-bottom: 8px;
}

.stat-link {
  color: var(--accent);
  text-decoration: none;
  cursor: pointer;
  transition: all 0.3s;
}

.stat-link:hover {
  text-decoration: underline;
  opacity: 0.8;
}

.stat-label {
  font-size: 12px;
  color: var(--text-dim);
}

.content-area {
  flex: 1;
  display: flex;
  gap: 20px;
  overflow: hidden;
}

.left-panel {
  flex: 2;
  display: flex;
  flex-direction: column;
}

.right-panel {
  width: 350px;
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

.cyber-card.full-height {
  flex: 1;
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

.title-icon {
  margin-right: 8px;
}

.search-box {
  display: flex;
  gap: 10px;
}

.category-select {
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 4px;
  color: #fff;
  font-size: 12px;
  outline: none;
  cursor: pointer;
  min-width: 100px;
}

.category-select:focus {
  border-color: var(--accent);
}

.search-input {
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 4px;
  color: #fff;
  font-size: 12px;
  outline: none;
  min-width: 150px;
}

.search-input:focus {
  border-color: var(--accent);
}

.card-body {
  flex: 1;
  padding: 12px;
  overflow: auto;
}

.card-body.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--text-dim);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
  opacity: 0.5;
}

.empty-text {
  font-size: 14px;
}

/* 表格样式 */
.product-table {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.table-header {
  display: flex;
  padding: 12px;
  background: rgba(96, 165, 250, 0.1);
  border-radius: 4px;
  font-size: 12px;
  color: var(--accent);
  font-weight: 600;
}

.table-body {
  flex: 1;
  overflow-y: auto;
}

.table-row {
  display: flex;
  padding: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  cursor: pointer;
  transition: all 0.3s;
}

.table-row:hover {
  background: rgba(96, 165, 250, 0.05);
}

.table-row.selected {
  background: rgba(96, 165, 250, 0.1);
  border-left: 3px solid var(--accent);
}

.col {
  font-size: 13px;
}

.col.rank { width: 60px; }
.col.name { flex: 2; color: #fff; }
.col.category { width: 80px; color: var(--text-dim); }
.col.sales { width: 80px; color: var(--accent); }
.col.amount { width: 100px; color: var(--accent); }
.col.action { width: 60px; }

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.1);
  font-size: 12px;
  color: #888;
}

.rank-badge.gold { background: linear-gradient(135deg, #ffd700, #ff8c00); color: #000; }
.rank-badge.silver { background: linear-gradient(135deg, #c0c0c0, #808080); color: #000; }
.rank-badge.bronze { background: linear-gradient(135deg, #cd7f32, #8b4513); color: #fff; }

.detail-btn {
  padding: 4px 10px;
  background: transparent;
  border: 1px solid var(--accent);
  border-radius: 4px;
  color: var(--accent);
  font-size: 11px;
  cursor: pointer;
  transition: all 0.3s;
}

.detail-btn:hover {
  background: var(--accent);
  color: #000;
}

/* 详情面板 */
.detail-section {
  margin-bottom: 20px;
}

.detail-name {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
  margin-bottom: 8px;
}

.detail-category {
  font-size: 12px;
  color: var(--text-dim);
}

.detail-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.detail-stat {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 8px;
}

.stat-icon {
  font-size: 24px;
}

.stat-num {
  font-family: 'Orbitron', monospace;
  font-size: 18px;
  color: var(--accent);
}

.stat-desc {
  font-size: 11px;
  color: var(--text-dim);
}

.mini-chart {
  height: 120px;
  margin-bottom: 16px;
}

.full-detail-btn {
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, var(--accent), var(--accent));
  border: none;
  border-radius: 6px;
  color: #000;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.full-detail-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 20px rgba(96, 165, 250, 0.4);
}

.chart-container {
  height: 200px;
}
</style>




