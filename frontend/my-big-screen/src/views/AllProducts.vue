<template>
  <div class="all-products-page">
    <!-- 顶部标题 -->
    <div class="page-header">
      <button class="back-btn" @click="goBack">← 返回商品排行</button>
      <h2 class="page-title">全部商品列表</h2>
      <div class="search-box">
        <input v-model="searchQuery" placeholder="搜索商品..." class="search-input" />
        <select v-model="selectedCategory" class="category-select">
          <option value="">全部类别</option>
          <option v-for="cat in availableCategories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
      </div>
    </div>

    <!-- 商品列表 -->
    <div class="products-grid">
      <div 
        v-for="product in filteredProducts" 
        :key="product.sku_id"
        class="product-card"
        @click="goToDetail(product.sku_id)"
      >
        <div class="product-image">
          <div class="image-placeholder">{{ product.sku_name?.charAt(0) || '?' }}</div>
        </div>
        <div class="product-info">
          <div class="product-name">{{ product.sku_name }}</div>
          <div class="product-category">{{ product.category }}</div>
          <div class="product-price">￥{{ formatNumber(product.price) }}</div>
          <div class="product-stats">
            <span class="stat-item">销量: {{ formatNumber(product.sales_count) }}</span>
            <span class="stat-item">销售额: ￥{{ formatNumber(product.sales_amount) }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="filteredProducts.length === 0" class="empty-state">
      <div class="empty-icon">📦</div>
      <div class="empty-text">没有找到商品</div>
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="totalPages > 1">
      <button @click="prevPage" :disabled="currentPage === 1" class="page-btn">上一页</button>
      <span class="page-info">第 {{ currentPage }} / {{ totalPages }} 页，共 {{ totalProducts }} 个商品</span>
      <button @click="nextPage" :disabled="currentPage === totalPages" class="page-btn">下一页</button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const allProducts = ref([])
const searchQuery = ref('')
const selectedCategory = ref('')
const currentPage = ref(1)
const pageSize = ref(50)

const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  return num.toLocaleString()
}

const goBack = () => router.push('/products')
const goToDetail = (id) => router.push(`/product/${id}`)

const availableCategories = computed(() => {
  const categories = new Set()
  allProducts.value.forEach(p => {
    if (p.category) categories.add(p.category)
  })
  return Array.from(categories).sort()
})

const filteredProducts = computed(() => {
  let result = allProducts.value
  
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
  
  // 分页
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return result.slice(start, end)
})

const totalProducts = computed(() => {
  let result = allProducts.value
  if (selectedCategory.value) {
    result = result.filter(p => p.category === selectedCategory.value)
  }
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(p => 
      p.sku_name.toLowerCase().includes(query) ||
      (p.category && p.category.toLowerCase().includes(query))
    )
  }
  return result.length
})

const totalPages = computed(() => {
  return Math.ceil(totalProducts.value / pageSize.value)
})

const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
    window.scrollTo(0, 0)
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
    window.scrollTo(0, 0)
  }
}

const loadData = async () => {
  try {
    const t = Date.now()
    const res = await axios.get(`/data/products_detail.json?t=${t}`)
    const data = res.data
    
    // 转换为数组
    allProducts.value = Object.values(data).sort((a, b) => {
      // 按销售额排序
      return (b.sales_amount || 0) - (a.sales_amount || 0)
    })
    
    console.log(`加载了 ${allProducts.value.length} 个商品`)
  } catch (error) {
    console.error('加载商品数据失败:', error)
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.all-products-page {
  height: 100%;
  overflow-y: auto;
  padding: 20px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.back-btn {
  padding: 8px 16px;
  background: transparent;
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--accent);
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
}

.back-btn:hover {
  background: rgba(96, 165, 250, 0.1);
  border-color: var(--accent);
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #fff;
  margin: 0;
}

.search-box {
  display: flex;
  gap: 12px;
}

.search-input {
  padding: 8px 16px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: #fff;
  font-size: 14px;
  outline: none;
  min-width: 200px;
}

.search-input:focus {
  border-color: var(--accent);
}

.category-select {
  padding: 8px 16px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: #fff;
  font-size: 14px;
  outline: none;
  cursor: pointer;
  min-width: 120px;
}

.category-select:focus {
  border-color: var(--accent);
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.product-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.product-card:hover {
  border-color: var(--accent);
  background: rgba(96, 165, 250, 0.05);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}

.product-image {
  width: 100%;
  height: 180px;
  background: rgba(96, 165, 250, 0.1);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12px;
}

.image-placeholder {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: var(--accent);
  color: #000;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
  font-weight: 700;
}

.product-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.product-name {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.product-category {
  font-size: 12px;
  color: var(--text-dim);
}

.product-price {
  font-size: 20px;
  font-weight: 700;
  color: var(--accent);
}

.product-stats {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: var(--text-dim);
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.stat-item {
  display: block;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  color: var(--text-dim);
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-text {
  font-size: 16px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 32px;
  padding: 20px;
}

.page-btn {
  padding: 8px 20px;
  background: transparent;
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--accent);
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
}

.page-btn:hover:not(:disabled) {
  background: rgba(96, 165, 250, 0.1);
  border-color: var(--accent);
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-size: 14px;
  color: var(--text-dim);
}
</style>
