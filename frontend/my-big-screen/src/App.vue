<template>
  <div class="cyber-app">
    <!-- 全局粒子背景 -->
    <div class="particle-bg">
      <div class="grid-lines"></div>
      <div class="scan-line"></div>
    </div>

    <!-- 顶部导航栏 -->
    <header class="cyber-header">
      <div class="logo-area">
        <div class="logo-glow"></div>
        <span class="logo-text">GMALL</span>
        <span class="logo-sub">NEURAL COMMAND CENTER</span>
      </div>
      
      <nav class="nav-menu">
        <router-link to="/" class="nav-item" :class="{ active: $route.path === '/' }">
          <span class="nav-icon">◈</span>
          <span class="nav-text">总览</span>
          <span class="nav-glow"></span>
        </router-link>
        <router-link to="/products" class="nav-item" :class="{ active: $route.path.startsWith('/product') }">
          <span class="nav-icon">◇</span>
          <span class="nav-text">商品</span>
          <span class="nav-glow"></span>
        </router-link>
        <router-link to="/users" class="nav-item" :class="{ active: $route.path === '/users' }">
          <span class="nav-icon">◆</span>
          <span class="nav-text">用户</span>
          <span class="nav-glow"></span>
        </router-link>
        <router-link to="/orders" class="nav-item" :class="{ active: $route.path === '/orders' }">
          <span class="nav-icon">▣</span>
          <span class="nav-text">订单</span>
          <span class="nav-glow"></span>
        </router-link>
        <router-link to="/ai-report" class="nav-item" :class="{ active: $route.path === '/ai-report' }">
          <span class="nav-icon">⬡</span>
          <span class="nav-text">AI洞察</span>
          <span class="nav-glow"></span>
        </router-link>
      </nav>

      <div class="header-right">
        <div class="time-display">
          <span class="time-label">SYSTEM TIME</span>
          <span class="time-value">{{ currentTime }}</span>
        </div>
        <div class="status-indicator">
          <span class="status-dot"></span>
          <span class="status-text">ONLINE</span>
        </div>
      </div>
    </header>

    <!-- 主内容区 -->
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="cyber-fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 底部状态栏 -->
    <footer class="cyber-footer">
      <div class="footer-left">
        <span class="footer-item">数据同步: {{ lastSync }}</span>
        <span class="footer-divider">|</span>
        <span class="footer-item">节点状态: <span class="status-ok">●</span> 正常</span>
      </div>
      <div class="footer-center">
        <span class="cyber-brand">[ GMALL BIGDATA ANALYTICS PLATFORM v2.0 ]</span>
      </div>
      <div class="footer-right">
        <span class="footer-item">数据范围: 2025-11-01 ~ 2025-11-30</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const currentTime = ref('')
const lastSync = ref('实时')

let timer = null

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    hour12: false,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style>
/* ========== 全局重置 ========== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* ========== 深色简约主题变量 ========== */
:root {
  --bg-primary: #0f0f0f;
  --bg-secondary: #1a1a1a;
  --bg-card: rgba(30, 30, 30, 0.8);
  --accent: #60a5fa;
  --accent-hover: #3b82f6;
  --text-primary: #e5e5e5;
  --text-secondary: #a3a3a3;
  --text-dim: #6b7280;
  --border: #2a2a2a;
  --border-light: rgba(255, 255, 255, 0.1);
}

/* ========== 字体 ========== */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;500;700&display=swap');

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Microsoft YaHei', sans-serif;
  background: var(--bg-primary);
  color: var(--text-primary);
}

/* ========== 主布局 ========== */
.cyber-app {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
}

/* ========== 简约背景 ========== */
.particle-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
  background: var(--bg-primary);
}

.grid-lines {
  position: absolute;
  width: 100%;
  height: 100%;
  background-image: 
    linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
  background-size: 40px 40px;
  opacity: 0.5;
}

.scan-line {
  display: none; /* 移除扫描线 */
}

/* ========== 顶部导航 ========== */
.cyber-header {
  position: relative;
  z-index: 100;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(20px);
}

.logo-area {
  display: flex;
  align-items: baseline;
  gap: 12px;
  position: relative;
}

.logo-glow {
  display: none; /* 移除发光效果 */
}

.logo-text {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 1px;
}

.logo-sub {
  font-size: 11px;
  color: var(--text-dim);
  letter-spacing: 1px;
  text-transform: uppercase;
  margin-left: 8px;
}

/* 导航菜单 */
.nav-menu {
  display: flex;
  gap: 8px;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  text-decoration: none;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  border-radius: 6px;
  transition: all 0.2s ease;
  background: transparent;
}

.nav-item:hover {
  color: var(--text-primary);
  background: var(--bg-card);
  transform: translateY(-1px);
}

.nav-item.active {
  color: var(--accent);
  background: var(--bg-card);
  font-weight: 600;
}

.nav-item.active .nav-icon {
  color: var(--accent);
}

.nav-icon {
  font-size: 12px;
  color: inherit;
}

.nav-glow {
  display: none; /* 移除底部发光条 */
}

/* 右侧信息 */
.header-right {
  display: flex;
  align-items: center;
  gap: 30px;
}

.time-display {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.time-label {
  font-size: 10px;
  color: var(--cyber-text-dim);
  letter-spacing: 2px;
}

.time-value {
  font-family: 'Courier New', monospace;
  font-size: 13px;
  color: var(--text-primary);
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 6px;
}

.status-dot {
  width: 6px;
  height: 6px;
  background: var(--accent);
  border-radius: 50%;
  animation: statusBlink 2s ease-in-out infinite;
}

@keyframes statusBlink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.status-text {
  font-size: 11px;
  color: var(--text-secondary);
  font-weight: 500;
}

/* ========== 主内容区 ========== */
.main-content {
  flex: 1;
  position: relative;
  z-index: 10;
  overflow: hidden;
  padding: 20px;
}

/* 页面切换动画 - 参考haowallpaper.com的平滑过渡 */
.cyber-fade-enter-active,
.cyber-fade-leave-active {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.cyber-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.cyber-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* ========== 底部状态栏 ========== */
.cyber-footer {
  position: relative;
  z-index: 100;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border);
  font-size: 12px;
}

.footer-left, .footer-right {
  display: flex;
  align-items: center;
  gap: 16px;
  color: var(--text-dim);
}

.footer-divider {
  color: var(--border);
}

.footer-center {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
}

.cyber-brand {
  font-size: 11px;
  color: var(--text-dim);
  letter-spacing: 0.5px;
}

.status-ok {
  color: var(--accent);
  font-size: 8px;
}

/* ========== 滚动条美化 ========== */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: var(--bg-secondary);
}

::-webkit-scrollbar-thumb {
  background: var(--border);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--accent);
}
</style>
