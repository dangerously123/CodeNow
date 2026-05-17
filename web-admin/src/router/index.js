import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue')
    },
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue'),
      meta: { requiresAuth: true, permission: 'dashboard_view' }
    },
    {
      path: '/tickets',
      name: 'tickets',
      component: () => import('../views/DispatchView.vue'),
      meta: { requiresAuth: true, permission: 'ticket_view' }
    },
    {
      path: '/tickets/assign',
      name: 'ticket-assign',
      component: () => import('../views/DispatchView.vue'),
      meta: { requiresAuth: true, permission: 'ticket_assign' }
    },
    {
      path: '/tickets/track',
      name: 'ticket-track',
      component: () => import('../views/DispatchView.vue'),
      meta: { requiresAuth: true, permission: 'ticket_track' }
    },
    {
      path: '/tickets/categories',
      name: 'ticket-categories',
      component: () => import('../views/TicketCategoryView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/reservations',
      name: 'reservations',
      component: () => import('../views/ReservationView.vue'),
      meta: { requiresAuth: true, permission: 'reservation_view' }
    },
    {
      path: '/reservations/venues',
      name: 'venue-management',
      component: () => import('../views/VenueManagement.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/reservations/venue-types',
      name: 'venue-type-management',
      component: () => import('../views/VenueTypeManagement.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/reservations/confirm',
      name: 'reservation-confirm',
      component: () => import('../views/ReservationView.vue'),
      meta: { requiresAuth: true, permission: 'reservation_confirm' }
    },
    {
      path: '/reservations/resource',
      name: 'reservation-resource',
      component: () => import('../views/ReservationView.vue'),
      meta: { requiresAuth: true, permission: 'reservation_resource' }
    },
    {
      path: '/feedback',
      name: 'feedback',
      component: () => import('../views/FeedbackView.vue'),
      meta: { requiresAuth: true, permission: 'feedback_view' }
    },
    {
      path: '/feedback/complaint',
      name: 'complaint',
      component: () => import('../views/FeedbackView.vue'),
      meta: { requiresAuth: true, permission: 'complaint_handle' }
    },
    {
      path: '/account',
      name: 'account',
      component: () => import('../views/AccountView.vue'),
      meta: { requiresAuth: true, permission: 'user_manage' }
    },

    {
      path: '/permission',
      name: 'permission',
      component: () => import('../views/PermissionView.vue'),
      meta: { requiresAuth: true, permission: 'permission_manage' }
    },
    
    {
      path: '/statistics/ticket',
      name: 'statistics-ticket',
      component: () => import('../views/StatisticsView.vue'),
      meta: { requiresAuth: true, permission: 'statistics_ticket' }
    },
    {
      path: '/statistics/user',
      name: 'statistics-user',
      component: () => import('../views/StatisticsView.vue'),
      meta: { requiresAuth: true, permission: 'statistics_user' }
    },
    {
      path: '/statistics/operation',
      name: 'statistics-operation',
      component: () => import('../views/StatisticsView.vue'),
      meta: { requiresAuth: true, permission: 'statistics_operation' }
    },
    {
      path: '/orders',
      name: 'orders',
      component: () => import('../views/OrderView.vue'),
      meta: { requiresAuth: true, permission: 'order_view' }
    },
    {
      path: '/orders/handle',
      name: 'order-handle',
      component: () => import('../views/OrderView.vue'),
      meta: { requiresAuth: true, permission: 'order_handle' }
    },
    {
      path: '/orders/statistics',
      name: 'order-statistics',
      component: () => import('../views/OrderView.vue'),
      meta: { requiresAuth: true, permission: 'order_statistics' }
    },
    {
      path: '/dishes/list',
      name: 'dishes-list',
      component: () => import('../views/RestaurantView.vue'),
      meta: { requiresAuth: true, permission: 'dish_manage' }
    },
    {
      path: '/dishes/category',
      name: 'dishes-category',
      component: () => import('../views/RestaurantView.vue'),
      meta: { requiresAuth: true, permission: 'category_manage' }
    },
    {
      path: '/inventory',
      name: 'inventory',
      component: () => import('../views/HomeView.vue'),
      meta: { requiresAuth: true, permission: 'inventory_view' }
    },
    {
      path: '/inventory/replenish',
      name: 'inventory-replenish',
      component: () => import('../views/HomeView.vue'),
      meta: { requiresAuth: true, permission: 'inventory_replenish' }
    },
    {
      path: '/inventory/purchase',
      name: 'inventory-purchase',
      component: () => import('../views/HomeView.vue'),
      meta: { requiresAuth: true, permission: 'purchase_apply' }
    },
    {
      path: '/food-safety/inspection',
      name: 'food-safety-inspection',
      component: () => import('../views/FoodSafetyView.vue'),
      meta: { requiresAuth: true, permission: 'safety_inspection' }
    },
    {
      path: '/food-safety/sample',
      name: 'food-safety-sample',
      component: () => import('../views/FoodSafetyView.vue'),
      meta: { requiresAuth: true, permission: 'sample_manage' }
    },
    {
      path: '/food-safety/trace',
      name: 'food-safety-trace',
      component: () => import('../views/FoodSafetyView.vue'),
      meta: { requiresAuth: true, permission: 'safety_inspection' }
    },
    {
      path: '/system/settings',
      name: 'system-settings',
      component: () => import('../views/SystemSettingsView.vue'),
      meta: { requiresAuth: true, permission: 'system_settings' }
    },
    {
      path: '/system/announcement',
      name: 'system-announcement',
      component: () => import('../views/AnnouncementView.vue'),
      meta: { requiresAuth: true, permission: 'announcement_manage' }
    },
    {
      path: '/system/entrance',
      name: 'system-entrance',
      component: () => import('../views/EntranceView.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/system/backup',
      name: 'system-backup',
      component: () => import('../views/SystemSettingsView.vue'),
      meta: { requiresAuth: true, permission: 'data_backup' }
    },
    {
      path: '/logs/query',
      name: 'logs-query',
      component: () => import('../views/AuditLogView.vue'),
      meta: { requiresAuth: true, permission: 'log_query' }
    },
    {
      path: '/logs/audit',
      name: 'logs-audit',
      component: () => import('../views/AuditLogView.vue'),
      meta: { requiresAuth: true, permission: 'audit_track' }
    }
  ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const token = localStorage.getItem('token')
  const permissions = JSON.parse(localStorage.getItem('permissions') || '[]')
  
  if (requiresAuth && !token) {
    next('/login')
    return
  }
  
  if (requiresAuth && token) {
    const requiredPermission = to.meta.permission
    if (requiredPermission && !permissions.includes(requiredPermission)) {
      next('/')
      return
    }
  }
  
  next()
})

export default router