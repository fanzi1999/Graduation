import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    meta: { title: '总览仪表盘' }
  },
  {
    path: '/products',
    name: 'Products',
    component: () => import('../views/Products.vue'),
    meta: { title: '商品分析中心' }
  },
  {
    path: '/products/all',
    name: 'AllProducts',
    component: () => import('../views/AllProducts.vue'),
    meta: { title: '全部商品列表' }
  },
  {
    path: '/product/:id',
    name: 'ProductDetail',
    component: () => import('../views/ProductDetail.vue'),
    meta: { title: '商品详情' }
  },
  {
    path: '/users',
    name: 'Users',
    component: () => import('../views/Users.vue'),
    meta: { title: '用户洞察中心' }
  },
  {
    path: '/orders',
    name: 'Orders',
    component: () => import('../views/Orders.vue'),
    meta: { title: '订单追踪系统' }
  },
  {
    path: '/ai-report',
    name: 'AiReport',
    component: () => import('../views/AiReport.vue'),
    meta: { title: 'AI智能分析' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = `Gmall | ${to.meta.title || '数据指挥舱'}`
  next()
})

export default router




