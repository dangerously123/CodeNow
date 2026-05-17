<template>
  <div class="home">
    <div class="welcome-section">
    <div class="welcome-content">
      <h1 class="welcome-title">
        <span class="welcome-icon">{{ roleIcon }}</span>
        {{ roleTitle }}
      </h1>
      <p class="welcome-subtitle">欢迎回来，{{ currentUser?.nickname || '管理员' }}！这是您的工作数据概览</p>
      <div class="welcome-actions">
        <div v-if="updateIndicator" class="update-notification">
          <el-badge :value="'新'" class="notification-badge" />
          <span>数据已更新</span>
        </div>
        <el-button 
          type="text" 
          size="small" 
          @click="handleRefresh"
          :loading="isLoading"
          class="refresh-btn"
        >
          <el-icon><RefreshLeft /></el-icon>
          刷新数据
        </el-button>
      </div>
    </div>
  </div>

    <div v-if="isLoading" class="loading-overlay">
      <el-spinner size="large" />
      <span>加载中...</span>
    </div>

    <template v-if="currentRole === 'kitchen'">
      <div class="dashboard-cards kitchen-layout">
        <div 
          class="dashboard-card order-card" 
          :class="{ 'highlight-update': updatedModules.includes('orders') }"
        >
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><ShoppingCart /></el-icon>
              <h3>实时订单</h3>
              <span v-if="orderStats.pending > 0" class="alert-badge">{{ orderStats.pending }}</span>
            </div>
            <el-button type="primary" size="small" @click="goToOrders" class="action-btn">
              <el-icon><ShoppingCart /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ orderStats.total || 0 }}</div>
                <div class="stat-label">今日订单</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ orderStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ orderStats.pending || 0 }}</div>
                <div class="stat-label">待处理</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ orderStats.revenue || '¥0' }}</div>
                <div class="stat-label">营业额</div>
              </div>
            </div>
          </div>
        </div>

        <div 
          class="dashboard-card safety-card" 
          :class="{ 'highlight-update': updatedModules.includes('foodSafety') }"
        >
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Lock /></el-icon>
              <h3>食品安全</h3>
              <span v-if="safetyStats.passRate < 100" class="alert-badge warning">{{ safetyStats.passRate }}%</span>
            </div>
            <el-button type="primary" size="small" @click="goToFoodSafety" class="action-btn">
              <el-icon><Lock /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ safetyStats.inspection || 0 }}</div>
                <div class="stat-label">检测报告</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ safetyStats.sample || 0 }}</div>
                <div class="stat-label">留样记录</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ safetyStats.trace || 0 }}</div>
                <div class="stat-label">溯源记录</div>
              </div>
              <div class="stat-item">
                <div class="stat-number" :class="getSafetyClass(safetyStats.passRate)">{{ safetyStats.passRate || 0 }}%</div>
                <div class="stat-label">合格率</div>
              </div>
            </div>
            <div class="compliance-section">
              <div class="compliance-item">
                <span class="compliance-label">操作规范合规率</span>
                <div class="compliance-bar">
                  <div class="compliance-fill" :style="{ width: safetyStats.complianceRate + '%' }"></div>
                </div>
                <span class="compliance-value">{{ safetyStats.complianceRate }}%</span>
              </div>
            </div>
          </div>
        </div>

        <div class="dashboard-card dish-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><TakeawayBox /></el-icon>
              <h3>菜品管理</h3>
            </div>
            <el-button type="primary" size="small" @click="goToDishes" class="action-btn">
              <el-icon><TakeawayBox /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ dishStats.total || 0 }}</div>
                <div class="stat-label">菜品总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ dishStats.selling || 0 }}</div>
                <div class="stat-label">在售</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ dishStats.stop || 0 }}</div>
                <div class="stat-label">停售</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ dishStats.category || 0 }}</div>
                <div class="stat-label">分类数</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="recent-section">
        <div class="section-header">
          <h2>
            <el-icon class="section-icon"><ShoppingCart /></el-icon>
            待处理订单
            <span v-if="recentOrders.filter(o => o.status === 'pending').length > 0" class="alert-badge">{{ recentOrders.filter(o => o.status === 'pending').length }}</span>
          </h2>
          <el-button type="primary" @click="goToOrders" class="section-btn">
            <el-icon><Plus /></el-icon> 全部订单
          </el-button>
        </div>
        <div class="recent-table">
          <el-table 
            :data="recentOrders" 
            style="width: 100%" 
            v-loading="loading" 
            class="tech-table"
            :row-class-name="getOrderRowClass"
          >
            <el-table-column prop="order_no" label="订单编号" width="150" />
            <el-table-column prop="created_at_display" label="下单时间" width="150" />
            <el-table-column label="订单内容" width="200">
              <template #default="{ row }">
                <div class="order-items">
                  <div v-for="(item, index) in row.items" :key="index" class="order-item">
                    {{ item.dish_name }} x{{ item.quantity }}
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="total_amount" label="金额" width="100">
              <template #default="{ row }">
                <span class="amount">¥{{ row.total_amount }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="status_display" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getOrderStatusType(row.status)" class="status-tag">
                  {{ row.status_display }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button 
                  v-if="row.status === 'pending'"
                  type="primary" 
                  size="small" 
                  @click="acceptOrder(row)" 
                  class="tech-btn"
                >
                  <el-icon><Check /></el-icon> 接单
                </el-button>
                <el-button 
                  v-else-if="row.status === 'accepted'"
                  type="success" 
                  size="small" 
                  @click="startCooking(row)" 
                  class="tech-btn"
                >
                  <el-icon><Check /></el-icon> 开始制作
                </el-button>
                <el-button 
                  v-else-if="row.status === 'cooking'"
                  type="success" 
                  size="small" 
                  @click="completeOrder(row)" 
                  class="tech-btn"
                >
                  <el-icon><Check /></el-icon> 完成
                </el-button>
                <span v-else class="processed">已完成</span>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="recentOrders.length === 0" class="empty-recent">
            <el-empty description="暂无待处理订单" image-size="100" />
          </div>
        </div>
      </div>
    </template>

    <template v-else-if="currentRole === 'reception'">
      <div class="dashboard-cards reception-layout">
        <div 
          class="dashboard-card ticket-card" 
          :class="{ 'highlight-update': updatedModules.includes('tickets') }"
        >
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Ticket /></el-icon>
              <h3>报修工单</h3>
              <span v-if="ticketStats.pending > 0" class="alert-badge">{{ ticketStats.pending }}</span>
            </div>
            <el-button type="primary" size="small" @click="goToDispatch" class="action-btn">
              <el-icon><Management /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ ticketStats.total || 0 }}</div>
                <div class="stat-label">总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ ticketStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ ticketStats.pending || 0 }}</div>
                <div class="stat-label">待处理</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ ticketStats.completionRate || 0 }}%</div>
                <div class="stat-label">完成率</div>
              </div>
            </div>
            <div class="mini-chart">
              <div class="chart-title">响应时效</div>
              <div class="chart-bars">
                <div class="bar-item">
                  <span class="bar-label">今日</span>
                  <div class="bar-container">
                    <div class="bar-fill success" :style="{ height: ticketResponseTime.today + '%' }"></div>
                  </div>
                  <span class="bar-value">{{ ticketResponseTime.today }}分钟</span>
                </div>
                <div class="bar-item">
                  <span class="bar-label">本周</span>
                  <div class="bar-container">
                    <div class="bar-fill primary" :style="{ height: ticketResponseTime.week + '%' }"></div>
                  </div>
                  <span class="bar-value">{{ ticketResponseTime.week }}分钟</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div 
          class="dashboard-card feedback-card" 
          :class="{ 'highlight-update': updatedModules.includes('maintenance') }"
        >
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Tools /></el-icon>
              <h3>物业维修</h3>
            </div>
            <el-button type="primary" size="small" @click="goToFeedback" class="action-btn">
              <el-icon><Tools /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ maintenanceStats.total || 0 }}</div>
                <div class="stat-label">总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ maintenanceStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ maintenanceStats.pending || 0 }}</div>
                <div class="stat-label">未完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ maintenanceStats.satisfaction || 0 }}%</div>
                <div class="stat-label">满意度</div>
              </div>
            </div>
            <div class="mini-chart">
              <div class="chart-title">维修类型分布</div>
              <div class="pie-chart">
                <div 
                  v-for="(item, index) in maintenanceTypeDistribution" 
                  :key="index"
                  class="pie-slice"
                  :style="{ 
                    background: `conic-gradient(${item.color} 0deg, ${item.color} ${item.degrees}deg, transparent ${item.degrees}deg)` 
                  }"
                ></div>
                <div class="pie-center">{{ maintenanceStats.completionRate }}%</div>
              </div>
              <div class="pie-legend">
                <div v-for="(item, index) in maintenanceTypeDistribution" :key="index" class="legend-item">
                  <span class="legend-color" :style="{ background: item.color }"></span>
                  <span class="legend-text">{{ item.name }} {{ item.percentage }}%</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div 
          class="dashboard-card reservation-card" 
          :class="{ 'highlight-update': updatedModules.includes('reservations') }"
        >
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Calendar /></el-icon>
              <h3>预约管理</h3>
            </div>
            <el-button type="primary" size="small" @click="goToReservation" class="action-btn">
              <el-icon><Calendar /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ reservationStats.todayCount || 0 }}</div>
                <div class="stat-label">今日预约</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ reservationStats.peakHours || '12-14' }}</div>
                <div class="stat-label">峰值时段</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ reservationStats.changes || 0 }}</div>
                <div class="stat-label">变更记录</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ reservationStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
            </div>
            <div class="mini-chart">
              <div class="chart-title">时段分布</div>
              <div class="time-distribution">
                <div 
                  v-for="(hour, index) in hourlyReservationData" 
                  :key="index"
                  class="hour-bar"
                  :style="{ height: hour.count + '%' }"
                  :title="`${hour.time}: ${hour.count}个预约`"
                >
                  <span class="hour-label">{{ hour.time }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="dashboard-card service-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Message /></el-icon>
              <h3>客户服务</h3>
            </div>
            <el-button type="primary" size="small" @click="goToFeedback" class="action-btn">
              <el-icon><Message /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ serviceStats.total || 0 }}</div>
                <div class="stat-label">反馈总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ serviceStats.resolved || 0 }}</div>
                <div class="stat-label">已处理</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ serviceStats.pending || 0 }}</div>
                <div class="stat-label">待处理</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ serviceStats.rate || 0 }}%</div>
                <div class="stat-label">满意度</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="recent-section">
        <div class="section-header">
          <h2>
            <el-icon class="section-icon"><Ticket /></el-icon>
            待处理工单
            <span v-if="recentTickets.filter(t => t.status === 'pending' || t.status === 'submitted').length > 0" class="alert-badge">{{ recentTickets.filter(t => t.status === 'pending' || t.status === 'submitted').length }}</span>
          </h2>
          <el-button type="primary" @click="goToDispatch" class="section-btn">
            <el-icon><Plus /></el-icon> 派单
          </el-button>
        </div>
        <div class="recent-table">
          <el-table 
            :data="recentTickets" 
            style="width: 100%" 
            v-loading="loading" 
            class="tech-table"
            :row-class-name="tableRowClassName"
          >
            <el-table-column prop="feedback_no" label="工单编号" width="120" />
            <el-table-column prop="title" label="工单标题" />
            <el-table-column prop="type_display" label="报修类型" width="100" />
            <el-table-column prop="status_display" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" class="status-tag">
                  {{ row.status_display }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at_display" label="创建时间" width="180" />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click="viewTicket(row.id)" 
                  class="tech-btn"
                >
                  <el-icon><View /></el-icon> 查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="recentTickets.length === 0" class="empty-recent">
            <el-empty description="暂无待处理工单" image-size="100">
              <el-button type="primary" @click="goToDispatch">
                <el-icon><Plus /></el-icon> 创建工单
              </el-button>
            </el-empty>
          </div>
        </div>
      </div>
    </template>

    <template v-else-if="currentRole === 'admin'">
      <div class="dashboard-cards admin-layout">
        <div class="dashboard-card ticket-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Ticket /></el-icon>
              <h3>报修工单</h3>
            </div>
            <el-button type="primary" size="small" @click="goToDispatch" class="action-btn">
              <el-icon><Management /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ ticketStats.total || 0 }}</div>
                <div class="stat-label">总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ ticketStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ ticketStats.pending || 0 }}</div>
                <div class="stat-label">未完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ ticketStats.completionRate || 0 }}%</div>
                <div class="stat-label">完成率</div>
              </div>
            </div>
          </div>
        </div>

        <div class="dashboard-card feedback-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Tools /></el-icon>
              <h3>物业维修</h3>
            </div>
            <el-button type="primary" size="small" @click="goToFeedback" class="action-btn">
              <el-icon><Tools /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ feedbackStats.total || 0 }}</div>
                <div class="stat-label">总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ feedbackStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ feedbackStats.pending || 0 }}</div>
                <div class="stat-label">未完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ feedbackStats.completionRate || 0 }}%</div>
                <div class="stat-label">完成率</div>
              </div>
            </div>
          </div>
        </div>

        <div class="dashboard-card reservation-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><Calendar /></el-icon>
              <h3>预约管理</h3>
            </div>
            <el-button type="primary" size="small" @click="goToReservation" class="action-btn">
              <el-icon><Clock /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ adminReservationStats.total || 0 }}</div>
                <div class="stat-label">总数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ adminReservationStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ adminReservationStats.pending || 0 }}</div>
                <div class="stat-label">未完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ adminReservationStats.completionRate || 0 }}%</div>
                <div class="stat-label">完成率</div>
              </div>
            </div>
          </div>
        </div>

        <div class="dashboard-card order-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><ShoppingCart /></el-icon>
              <h3>餐厅订单</h3>
            </div>
            <el-button type="primary" size="small" @click="goToOrders" class="action-btn">
              <el-icon><ShoppingCart /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ adminOrderStats.total || 0 }}</div>
                <div class="stat-label">订单数</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ adminOrderStats.completed || 0 }}</div>
                <div class="stat-label">已完成</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ adminOrderStats.pending || 0 }}</div>
                <div class="stat-label">待处理</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ adminOrderStats.revenue || '¥0' }}</div>
                <div class="stat-label">营业额</div>
              </div>
            </div>
          </div>
        </div>

        <div class="dashboard-card user-card">
          <div class="card-header">
            <div class="card-title">
              <el-icon class="card-icon"><User /></el-icon>
              <h3>用户统计</h3>
            </div>
            <el-button type="primary" size="small" @click="goToAccount" class="action-btn">
              <el-icon><User /></el-icon> 管理
            </el-button>
          </div>
          <div class="card-body">
            <div class="stats-grid">
              <div class="stat-item">
                <div class="stat-number">{{ userStats.total || 0 }}</div>
                <div class="stat-label">总用户</div>
              </div>
              <div class="stat-item">
                <div class="stat-number success">{{ userStats.active || 0 }}</div>
                <div class="stat-label">活跃用户</div>
              </div>
              <div class="stat-item">
                <div class="stat-number warning">{{ userStats.resident || 0 }}</div>
                <div class="stat-label">住户</div>
              </div>
              <div class="stat-item">
                <div class="stat-number">{{ userStats.staff || 0 }}</div>
                <div class="stat-label">员工</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="recent-section">
        <div class="section-header">
          <h2>
            <el-icon class="section-icon"><Ticket /></el-icon>
            最近工单
          </h2>
          <el-button type="primary" @click="goToDispatch" class="section-btn">
            <el-icon><Plus /></el-icon> 派单
          </el-button>
        </div>
        <div class="recent-table">
          <el-table 
            :data="recentTickets" 
            style="width: 100%" 
            v-loading="loading" 
            class="tech-table"
            :row-class-name="tableRowClassName"
          >
            <el-table-column prop="feedback_no" label="工单编号" width="120" />
            <el-table-column prop="title" label="工单标题" />
            <el-table-column prop="type_display" label="报修类型" width="100" />
            <el-table-column label="详细位置" width="200">
              <template #default="{ row }">
                <div class="location-info">
                  <div class="location-main">{{ row.location_display || '未填写' }}</div>
                  <div v-if="row.building || row.room" class="location-detail">
                    {{ row.building || '' }} {{ row.room || '' }}
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="问题描述" show-overflow-tooltip />
            <el-table-column label="联系电话" width="120">
              <template #default="{ row }">
                <div class="phone-number">{{ row.contact_phone || '未填写' }}</div>
              </template>
            </el-table-column>
            <el-table-column label="优先级" width="80">
              <template #default="{ row }">
                <el-tag :type="getPriorityType(row.priority)" class="priority-tag">
                  {{ getPriorityText(row.priority) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status_display" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" class="status-tag">
                  {{ row.status_display }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at_display" label="创建时间" width="180" />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click="viewTicket(row.id)" 
                  class="tech-btn"
                >
                  <el-icon><View /></el-icon> 查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="recentTickets.length === 0" class="empty-recent">
            <el-empty description="暂无最近工单" image-size="100">
              <el-button type="primary" @click="goToDispatch">
                <el-icon><Plus /></el-icon> 创建工单
              </el-button>
            </el-empty>
          </div>
        </div>
      </div>
    </template>

    <el-dialog
      v-model="detailDialogVisible"
      title="工单详情"
      width="520px"
      :fullscreen="false"
      destroy-on-close
      :close-on-click-modal="false"
      class="tech-dialog compact-dialog"
    >
      <div v-loading="loadingDetail" class="dialog-content">
        <div class="detail-section">
          <h4 class="section-title">基本信息</h4>
          <div class="info-grid">
            <div class="info-item">
              <label>工单编号</label>
              <span>{{ ticketDetail.feedback_no || '-' }}</span>
            </div>
            <div class="info-item">
              <label>工单标题</label>
              <span>{{ ticketDetail.title || '-' }}</span>
            </div>
            <div class="info-item">
              <label>报修类型</label>
              <span>{{ ticketDetail.type_display || '-' }}</span>
            </div>
            <div class="info-item">
              <label>详细位置</label>
              <span>{{ ticketDetail.location_display || '-' }}</span>
            </div>
            <div class="info-item full-width">
              <label>问题描述</label>
              <span class="text-content">{{ ticketDetail.description || '-' }}</span>
            </div>
            <div class="info-item">
              <label>联系电话</label>
              <span>{{ ticketDetail.contact_phone || '-' }}</span>
            </div>
            <div class="info-item">
              <label>优先级</label>
              <el-tag :type="getPriorityType(ticketDetail.priority)" size="small">{{ getPriorityText(ticketDetail.priority) }}</el-tag>
            </div>
            <div class="info-item">
              <label>状态</label>
              <el-tag :type="getStatusType(ticketDetail.status)" size="small">{{ ticketDetail.status_display || '-' }}</el-tag>
            </div>
            <div class="info-item">
              <label>创建时间</label>
              <span>{{ ticketDetail.created_at_display || '-' }}</span>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <h4 class="section-title">处理流程</h4>
          <div class="mini-timeline">
            <div 
              v-for="(item, index) in timelineData" 
              :key="index" 
              class="timeline-item"
            >
              <div class="timeline-dot" :class="getTimelineType(item.status, ticketDetail.status)"></div>
              <div class="timeline-body">
                <div class="timeline-title">{{ item.title }}</div>
                <div class="timeline-desc">{{ item.description }}</div>
                <div class="timeline-meta">{{ item.timestamp }} <span v-if="item.operator">| {{ item.operator }}</span></div>
              </div>
            </div>
            <div v-if="timelineData.length === 0" class="empty-timeline">
              <el-empty description="暂无处理记录" :image-size="40" />
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailDialogVisible = false" class="compact-btn">关闭</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>import { ref, onMounted, computed, onUnmounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { Plus, Ticket, Calendar, Management, Message, Clock, Timer, User, Tools, Check, Close, RefreshLeft, View, ShoppingCart, ShoppingBag, TakeawayBox, Lock } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { api } from '../utils/api';
import { dataManager } from '../utils/dataManager';
import { roleDashboardConfig, ROLES } from '../config/roleConfig';
const router = useRouter();
const loading = ref(false);
const isLoading = ref(false);
const currentUser = ref(null);
const updateIndicator = ref(false);
const updatedModules = ref([]);
const currentRole = computed(() => {
 return currentUser.value?.role || 'admin';
});
const roleTitle = computed(() => {
 const config = roleDashboardConfig[currentRole.value];
 return config?.title || '工作台';
});
const roleIcon = computed(() => {
 const config = roleDashboardConfig[currentRole.value];
 return config?.icon || '📊';
});
const ticketStats = ref({
 total: 0,
 completed: 0,
 pending: 0,
 completionRate: 0
});
const ticketResponseTime = ref({
 today: 15,
 week: 22
});
const feedbackStats = ref({
 total: 0,
 completed: 0,
 pending: 0,
 completionRate: 0
});
const adminReservationStats = ref({
 total: 0,
 completed: 0,
 pending: 0,
 completionRate: 0
});
const adminOrderStats = ref({
 total: 0,
 completed: 0,
 pending: 0,
 revenue: '¥0'
});
const reservationStats = ref({
 todayCount: 0,
 peakHours: '',
 changes: 0,
 completed: 0
});
const maintenanceStats = ref({
 total: 0,
 completed: 0,
 pending: 0,
 satisfaction: 0,
 completionRate: 0
});
const maintenanceTypeDistribution = ref([
 { name: '水电', percentage: 35, color: '#4facfe', degrees: 126 },
 { name: '家电', percentage: 25, color: '#43e97b', degrees: 90 },
 { name: '门窗', percentage: 20, color: '#fa709a', degrees: 72 },
 { name: '其他', percentage: 20, color: '#a8edea', degrees: 72 }
]);
const hourlyReservationData = ref([
 { time: '8:00', count: 20 },
 { time: '10:00', count: 45 },
 { time: '12:00', count: 85 },
 { time: '14:00', count: 60 },
 { time: '16:00', count: 35 },
 { time: '18:00', count: 75 },
 { time: '20:00', count: 50 },
 { time: '22:00', count: 15 }
]);
const serviceStats = ref({
 total: 0,
 resolved: 0,
 pending: 0,
 rate: 0
});
const orderStats = ref({
 total: 0,
 completed: 0,
 pending: 0,
 revenue: '¥0'
});
const userStats = ref({
 total: 0,
 active: 0,
 resident: 0,
 staff: 0
});
const dishStats = ref({
 total: 0,
 selling: 0,
 stop: 0,
 category: 0
});
const safetyStats = ref({
 inspection: 0,
 sample: 0,
 trace: 0,
 passRate: 0,
 complianceRate: 0
});
const recentTickets = ref([]);
const recentOrders = ref([]);
const detailDialogVisible = ref(false);
const loadingDetail = ref(false);
const ticketDetail = ref({});
const timelineData = ref([]);
const pollingIntervalId = ref(null);
const getStatusType = (status) => {
 switch (status) {
 case 'submitted':
 case 'pending_review':
 return 'warning';
 case 'assigned':
 case 'processing':
 case 'confirmed':
 case 'accepted':
 case 'cooking':
 return 'primary';
 case 'completed':
 case 'resolved':
 case 'closed':
 return 'success';
 case 'rejected':
 case 'rework':
 case 'cancelled':
 return 'danger';
 default:
 return '';
 }
};
const getPriorityType = (priority) => {
 switch (priority) {
 case 'high':
 return 'danger';
 case 'medium':
 return 'warning';
 case 'low':
 return 'success';
 default:
 return '';
 }
};
const getPriorityText = (priority) => {
 switch (priority) {
 case 'high':
 return '高';
 case 'medium':
 return '中';
 case 'low':
 return '低';
 default:
 return '中';
 }
};
const getOrderStatusType = (status) => {
 switch (status) {
 case 'pending':
 return 'warning';
 case 'accepted':
 case 'confirmed':
 return 'primary';
 case 'cooking':
 return 'info';
 case 'completed':
 return 'success';
 case 'cancelled':
 return 'danger';
 default:
 return '';
 }
};
const getSafetyClass = (rate) => {
 if (rate >= 90)
 return 'success';
 if (rate >= 70)
 return 'warning';
 return 'danger';
};
const tableRowClassName = ({ row, rowIndex }) => {
 return rowIndex % 2 === 0 ? 'even-row' : 'odd-row';
};
const getOrderRowClass = ({ row }) => {
 if (row.status === 'pending')
 return 'priority-row';
 if (row.status === 'cooking')
 return 'processing-row';
 return row.rowIndex % 2 === 0 ? 'even-row' : 'odd-row';
};
const formatTime = (timeString) => {
 if (!timeString)
 return '';
 try {
 const date = new Date(timeString);
 if (isNaN(date.getTime())) {
 return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
 }
 return date.toLocaleString('zh-CN', {
 year: 'numeric',
 month: '2-digit',
 day: '2-digit',
 hour: '2-digit',
 minute: '2-digit',
 second: '2-digit',
 hour12: false,
 timeZone: 'Asia/Shanghai'
 });
 } catch {
 return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
 }
};
const getTimelineType = (status, currentStatus) => {
 const statusOrder = ['submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework'];
 const currentIndex = statusOrder.indexOf(currentStatus);
 const statusIndex = statusOrder.indexOf(status);
 if (statusIndex > currentIndex) {
 return '';
 }
 switch (status) {
 case 'submitted':
 return 'success';
 case 'assigned':
 return 'primary';
 case 'processing':
 return 'warning';
 case 'completed':
 return 'success';
 case 'rejected':
 return 'danger';
 case 'rework':
 return 'warning';
 case 'pending_review':
 return 'warning';
 default:
 return 'info';
 }
};
const getTimelineIcon = (status, currentStatus) => {
 const statusOrder = ['submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework'];
 const currentIndex = statusOrder.indexOf(currentStatus);
 const statusIndex = statusOrder.indexOf(status);
 if (statusIndex > currentIndex) {
 return 'Timer';
 }
 switch (status) {
 case 'submitted':
 return 'Timer';
 case 'assigned':
 return 'User';
 case 'processing':
 return 'Tools';
 case 'completed':
 return 'Check';
 case 'rejected':
 return 'Close';
 case 'rework':
 return 'RefreshLeft';
 case 'pending_review':
 return 'View';
 default:
 return 'Timer';
 }
};
const fetchKitchenData = async () => {
 try {
 const [orders, dishes, reports, samples, traces] = await Promise.all([
 api.restaurant.orders.getAllOrders({ limit: 100 }).catch(() => ({ items: [] })),
 api.restaurant.dishes.getAllDishes({ limit: 100 }).catch(() => ({ items: [] })),
 api.foodSafety.getReports({ limit: 50 }).catch(() => ({ items: [] })),
 api.foodSafety.getSamples({ limit: 50 }).catch(() => ({ items: [] })),
 api.foodSafety.getTraces({ limit: 50 }).catch(() => ({ items: [] }))
 ]);
 const orderList = orders.items || orders || [];
 const totalOrders = orderList.length;
 const completedOrders = orderList.filter(o => o.status === 'completed').length;
 const pendingOrders = orderList.filter(o => o.status === 'pending').length;
 const totalRevenue = orderList.reduce((sum, o) => sum + (o.total_amount || 0), 0);
 orderStats.value = {
 total: totalOrders,
 completed: completedOrders,
 pending: pendingOrders,
 revenue: totalRevenue > 0 ? `¥${totalRevenue.toFixed(2)}` : '¥0.00'
 };
 const dishList = dishes.items || dishes || [];
 const totalDishes = dishList.length;
 const sellingDishes = dishList.filter(d => d.status === 'active' || d.status === 'selling').length;
 const stopDishes = totalDishes - sellingDishes;
 const categories = new Set(dishList.map(d => d.category_id || d.category)).size;
 dishStats.value = {
 total: totalDishes,
 selling: sellingDishes,
 stop: stopDishes,
 category: categories
 };
 const reportList = reports.items || reports || [];
 const sampleList = samples.items || samples || [];
 const traceList = traces.items || traces || [];
 const passedReports = reportList.filter(r => r.status === 'passed' || r.status === '合格').length;
 const passRate = reportList.length > 0 ? Math.round((passedReports / reportList.length) * 100) : 0;
 safetyStats.value = {
 inspection: reportList.length,
 sample: sampleList.length,
 trace: traceList.length,
 passRate,
 complianceRate: 0
 };
 if (orderList.length > 0) {
 const pendingOrdersData = orderList.filter(o => o.status !== 'completed' && o.status !== 'cancelled')
 .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
 .slice(0, 10)
 .map(o => ({
 ...o,
 order_no: o.order_no || `ORD${o.id}`,
 created_at_display: formatTime(o.created_at),
 status_display: getOrderStatusLabel(o.status),
 items: o.items || []
 }));
 recentOrders.value = pendingOrdersData;
 } else {
 recentOrders.value = [];
 }
 }
 catch (error) {
 console.error('获取后厨数据失败:', error);
 orderStats.value = { total: 0, completed: 0, pending: 0, revenue: '¥0.00' };
 dishStats.value = { total: 0, selling: 0, stop: 0, category: 0 };
 safetyStats.value = { inspection: 0, sample: 0, trace: 0, passRate: 0, complianceRate: 0 };
 recentOrders.value = [];
 }
};
const getOrderStatusLabel = (status) => {
 const labels = {
 pending: '待处理',
 accepted: '已接单',
 cooking: '制作中',
 completed: '已完成',
 cancelled: '已取消'
 };
 return labels[status] || status;
};
const fetchReceptionData = async () => {
 try {
 const [ticketResponse, feedbacks, reservations] = await Promise.all([
 api.manager.getDashboard('month').catch(() => ({ by_status: [] })),
 api.problemFeedbacks.getProblemFeedbacks({ limit: 100 }).catch(() => ({ items: [] })),
 api.reservations.getAllReservations({ limit: 100 }).catch(() => ({ items: [] }))
 ]);
 const totalTickets = ticketResponse.by_status?.reduce((sum, item) => sum + item.count, 0) || 0;
 const completedTickets = ticketResponse.by_status?.find(item => item.status === 'completed')?.count || 0;
 ticketStats.value = {
 total: totalTickets,
 completed: completedTickets,
 pending: (totalTickets - completedTickets),
 completionRate: totalTickets > 0 ? Math.round((completedTickets / totalTickets) * 100) : 0
 };
 ticketResponseTime.value = {
 today: 0,
 week: 0
 };
 const feedbackList = feedbacks.items || feedbacks || [];
 const totalFeedbacks = feedbackList.length;
 const completedFeedbacks = feedbackList.filter(f => f.status === 'resolved' || f.status === 'closed' || f.status === 'completed').length;
 maintenanceStats.value = {
 total: totalFeedbacks,
 completed: completedFeedbacks,
 pending: (totalFeedbacks - completedFeedbacks),
 satisfaction: 0,
 completionRate: totalFeedbacks > 0 ? Math.round((completedFeedbacks / Math.max(totalFeedbacks, 1)) * 100) : 0
 };
 serviceStats.value = {
 total: totalFeedbacks,
 resolved: completedFeedbacks,
 pending: (totalFeedbacks - completedFeedbacks),
 rate: 0
 };
 const reservationList = reservations.items || reservations || [];
 const todayReservations = reservationList.filter(r => {
 const today = new Date().toDateString();
 return new Date(r.created_at).toDateString() === today;
 }).length;
 const completedReservations = reservationList.filter(r => r.status === 'completed').length;
 reservationStats.value = {
 todayCount: todayReservations,
 peakHours: '',
 changes: 0,
 completed: completedReservations
 };
 recentTickets.value = [];
 }
 catch (error) {
 console.error('获取总台数据失败:', error);
 ticketStats.value = { total: 0, completed: 0, pending: 0, completionRate: 0 };
 ticketResponseTime.value = { today: 0, week: 0 };
 maintenanceStats.value = { total: 0, completed: 0, pending: 0, satisfaction: 0, completionRate: 0 };
 serviceStats.value = { total: 0, resolved: 0, pending: 0, rate: 0 };
 reservationStats.value = { todayCount: 0, peakHours: '', changes: 0, completed: 0 };
 recentTickets.value = [];
 }
};
const fetchAdminData = async () => {
 try {
 const [ticketResponse, feedbacks, reservations, restaurantOrders, userStatsData, recentTicketData] = await Promise.all([
 api.manager.getDashboard('month').catch(() => ({ by_status: [] })),
 api.problemFeedbacks.getProblemFeedbacks({ limit: 100 }).catch(() => ({ items: [] })),
 api.reservations.getAllReservations({ limit: 100 }).catch(() => ({ items: [] })),
 api.restaurant.orders.getAllOrders({ limit: 100 }).catch(() => ({ items: [] })),
 api.statistics.getUserStats().catch(() => ({ total: 0, active: 0, roleStats: [] })),
 api.problemFeedbacks.getProblemFeedbacks({ limit: 10 }).catch(() => ({ items: [] }))
 ]);
 const totalTickets = ticketResponse.by_status?.reduce((sum, item) => sum + item.count, 0) || 0;
 const completedTickets = ticketResponse.by_status?.find(item => item.status === 'completed')?.count || 0;
 ticketStats.value = {
 total: totalTickets,
 completed: completedTickets,
 pending: (totalTickets - completedTickets),
 completionRate: totalTickets > 0 ? Math.round((completedTickets / totalTickets) * 100) : 0
 };
 const feedbackList = feedbacks.items || feedbacks || [];
 const totalFeedbacks = feedbackList.length;
 const completedFeedbacks = feedbackList.filter(f => f.status === 'resolved' || f.status === 'closed' || f.status === 'completed').length;
 feedbackStats.value = {
 total: totalFeedbacks,
 completed: completedFeedbacks,
 pending: (totalFeedbacks - completedFeedbacks),
 completionRate: totalFeedbacks > 0 ? Math.round((completedFeedbacks / totalFeedbacks) * 100) : 0
 };
 const reservationList = reservations.items || reservations || [];
 const totalReservations = reservationList.length;
 const completedReservations = reservationList.filter(r => r.status === 'completed').length;
 adminReservationStats.value = {
 total: totalReservations,
 completed: completedReservations,
 pending: (totalReservations - completedReservations),
 completionRate: totalReservations > 0 ? Math.round((completedReservations / totalReservations) * 100) : 0
 };
 const orderList = restaurantOrders.items || restaurantOrders || [];
 const totalOrders = orderList.length;
 const completedOrders = orderList.filter(o => o.status === 'completed').length;
 const pendingOrders = orderList.filter(o => o.status === 'pending').length;
 const totalRevenue = orderList.reduce((sum, o) => sum + (o.total_amount || o.amount || 0), 0);
 adminOrderStats.value = {
 total: totalOrders,
 completed: completedOrders,
 pending: pendingOrders,
 revenue: totalRevenue > 0 ? `¥${totalRevenue.toFixed(2)}` : '¥0.00'
 };
 const roleStats = userStatsData.roleStats || userStatsData.roles || [];
 const residentCount = roleStats.find(r => r.role === '普通住户' || r.role === '业主' || r.role === 'resident')?.count || 0;
 const staffRoles = ['管理员', '总台', '后厨', '管理人员', '维修人员', '场馆人员', '餐厅人员', 'admin', 'staff', 'manager'];
 const staffCount = roleStats.filter(r => staffRoles.includes(r.role)).reduce((sum, r) => sum + (r.count || 0), 0);
 userStats.value = {
 total: userStatsData.total || 0,
 active: userStatsData.active || userStatsData.active_users || 0,
 resident: residentCount,
 staff: staffCount
 };
 const ticketItems = recentTicketData.items || recentTicketData || [];
 const typeMap = {
 water: '水管维修',
 electricity: '电路维修',
 internet: '网络维修',
 gas: '燃气维修',
 appliance: '家电维修',
 repair: '综合维修',
 sanitation: '公共卫生',
 safety: '安全隐患',
 road_safety: '道路安全',
 greening: '绿化养护',
 equipment: '设备故障',
 noise: '噪音扰民',
 feature: '功能建议',
 content: '内容错误',
 experience: '使用体验',
 other: '其他'
 };
 const recentTicketList = ticketItems.map((ticket, index) => {
 const statusMap = {
 pending: { display: '待处理', type: 'pending' },
 submitted: { display: '待派单', type: 'submitted' },
 assigned: { display: '已派单', type: 'assigned' },
 processing: { display: '处理中', type: 'processing' },
 completed: { display: '已完成', type: 'completed' },
 pending_review: { display: '待验收', type: 'pending_review' },
 rejected: { display: '已驳回', type: 'rejected' },
 rework: { display: '返修中', type: 'rework' }
 };
 const statusInfo = statusMap[ticket.status] || { display: ticket.status, type: ticket.status };
 const typeText = typeMap[ticket.type] || ticket.type || '其他';
 return {
 id: ticket.id || index + 1,
 feedback_no: ticket.feedback_no || ticket.ticket_no || ticket.id || `FB${Date.now()}-${index}`,
 title: ticket.title || ticket.problem_description || '问题描述',
 type_display: typeText,
 location_display: ticket.location_display || ticket.building || ticket.location || ticket.address || '-',
 building: ticket.building || ticket.location || '-',
 room: ticket.room || ticket.unit || ticket.house_number || '-',
 description: ticket.description || ticket.problem_description || '-',
 contact_phone: ticket.contact_phone || ticket.phone || ticket.mobile || '-',
 priority: ticket.priority || 'medium',
 status: statusInfo.type,
 status_display: statusInfo.display,
 created_at_display: ticket.created_at_display || formatTime(ticket.created_at) || formatTime(ticket.createdAt) || new Date().toLocaleString('zh-CN')
 };
 });
 recentTickets.value = recentTicketList.length > 0 ? recentTicketList : [];
 }
 catch (error) {
 console.error('获取管理员数据失败:', error);
 ticketStats.value = { total: 0, completed: 0, pending: 0, completionRate: 0 };
 feedbackStats.value = { total: 0, completed: 0, pending: 0, completionRate: 0 };
 adminReservationStats.value = { total: 0, completed: 0, pending: 0, completionRate: 0 };
 adminOrderStats.value = { total: 0, completed: 0, pending: 0, revenue: '¥0.00' };
 userStats.value = { total: 0, active: 0, resident: 0, staff: 0 };
 recentTickets.value = [];
 }
};
const fetchDashboardData = async () => {
 isLoading.value = true;
 try {
 switch (currentRole.value) {
 case ROLES.KITCHEN:
 await fetchKitchenData();
 break;
 case ROLES.RECEPTION:
 await fetchReceptionData();
 break;
 case ROLES.ADMIN:
 await fetchAdminData();
 break;
 }
 }
 catch (error) {
 console.error('获取仪表盘数据失败:', error);
 ElMessage.error('获取数据失败');
 }
 finally {
 isLoading.value = false;
 }
};
const fetchRecentOrders = async () => {
 try {
 const response = await api.restaurant.orders.getAllOrders({ limit: 10 });
 const orderList = response.items || response;
 recentOrders.value = orderList.map(o => ({
 ...o,
 order_no: o.order_no || `ORD${o.id}`,
 created_at_display: formatTime(o.created_at),
 status_display: getOrderStatusLabel(o.status),
 items: o.items || []
 }));
 }
 catch (error) {
 console.error('获取最近订单失败:', error);
 }
};
const fetchCurrentUser = async () => {
 try {
 const response = await api.auth.getProfile();
 currentUser.value = response;
 }
 catch (error) {
 console.error('获取用户信息失败:', error);
 currentUser.value = { role: 'admin', nickname: '管理员' };
 }
};
const startPolling = () => {
 stopPolling();
 pollingIntervalId.value = setInterval(async () => {
 try {
 const oldOrders = JSON.stringify(recentOrders.value);
 const oldTickets = JSON.stringify(recentTickets.value);
 await fetchDashboardData();
 if (currentRole.value === ROLES.KITCHEN) {
 await fetchRecentOrders();
 }
 const newOrders = JSON.stringify(recentOrders.value);
 const newTickets = JSON.stringify(recentTickets.value);
 if (oldOrders !== newOrders) {
 updatedModules.value.push('orders');
 triggerUpdateIndicator();
 }
 if (oldTickets !== newTickets) {
 updatedModules.value.push('tickets');
 triggerUpdateIndicator();
 }
 }
 catch (error) {
 console.error('轮询更新失败:', error);
 }
 }, 30000);
};
const stopPolling = () => {
 if (pollingIntervalId.value) {
 clearInterval(pollingIntervalId.value);
 pollingIntervalId.value = null;
 }
};
const triggerUpdateIndicator = () => {
 updateIndicator.value = true;
 setTimeout(() => {
 updateIndicator.value = false;
 updatedModules.value = [];
 }, 3000);
};
const handleRefresh = async () => {
 await fetchDashboardData();
 ElMessage.success('数据刷新成功');
};
const goToDispatch = () => {
 router.push('/dispatch');
};
const goToFeedback = () => {
 router.push('/feedbacks');
};
const goToReservation = () => {
 router.push('/reservations');
};
const goToOrders = () => {
 router.push('/orders');
};
const goToAccount = () => {
 router.push('/account');
};
const goToDishes = () => {
 router.push('/dishes/list');
};
const goToFoodSafety = () => {
 router.push('/food-safety/inspection');
};
const viewTicket = async (id) => {
 try {
 loadingDetail.value = true;
 detailDialogVisible.value = true;
 const ticket = recentTickets.value.find(t => t.id === id);
 if (ticket) {
 ticketDetail.value = ticket;
 }
 timelineData.value = [
 { status: 'submitted', title: '工单创建', description: '工单已创建并等待审核', timestamp: ticket?.created_at_display, operator: '系统' },
 { status: 'assigned', title: '已派单', description: '工单已派送给维修人员', timestamp: new Date(Date.now() - 3600000).toLocaleString('zh-CN'), operator: '管理员' }
 ];
 }
 catch (error) {
 console.error('获取工单详情失败:', error);
 ElMessage.error('获取工单详情失败');
 }
 finally {
 loadingDetail.value = false;
 }
};
const acceptOrder = async (order) => {
 try {
 await api.restaurant.orders.updateOrderStatus(order.id, 'accepted');
 order.status = 'accepted';
 order.status_display = '已接单';
 ElMessage.success('接单成功');
 await fetchDashboardData();
 }
 catch (error) {
 console.error('接单失败:', error);
 ElMessage.error('接单失败');
 }
};
const startCooking = async (order) => {
 try {
 await api.restaurant.orders.updateOrderStatus(order.id, 'cooking');
 order.status = 'cooking';
 order.status_display = '制作中';
 ElMessage.success('开始制作');
 }
 catch (error) {
 console.error('开始制作失败:', error);
 ElMessage.error('开始制作失败');
 }
};
const completeOrder = async (order) => {
 try {
 await api.restaurant.orders.updateOrderStatus(order.id, 'completed');
 order.status = 'completed';
 order.status_display = '已完成';
 ElMessage.success('订单完成');
 await fetchDashboardData();
 }
 catch (error) {
 console.error('完成订单失败:', error);
 ElMessage.error('完成订单失败');
 }
};
onMounted(async () => {
 await fetchCurrentUser();
 await fetchDashboardData();
 if (currentRole.value === ROLES.KITCHEN) {
 await fetchRecentOrders();
 }
 startPolling();
});
onUnmounted(() => {
 stopPolling();
});
watch(currentRole, () => {
 fetchDashboardData();
});
</script>

<style scoped>
.home {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 20px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.welcome-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  animation: fadeInUp 0.8s ease-out;
  position: relative;
}

.welcome-content {
 max-width: 800px;
 margin: 0 auto;
 text-align: center;
 color: white;
}

.welcome-actions {
 display: flex;
 align-items: center;
 justify-content: center;
 gap: 20px;
 margin-top: 15px;
}

.update-notification {
 display: flex;
 align-items: center;
 gap: 8px;
 background: rgba(255, 255, 255, 0.2);
 padding: 8px 16px;
 border-radius: 20px;
 font-size: 14px;
 animation: pulse 1s infinite;
}

.refresh-btn {
 color: rgba(255, 255, 255, 0.9);
 border: 1px solid rgba(255, 255, 255, 0.3);
 border-radius: 20px;
 padding: 8px 16px;
 transition: all 0.3s ease;
}

.refresh-btn:hover {
 background: rgba(255, 255, 255, 0.2);
 border-color: rgba(255, 255, 255, 0.5);
}

.welcome-title {
 font-size: 36px;
 font-weight: 700;
 margin-bottom: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
}

.welcome-icon {
  font-size: 48px;
  animation: pulse 2s infinite;
}

.welcome-subtitle {
  font-size: 18px;
  opacity: 0.9;
  margin: 0;
}

.update-notification {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-top: 15px;
  padding: 10px 20px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  animation: flash 1s ease-out;
}

.notification-badge {
  animation: bounce 0.5s ease-out;
}

.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  gap: 20px;
}

.dashboard-cards {
  display: grid;
  gap: 20px;
  margin-bottom: 30px;
}

.admin-layout {
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
}

.reception-layout {
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
}

.kitchen-layout {
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
}

.dashboard-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  animation: fadeIn 0.6s ease-out;
  position: relative;
  overflow: hidden;
}

.dashboard-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.dashboard-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 35px rgba(0, 0, 0, 0.15);
}

.dashboard-card.highlight-update {
  animation: highlight 1s ease-out;
}

.ticket-card::before {
  background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
}

.feedback-card::before {
  background: linear-gradient(90deg, #fa709a 0%, #fee140 100%);
}

.reservation-card::before {
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
}

.order-card::before {
  background: linear-gradient(90deg, #fa709a 0%, #ff9a9e 100%);
}

.user-card::before {
  background: linear-gradient(90deg, #ffecd2 0%, #fcb69f 100%);
}

.service-card::before {
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.dish-card::before {
  background: linear-gradient(90deg, #ffecd2 0%, #fcb69f 100%);
}

.safety-card::before {
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-icon {
  font-size: 24px;
  color: #667eea;
}

.alert-badge {
  background: #fa709a;
  color: white;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 10px;
  margin-left: 8px;
}

.alert-badge.warning {
  background: #ffb347;
}

.alert-badge.danger {
  background: #ff6b6b;
}

.ticket-card .card-icon {
  color: #4facfe;
}

.feedback-card .card-icon {
  color: #fa709a;
}

.reservation-card .card-icon {
  color: #43e97b;
}

.order-card .card-icon {
  color: #fa709a;
}

.user-card .card-icon {
  color: #fcb69f;
}

.service-card .card-icon {
  color: #667eea;
}

.dish-card .card-icon {
  color: #fcb69f;
}

.safety-card .card-icon {
  color: #43e97b;
}

.card-title h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  color: #333;
}

.action-btn {
  border-radius: 8px;
  font-size: 12px;
  padding: 6px 12px;
  transition: all 0.3s ease;
}

.action-btn:hover {
  transform: scale(1.05);
}

.card-body {
  padding-top: 10px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.stat-item {
  text-align: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 10px;
  transition: all 0.3s ease;
}

.stat-item:hover {
  background: #e9ecef;
  transform: scale(1.02);
}

.stat-number {
  font-size: 26px;
  font-weight: 700;
  color: #333;
  margin-bottom: 5px;
  animation: countUp 1.5s ease-out;
}

.stat-number.success {
  color: #43e97b;
}

.stat-number.warning {
  color: #fa709a;
}

.stat-number.danger {
  color: #ff6b6b;
}

.stat-label {
  font-size: 13px;
  color: #666;
  font-weight: 500;
}

.compliance-section {
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px dashed #e0e0e0;
}

.compliance-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.compliance-item:last-child {
  margin-bottom: 0;
}

.compliance-label {
  font-size: 13px;
  color: #666;
  width: 100px;
  flex-shrink: 0;
}

.compliance-bar {
  flex: 1;
  height: 8px;
  background: #e0e0e0;
  border-radius: 4px;
  overflow: hidden;
}

.compliance-fill {
  height: 100%;
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
  border-radius: 4px;
  transition: width 0.5s ease;
}

.compliance-value {
  font-size: 14px;
  font-weight: 600;
  color: #43e97b;
  width: 50px;
  text-align: right;
}



.mini-chart {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px dashed #e0e0e0;
}

.chart-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
}

.chart-bars {
  display: flex;
  justify-content: space-around;
  gap: 20px;
}

.bar-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.bar-label {
  font-size: 12px;
  color: #666;
}

.bar-container {
  width: 40px;
  height: 80px;
  background: #f0f0f0;
  border-radius: 8px;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
}

.bar-fill {
  width: 100%;
  border-radius: 8px;
  transition: height 0.5s ease;
}

.bar-fill.success {
  background: linear-gradient(180deg, #43e97b 0%, #38f9d7 100%);
}

.bar-fill.primary {
  background: linear-gradient(180deg, #4facfe 0%, #00f2fe 100%);
}

.bar-value {
  font-size: 12px;
  font-weight: 600;
  color: #333;
}

.pie-chart {
  position: relative;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  margin: 0 auto;
}

.pie-slice {
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 50%;
}

.pie-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 50px;
  height: 50px;
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  color: #333;
}

.pie-legend {
  margin-top: 15px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.legend-text {
  font-size: 12px;
  color: #666;
}

.time-distribution {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  height: 80px;
  gap: 8px;
}

.hour-bar {
  flex: 1;
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
  border-radius: 4px 4px 0 0;
  transition: height 0.5s ease;
  position: relative;
}

.hour-label {
  position: absolute;
  bottom: -20px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 10px;
  color: #999;
  white-space: nowrap;
}

.recent-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  animation: fadeIn 0.8s ease-out;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 2px solid #f0f0f0;
}

.section-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
  color: #333;
  display: flex;
  align-items: center;
  gap: 10px;
}

.section-btn {
  border-radius: 8px;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
}

.section-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.section-icon {
  font-size: 20px;
  margin-right: 10px;
  color: #667eea;
}

.recent-table {
  overflow-x: auto;
}

.tech-table {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f0f0;
  background: white;
}

.tech-table .el-table__header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-bottom: none;
}

.tech-table .el-table__header th {
  font-weight: 600;
  color: white;
  text-align: center;
  padding: 12px 0;
  border-right: 1px solid rgba(255, 255, 255, 0.1);
}

.tech-table .el-table__header th:last-child {
  border-right: none;
}

.tech-table .el-table__row {
  transition: all 0.3s ease;
  border-bottom: 1px solid #f0f0f0;
}

.tech-table .el-table__row:hover {
  background: linear-gradient(90deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
}

.priority-row {
  background: rgba(250, 112, 154, 0.08) !important;
}

.processing-row {
  background: rgba(79, 172, 254, 0.08) !important;
}

.even-row {
  background: #fafaff;
}

.odd-row {
  background: white;
}

.location-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.location-main {
  font-weight: 500;
  color: #333;
}

.location-detail {
  font-size: 12px;
  color: #999;
  font-style: italic;
}

.phone-number {
  font-family: 'Courier New', monospace;
  font-weight: 500;
  color: #4facfe;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.order-item {
  font-size: 13px;
  color: #666;
}

.amount {
  font-weight: 600;
  color: #fa709a;
  font-size: 16px;
}

.processed {
  color: #43e97b;
  font-weight: 500;
}

.priority-tag,
.status-tag {
  font-size: 12px;
  font-weight: 500;
  border-radius: 12px;
  padding: 2px 8px;
  text-align: center;
  min-width: 40px;
}

.tech-btn {
  border-radius: 8px;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 4px;
}

.tech-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.empty-recent {
  padding: 60px 0;
  text-align: center;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 12px;
  margin-top: 20px;
}

.tech-dialog {
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.tech-dialog .el-dialog__header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-bottom: none;
  padding: 20px;
}

.tech-dialog .el-dialog__title {
  font-size: 18px;
  font-weight: 600;
  color: white;
}

.tech-dialog .el-dialog__headerbtn .el-dialog__close {
  color: white;
}

.compact-dialog {
  max-width: 90vw;
}

.compact-dialog .el-dialog__body {
  padding: 20px;
  max-height: 65vh;
  overflow-y: auto;
}

.compact-dialog .dialog-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.compact-dialog .detail-section {
  background: #f8fafc;
  border-radius: 10px;
  padding: 18px;
}

.compact-dialog .section-title {
  font-size: 16px;
  font-weight: 600;
  color: #334155;
  margin: 0 0 14px 0;
  padding-bottom: 10px;
  border-bottom: 1px solid #e2e8f0;
}

.compact-dialog .info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.compact-dialog .info-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.compact-dialog .info-item.full-width {
  grid-column: span 2;
}

.compact-dialog .info-item label {
  font-size: 14px;
  color: #64748b;
}

.compact-dialog .info-item span {
  font-size: 15px;
  color: #1e293b;
}

.compact-dialog .info-item .text-content {
  font-size: 15px;
  color: #475569;
  line-height: 1.6;
}

.compact-dialog .mini-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.compact-dialog .timeline-item {
  display: flex;
  gap: 14px;
}

.compact-dialog .timeline-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #cbd5e1;
  margin-top: 6px;
  flex-shrink: 0;
}

.compact-dialog .timeline-dot.success {
  background: #22c55e;
}

.compact-dialog .timeline-dot.primary {
  background: #3b82f6;
}

.compact-dialog .timeline-dot.warning {
  background: #f59e0b;
}

.compact-dialog .timeline-body {
  flex: 1;
  padding-bottom: 16px;
  border-bottom: 1px dashed #e2e8f0;
}

.compact-dialog .timeline-body:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.compact-dialog .timeline-title {
  font-size: 15px;
  font-weight: 500;
  color: #1e293b;
  margin: 0 0 6px 0;
}

.compact-dialog .timeline-desc {
  font-size: 14px;
  color: #64748b;
  margin: 0 0 6px 0;
}

.compact-dialog .timeline-meta {
  font-size: 13px;
  color: #94a3b8;
}

.compact-dialog .empty-timeline {
  padding: 24px 0;
  text-align: center;
}

.compact-dialog .compact-btn {
  padding: 8px 24px;
  font-size: 15px;
}

.timeline-container {
  padding: 20px 0;
}

.timeline-content {
  padding: 15px;
  background: #f8f9fa;
  border-radius: 10px;
  margin-left: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.timeline-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #303133;
}

.timeline-description {
  font-size: 14px;
  line-height: 1.5;
  color: #606266;
  margin-bottom: 8px;
}

.timeline-operator {
  font-size: 12px;
  color: #909399;
  margin: 0;
}

.empty-timeline {
  padding: 40px 0;
  text-align: center;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
  }
}

@keyframes countUp {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes flash {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

@keyframes bounce {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.2);
  }
}

@keyframes highlight {
  0% {
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  }
  50% {
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.3);
  }
  100% {
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  }
}

@media screen and (max-width: 767px) {
  .home {
    padding: 10px;
  }
  
  .welcome-section {
    padding: 20px;
  }
  
  .welcome-title {
    font-size: 24px;
  }
  
  .welcome-icon {
    font-size: 36px;
  }
  
  .dashboard-cards {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .chart-bars {
    flex-direction: column;
    gap: 10px;
  }
  
  .bar-item {
    flex-direction: row;
    justify-content: flex-start;
  }
  
  .bar-container {
    width: 60px;
    height: 30px;
  }
  
  .time-distribution {
    height: 60px;
  }
  
  .tech-dialog {
    width: 95% !important;
    margin: 10px auto !important;
  }
  
  .el-table {
    font-size: 11px;
  }
}

@media screen and (min-width: 768px) and (max-width: 1199px) {
  .dashboard-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .reception-layout {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .kitchen-layout {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media screen and (min-width: 1200px) {
  .dashboard-cards {
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  }
  
  .reception-layout {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .kitchen-layout {
    grid-template-columns: repeat(2, 1fr);
  }
}

::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

</style>