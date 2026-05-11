export const ROLES = {
  ADMIN: 'admin',
  RECEPTION: 'reception',
  KITCHEN: 'kitchen'
}

export const roleDashboardConfig = {
  [ROLES.ADMIN]: {
    title: '管理员工作台',
    icon: '👑',
    modules: [
      {
        id: 'tickets',
        name: '报修工单',
        icon: 'Ticket',
        color: '#4facfe',
        stats: ['total', 'completed', 'pending', 'completionRate'],
        labels: ['总数', '已完成', '未完成', '完成率'],
        action: 'goToDispatch'
      },
      {
        id: 'feedback',
        name: '物业维修',
        icon: 'Tools',
        color: '#fa709a',
        stats: ['total', 'completed', 'pending', 'completionRate'],
        labels: ['总数', '已完成', '未完成', '完成率'],
        action: 'goToFeedback'
      },
      {
        id: 'reservations',
        name: '预约管理',
        icon: 'Calendar',
        color: '#43e97b',
        stats: ['total', 'completed', 'pending', 'completionRate'],
        labels: ['总数', '已完成', '未完成', '完成率'],
        action: 'goToReservation'
      },
      {
        id: 'orders',
        name: '餐厅订单',
        icon: 'ShoppingCart',
        color: '#fa709a',
        stats: ['total', 'completed', 'pending', 'revenue'],
        labels: ['订单数', '已完成', '待处理', '营业额'],
        action: 'goToOrders'
      },
      {
        id: 'inventory',
        name: '库存管理',
        icon: 'ShoppingBag',
        color: '#a8edea',
        stats: ['total', 'lowStock', 'normal', 'value'],
        labels: ['商品数', '库存不足', '正常库存', '库存总值'],
        action: 'goToInventory'
      },
      {
        id: 'users',
        name: '用户统计',
        icon: 'User',
        color: '#fcb69f',
        stats: ['total', 'active', 'resident', 'staff'],
        labels: ['总用户', '活跃用户', '住户', '员工'],
        action: 'goToAccount'
      }
    ],
    recentSection: {
      type: 'tickets',
      title: '最近工单',
      action: 'goToDispatch',
      actionText: '派单'
    }
  },
  [ROLES.RECEPTION]: {
    title: '总台工作台',
    icon: '💼',
    modules: [
      {
        id: 'tickets',
        name: '报修工单',
        icon: 'Ticket',
        color: '#4facfe',
        stats: ['total', 'completed', 'pending', 'completionRate'],
        labels: ['总数', '已完成', '待处理', '完成率'],
        action: 'goToDispatch',
        chart: true
      },
      {
        id: 'maintenance',
        name: '物业维修',
        icon: 'Wrench',
        color: '#fa709a',
        stats: ['total', 'completed', 'pending', 'satisfaction'],
        labels: ['总数', '已完成', '未完成', '满意度'],
        action: 'goToFeedback',
        chart: true
      },
      {
        id: 'reservations',
        name: '预约管理',
        icon: 'Calendar',
        color: '#43e97b',
        stats: ['total', 'todayCount', 'peakHours', 'changes'],
        labels: ['今日预约', '时段分布', '峰值时段', '变更记录'],
        action: 'goToReservation',
        chart: true
      },
      {
        id: 'service',
        name: '客户服务',
        icon: 'Message',
        color: '#667eea',
        stats: ['total', 'resolved', 'pending', 'rate'],
        labels: ['反馈总数', '已处理', '待处理', '满意度'],
        action: 'goToFeedback'
      }
    ],
    recentSection: {
      type: 'tickets',
      title: '待处理工单',
      action: 'goToDispatch',
      actionText: '派单'
    }
  },
  [ROLES.KITCHEN]: {
    title: '后厨工作台',
    icon: '👨🍳',
    modules: [
      {
        id: 'orders',
        name: '实时订单',
        icon: 'ShoppingCart',
        color: '#fa709a',
        stats: ['total', 'completed', 'pending', 'revenue'],
        labels: ['今日订单', '已完成', '待处理', '营业额'],
        action: 'goToOrders',
        priority: 'high'
      },
      {
        id: 'foodSafety',
        name: '食品安全',
        icon: 'Shield',
        color: '#43e97b',
        stats: ['inspection', 'sample', 'trace', 'passRate'],
        labels: ['检测报告', '留样记录', '溯源记录', '合格率'],
        action: 'goToFoodSafety',
        priority: 'high'
      },
      {
        id: 'inventory',
        name: '库存管理',
        icon: 'Package',
        color: '#a8edea',
        stats: ['total', 'lowStock', 'normal', 'value'],
        labels: ['商品总数', '库存不足', '正常库存', '库存总值'],
        action: 'goToInventory'
      },
      {
        id: 'dishes',
        name: '菜品管理',
        icon: 'Utensils',
        color: '#fcb69f',
        stats: ['total', 'selling', 'stop', 'category'],
        labels: ['菜品总数', '在售', '停售', '分类数'],
        action: 'goToDishes'
      }
    ],
    recentSection: {
      type: 'orders',
      title: '待处理订单',
      action: 'goToOrders',
      actionText: '全部订单'
    }
  }
}

export const roleMenuConfig = {
  [ROLES.ADMIN]: [
    '首页', '工单管理', '预约管理', '客户服务', '账号管理', 
    '数据统计', '订单管理', '菜品管理', '库存管理', '食品安全', 
    '系统配置', '操作日志'
  ],
  [ROLES.RECEPTION]: [
    '首页', '工单管理', '预约管理', '客户服务', '数据统计'
  ],
  [ROLES.KITCHEN]: [
    '首页', '订单管理', '菜品管理', '库存管理', '食品安全'
  ]
}

export const rolePermissions = {
  [ROLES.ADMIN]: [
    'dashboard_view', 'ticket_view', 'ticket_assign', 'reservation_view',
    'feedback_view', 'user_manage', 'role_manage', 'permission_manage',
    'statistics_ticket', 'statistics_user', 'order_view', 'order_handle',
    'dish_manage', 'inventory_view', 'safety_inspection', 'system_settings',
    'log_query'
  ],
  [ROLES.RECEPTION]: [
    'dashboard_view', 'ticket_view', 'ticket_assign', 'reservation_view',
    'feedback_view', 'statistics_ticket'
  ],
  [ROLES.KITCHEN]: [
    'dashboard_view', 'order_view', 'order_handle', 'dish_manage',
    'inventory_view', 'safety_inspection'
  ]
}

export const dataEndpoints = {
  [ROLES.ADMIN]: {
    tickets: '/manager/dashboard',
    feedback: '/problem-feedbacks/admin/all',
    reservations: '/reservations/admin/all',
    orders: '/orders/all',
    inventory: '/inventory/all',
    users: '/statistics/user'
  },
  [ROLES.RECEPTION]: {
    tickets: '/manager/dashboard',
    maintenance: '/problem-feedbacks/admin/all',
    reservations: '/reservations/admin/all',
    service: '/problem-feedbacks/admin/all'
  },
  [ROLES.KITCHEN]: {
    orders: '/restaurant/orders',
    foodSafety: '/food-safety/summary',
    inventory: '/restaurant/inventory',
    dishes: '/restaurant/dishes'
  }
}