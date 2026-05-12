export const menuConfig = [
  {
    name: '首页',
    path: '/',
    icon: 'House',
    permission: 'dashboard_view'
  },
  {
    name: '公告管理',
    path: '/system/announcement',
    icon: 'Bell',
    permission: 'announcement_manage'
  },
  {
    name: '工单管理',
    path: '/tickets',
    icon: 'Grid',
    permission: 'ticket_view',
    children: [
      { name: '工单信息', path: '/tickets' },
      { name: '分类管理', path: '/tickets/categories' }
    ]
  },
  {
    name: '预约管理',
    path: '/reservations',
    icon: 'Calendar',
    permission: 'reservation_view',
    children: [
      { name: '预约列表', path: '/reservations' },
      { name: '场馆管理', path: '/reservations/venues' },
      { name: '类型管理', path: '/reservations/venue-types' }
    ]
  },
  {
    name: '客户服务',
    path: '/feedback',
    icon: 'Message',
    permission: 'feedback_view',
    children: [
      { name: '问题反馈', path: '/feedback', permission: 'feedback_view' },
      { name: '入口管理', path: '/system/entrance' }
    ]
  },
  {
    name: '账号管理',
    path: '/account',
    icon: 'User',
    permission: 'user_manage',
    children: [
      { name: '用户列表', path: '/account', permission: 'user_manage' },
      { name: '权限配置', path: '/permission', permission: 'permission_manage' }
    ]
  },
  {
    name: '数据统计',
    path: '/statistics',
    icon: 'BarChart',
    permission: 'statistics_ticket',
    children: [
      { name: '工单统计', path: '/statistics/ticket', permission: 'statistics_ticket' },
      { name: '用户统计', path: '/statistics/user', permission: 'statistics_user' },
      { name: '运营报表', path: '/statistics/operation', permission: 'statistics_operation' }
    ]
  },
  {
    name: '订单管理',
    path: '/orders',
    icon: 'ShoppingCart',
    permission: 'order_view',
    children: [
      { name: '订单列表', path: '/orders', permission: 'order_view' },
      { name: '订单处理', path: '/orders/handle', permission: 'order_handle' },
      { name: '订单统计', path: '/orders/statistics', permission: 'order_statistics' }
    ]
  },
  {
    name: '菜品管理',
    path: '/dishes',
    icon: 'Utensils',
    permission: 'dish_manage',
    children: [
      { name: '菜品管理', path: '/dishes/list', permission: 'dish_manage' },
      { name: '分类管理', path: '/dishes/category', permission: 'category_manage' }
    ]
  },
  
  {
    name: '食品安全',
    path: '/food-safety',
    icon: 'Shield',
    permission: 'safety_inspection',
    children: [
      { name: '检测报告', path: '/food-safety/inspection', permission: 'safety_inspection' },
      { name: '留样记录', path: '/food-safety/sample', permission: 'sample_manage' },
      { name: '食材溯源', path: '/food-safety/trace', permission: 'safety_inspection' }
    ]
  },
  {
    name: '系统配置',
    path: '/system',
    icon: 'Settings',
    permission: 'system_settings',
    children: [
      { name: '参数设置', path: '/system/settings', permission: 'system_settings' },
      { name: '数据备份', path: '/system/backup', permission: 'data_backup' }
    ]
  },
  {
    name: '操作日志',
    path: '/logs',
    icon: 'Document',
    permission: 'log_query',
    children: [
      { name: '日志查询', path: '/logs/query', permission: 'log_query' },
      { name: '审计追踪', path: '/logs/audit', permission: 'audit_track' }
    ]
  }
]

export const permissionMap = {
  'dashboard_view': '数据概览',
  'ticket_view': '工单列表',
  'ticket_assign': '派单操作',
  'ticket_track': '工单跟踪',
  'reservation_view': '预约列表',
  'reservation_confirm': '预约确认',
  'reservation_resource': '资源管理',
  'feedback_view': '问题反馈',
  'complaint_handle': '投诉处理',
  'user_manage': '用户列表',
  'permission_manage': '权限配置',
  'system_settings': '参数设置',
  'announcement_manage': '公告管理',
  'entrance_manage': '入口管理',
  'data_backup': '数据备份',
  'statistics_ticket': '工单统计',
  'statistics_user': '用户统计',
  'statistics_operation': '运营报表',
  'log_query': '日志查询',
  'audit_track': '审计追踪',
  'order_view': '订单列表',
  'order_handle': '订单处理',
  'order_statistics': '订单统计',
  'dish_manage': '菜品管理',
  'category_manage': '分类管理',
  'price_adjust': '价格调整',
  
  'safety_inspection': '检测记录',
  'sample_manage': '留样管理'
}

export const roleMenuConfig = {
  admin: [
    '首页',
    '公告管理',
    '工单管理',
    '预约管理',
    '客户服务',
    '账号管理',
    '数据统计',
    '订单管理',
    '菜品管理',
    '食品安全',
    '系统配置',
    '操作日志'
  ],
  reception: [
    '首页',
    '公告管理',
    '工单管理',
    '预约管理',
    '客户服务',
    '数据统计'
  ],
  kitchen: [
    '首页',
    '公告管理',
    '订单管理',
    '菜品管理',
    '食品安全'
  ]
}
