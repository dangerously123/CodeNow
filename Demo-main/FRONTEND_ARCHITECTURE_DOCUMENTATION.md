# 前端技术架构与功能模块说明文档

## 目录

1. [项目概述](#1-项目概述)
2. [前端技术栈选型](#2-前端技术栈选型)
   2.1 [微信小程序技术栈](#21-微信小程序技术栈)
   2.2 [Web管理端技术栈](#22-web管理端技术栈)
   2.3 [选型理由](#23-选型理由)
3. [界面组件设计规范](#3-界面组件设计规范)
   3.1 [布局系统](#31-布局系统)
   3.2 [色彩方案](#32-色彩方案)
   3.3 [交互模式](#33-交互模式)
4. [功能模块详细说明](#4-功能模块详细说明)
   4.1 [微信小程序功能模块](#41-微信小程序功能模块)
   4.2 [Web管理端功能模块](#42-web管理端功能模块)
5. [响应式设计实现方案](#5-响应式设计实现方案)
6. [性能优化策略](#6-性能优化策略)
7. [浏览器兼容性要求](#7-浏览器兼容性要求)
8. [代码规范与质量标准](#8-代码规范与质量标准)
9. [开发与部署流程](#9-开发与部署流程)
10. [附录](#10-附录)

## 1. 项目概述

本项目是一个智慧社区服务系统，包含微信小程序和Web管理端两个部分：

- **微信小程序**：面向普通用户、工作人员，提供故障报修、问题反馈、工单查询等功能
- **Web管理端**：面向管理员、主任、科长，提供工单派单、审核、账号管理等功能

系统采用前后端分离架构，前端通过API接口与后端进行交互，实现了完整的工单管理流程。

## 2. 前端技术栈选型

### 2.1 微信小程序技术栈

| 技术/工具 | 版本 | 用途 |
|-----------|------|------|
| 微信小程序原生框架 | 最新 | 小程序开发 |
| JavaScript | ES6+ | 开发语言 |
| WXML | - | 页面结构 |
| WXSS | - | 页面样式 |
| wx.request | - | 网络请求 |
| WebSocket | - | 实时通信 |

### 2.2 Web管理端技术栈

| 技术/工具 | 版本 | 用途 |
|-----------|------|------|
| Vue | ^3.5.13 | 前端框架 |
| Vue Router | ^4.4.5 | 路由管理 |
| Element Plus | ^2.6.0 | UI组件库 |
| Vite | ^4.5.3 | 构建工具 |
| JavaScript | ES6+ | 开发语言 |
| CSS3 | - | 样式管理 |

### 2.3 选型理由

#### 微信小程序技术栈选型理由
- **微信小程序原生框架**：无需额外学习成本，直接使用微信官方提供的开发框架，性能优化好，用户体验佳
- **JavaScript (ES6+)**：现代JavaScript语法，提高开发效率和代码可读性
- **WXML/WXSS**：微信小程序专用的模板和样式语言，与HTML/CSS类似，学习成本低
- **wx.request**：微信小程序内置的网络请求API，适合与后端API交互
- **WebSocket**：实现实时消息推送，提升用户体验

#### Web管理端技术栈选型理由
- **Vue 3**：采用组合式API，代码组织更清晰，性能优异，生态成熟
- **Vue Router**：官方路由库，与Vue 3完美集成，支持动态路由和路由守卫
- **Element Plus**：基于Vue 3的UI组件库，提供丰富的组件，减少开发工作量
- **Vite**：现代化构建工具，开发时启动速度快，热更新效率高
- **JavaScript (ES6+)**：现代JavaScript语法，提高开发效率和代码可读性
- **CSS3**：支持现代CSS特性，实现丰富的界面效果

## 3. 界面组件设计规范

### 3.1 布局系统

#### 微信小程序布局
- **整体布局**：采用TabBar + 页面的布局方式，底部TabBar包含首页、服务、我的三个主要入口
- **页面布局**：使用Flexbox布局，确保页面在不同设备上的一致性
- **响应式设计**：使用rpx单位，根据屏幕宽度自动调整元素大小
- **组件布局**：采用模块化设计，将重复使用的功能封装为组件（如工单进度条组件）

#### Web管理端布局
- **整体布局**：采用经典的后台管理系统布局，左侧为导航菜单，右侧为内容区域
- **页面布局**：使用Element Plus的Container组件，实现响应式布局
- **响应式设计**：使用媒体查询和Flexbox布局，适配不同屏幕尺寸
- **组件布局**：使用Element Plus的Grid系统，实现灵活的页面布局

### 3.2 色彩方案

#### 微信小程序色彩
- **主色调**：#007aff（微信蓝），用于导航栏、按钮等主要元素
- **辅助色**：#10B981（绿色，成功）、#F59E0B（黄色，警告）、#EF4444（红色，错误）
- **中性色**：#333333（主文本）、#666666（次文本）、#999999（辅助文本）、#F5F5F5（背景色）

#### Web管理端色彩
- **主色调**：#1890ff（Element Plus默认主题色），用于导航栏、按钮等主要元素
- **辅助色**：#67C23A（绿色，成功）、#E6A23C（黄色，警告）、#F56C6C（红色，错误）
- **中性色**：#303133（主文本）、#606266（次文本）、#909399（辅助文本）、#F5F7FA（背景色）

### 3.3 交互模式

#### 微信小程序交互
- **导航**：使用wx.navigateTo、wx.redirectTo、wx.switchTab等API实现页面跳转
- **表单**：使用原生表单组件，结合事件绑定实现数据收集
- **弹窗**：使用wx.showToast、wx.showModal、wx.showActionSheet等API实现交互反馈
- **加载状态**：使用wx.showLoading和wx.hideLoading实现加载状态提示
- **下拉刷新**：使用onPullDownRefresh生命周期函数实现下拉刷新功能

#### Web管理端交互
- **导航**：使用Vue Router实现页面跳转，支持路由守卫
- **表单**：使用Element Plus的表单组件，结合双向绑定实现数据收集
- **弹窗**：使用Element Plus的Dialog、Message、Notification等组件实现交互反馈
- **加载状态**：使用Element Plus的Loading组件实现加载状态提示
- **表格操作**：使用Element Plus的Table组件，支持排序、筛选、分页等功能

## 4. 功能模块详细说明

### 4.1 微信小程序功能模块

#### 4.1.1 登录模块
- **业务逻辑**：实现账号密码登录和手机短信登录，支持不同角色登录后跳转到对应页面
- **用户流程**：
  1. 用户打开登录页面
  2. 选择登录方式（账号密码/手机短信）
  3. 输入对应信息并提交
  4. 系统验证登录信息
  5. 根据角色跳转到对应页面
- **状态管理**：使用本地存储（wx.setStorageSync）存储登录状态和用户信息
- **关键代码**：
  ```javascript
  // 账号登录
  accountLogin() {
    const account = this.data.account;
    const password = this.data.password;
    // 验证逻辑
    // 存储登录状态
    wx.setStorageSync('isLoggedIn', true);
    wx.setStorageSync('userInfo', userInfo);
    wx.setStorageSync('access_token', 'mock_token_' + account);
    // 跳转页面
    this.redirectByRole(userInfo);
  }
  ```

#### 4.1.2 首页模块
- **业务逻辑**：展示核心服务入口、最新公告，支持角色切换
- **用户流程**：
  1. 用户进入首页
  2. 浏览核心服务和公告
  3. 点击服务图标进入对应功能
  4. 点击角色切换按钮切换角色
- **状态管理**：使用页面data存储首页数据，支持缓存机制
- **关键代码**：
  ```javascript
  // 加载首页数据
  async loadHomeData() {
    this.setData({ loading: true });
    try {
      const homeData = await homeApi.getHomeData();
      this.setData({
        appInfo: homeData.app_info || {},
        user: homeData.user || {},
        coreServices: coreServices,
        announcements: homeData.announcements || {},
        unreadCount: homeData.unread_count?.total || 0,
        loading: false
      });
    } catch (error) {
      // 加载失败，使用模拟数据
      this.loadMockData();
    }
  }
  ```

#### 4.1.3 报修模块
- **业务逻辑**：提交故障报修和问题反馈，支持选择事件分类、位置获取、多媒体上传
- **用户流程**：
  1. 用户进入报修页面
  2. 选择事件分类
  3. 自动获取或手动选择位置
  4. 填写事件描述（支持语音输入）
  5. 上传图片或附件
  6. 填写联系信息
  7. 提交报修
- **状态管理**：使用页面data存储表单数据和上传文件
- **关键代码**：
  ```javascript
  // 提交报修
  async submitReport() {
    // 表单验证
    // 构建提交数据
    const feedbackData = {
      type: this.data.eventCategory,
      title: this.data.description.substring(0, 20),
      description: this.data.description,
      location: {
        latitude: this.data.location.latitude || 0,
        longitude: this.data.location.longitude || 0,
        address: this.data.address || this.data.eventArea || '',
        room: this.data.householdNumber || '',
        location_remark: this.data.eventArea || ''
      },
      contact: {
        contact_phone: this.data.phone || ''
      },
      media_files: mediaFiles
    };
    // 调用后端接口
    const result = await feedbackApi.createFeedback(feedbackData);
  }
  ```

#### 4.1.4 工单详情模块
- **业务逻辑**：展示工单详细信息、处理进度，支持实时消息互动
- **用户流程**：
  1. 用户进入工单详情页
  2. 查看工单基本信息
  3. 查看工单处理进度时间轴
  4. 发送和接收实时消息
  5. 根据角色执行相应操作（接单、开始处理、完成等）
- **状态管理**：使用页面data存储工单信息、聊天记录，通过WebSocket实时更新
- **关键代码**：
  ```javascript
  // 初始化WebSocket
  initWebSocket() {
    const socketUrl = 'ws://localhost:8080/ws';
    this.socketTask = wx.connectSocket({
      url: socketUrl,
      success: () => {
        console.log('WebSocket连接成功');
        this.socketTask.onMessage((res) => {
          const message = JSON.parse(res.data);
          this.handleSocketMessage(message);
        });
      }
    });
  }
  ```

#### 4.1.5 工作人员模块
- **业务逻辑**：查看待处理工单、处理工单、更新工单状态、查看工作统计
- **用户流程**：
  1. 工作人员登录系统
  2. 进入工单列表页面
  3. 查看待处理工单
  4. 点击工单进入详情页
  5. 执行接单、开始处理、完成等操作
  6. 查看工作统计数据
- **状态管理**：使用页面data存储工单列表和统计数据
- **关键代码**：
  ```javascript
  // 接单操作
  async acceptOrder(feedbackId) {
    try {
      const result = await staffApi.acceptOrder(feedbackId);
      if (result.success) {
        wx.showToast({ title: '接单成功', icon: 'success' });
        // 刷新工单列表
        this.loadOrders();
      }
    } catch (error) {
      wx.showToast({ title: '接单失败', icon: 'none' });
    }
  }
  ```

#### 4.1.6 管理员模块
- **业务逻辑**：查看所有工单、派单给工作人员、审核工单、查看统计报表
- **用户流程**：
  1. 管理员登录系统
  2. 进入审批列表页面
  3. 查看待审批工单
  4. 点击工单进入详情页
  5. 执行审批操作（通过、驳回、转交、指派等）
  6. 执行派单操作
  7. 查看看板统计数据
- **状态管理**：使用页面data存储审批列表和统计数据
- **关键代码**：
  ```javascript
  // 审批操作
  async approvalAction(id, action, params = {}) {
    try {
      const result = await managerApi.approvalAction(id, action, params);
      if (result.success) {
        wx.showToast({ title: '操作成功', icon: 'success' });
        // 刷新审批列表
        this.loadApprovalList();
      }
    } catch (error) {
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  }
  ```

### 4.2 Web管理端功能模块

#### 4.2.1 首页模块
- **业务逻辑**：展示系统概览、最近工单，提供快速操作入口
- **用户流程**：
  1. 管理员登录系统
  2. 查看系统概览（待处理工单、本月工单、完成率）
  3. 查看最近工单列表
  4. 点击派单按钮进入派单页面
- **状态管理**：使用Vue的ref和reactive管理页面数据
- **关键代码**：
  ```javascript
  const recentTickets = ref([
    {
      id: 'TK20260325001',
      title: '卫生间漏水',
      status: '待处理',
      createdAt: '2026-03-25 10:30'
    },
    // 更多工单数据
  ]);
  ```

#### 4.2.2 工单派单模块
- **业务逻辑**：查看工单列表，执行派单操作
- **用户流程**：
  1. 进入派单页面
  2. 搜索和筛选工单
  3. 点击派单按钮
  4. 选择工作人员
  5. 确认派单
- **状态管理**：使用Vue的ref管理表单数据和工单列表
- **关键代码**：
  ```javascript
  const assignWorker = (ticket) => {
    assignForm.value = {
      ticketId: ticket.id,
      ticketTitle: ticket.title,
      workerId: '',
      remark: ''
    };
    assignDialogVisible.value = true;
  };
  
  const confirmAssign = () => {
    // 确认派单逻辑
    console.log('派单:', assignForm.value);
    assignDialogVisible.value = false;
    alert('派单成功');
  };
  ```

#### 4.2.3 账号管理模块
- **业务逻辑**：管理系统账号，支持添加、编辑、删除账号
- **用户流程**：
  1. 进入账号管理页面
  2. 查看账号列表
  3. 点击添加账号按钮
  4. 填写账号信息
  5. 确认添加
  6. 对现有账号执行编辑或删除操作
- **状态管理**：使用Vue的ref管理表单数据和账号列表
- **关键代码**：
  ```javascript
  const addAccount = () => {
    isEdit.value = false;
    accountForm.value = {
      id: '',
      username: '',
      name: '',
      password: '',
      role: ''
    };
    accountDialogVisible.value = true;
  };
  
  const confirmAccount = () => {
    console.log(isEdit.value ? '编辑账号:' : '添加账号:', accountForm.value);
    accountDialogVisible.value = false;
    alert(isEdit.value ? '编辑成功' : '添加成功');
  };
  ```

## 5. 响应式设计实现方案

### 5.1 微信小程序响应式设计
- **单位选择**：使用rpx单位，根据屏幕宽度自动调整元素大小
- **布局方式**：使用Flexbox布局，确保页面在不同设备上的一致性
- **条件渲染**：根据屏幕尺寸条件渲染不同的布局结构
- **图片适配**：使用mode属性控制图片显示方式，确保图片在不同设备上的正确显示

### 5.2 Web管理端响应式设计
- **布局系统**：使用Element Plus的Container和Grid组件，实现响应式布局
- **媒体查询**：使用CSS媒体查询，根据屏幕尺寸调整样式
- **弹性布局**：使用Flexbox和Grid布局，确保页面元素在不同屏幕尺寸下的合理排列
- **组件适配**：使用Element Plus的响应式组件，如Table的自适应列宽

## 6. 性能优化策略

### 6.1 微信小程序性能优化
- **代码分包**：将大型页面和组件拆分为分包，减少主包大小
- **图片优化**：使用适当尺寸的图片，压缩图片大小，使用WebP格式
- **缓存策略**：合理使用本地存储缓存数据，减少网络请求
- **懒加载**：实现图片和页面的懒加载，提高页面加载速度
- **减少setData**：减少setData的调用次数和数据量，避免频繁更新界面
- **WebSocket优化**：合理使用WebSocket，避免不必要的连接和消息

### 6.2 Web管理端性能优化
- **代码分割**：使用Vue的动态导入和路由懒加载，减少初始加载时间
- **资源压缩**：使用Vite的构建优化，压缩JS、CSS、HTML文件
- **缓存策略**：配置合理的缓存策略，减少重复资源请求
- **组件按需导入**：使用Element Plus的按需导入，减少打包体积
- **虚拟滚动**：对于长列表使用虚拟滚动，提高渲染性能
- **减少DOM操作**：使用Vue的虚拟DOM和响应式系统，减少直接DOM操作

## 7. 浏览器兼容性要求

### 7.1 微信小程序兼容性
- **微信版本**：支持微信6.7.2及以上版本
- **操作系统**：支持iOS 9.0及以上，Android 5.0及以上
- **屏幕尺寸**：适配不同尺寸的手机和平板设备

### 7.2 Web管理端兼容性
- **主流浏览器**：
  - Chrome 90+ 
  - Firefox 88+ 
  - Safari 14+ 
  - Edge 90+
- **分辨率**：支持1024x768及以上分辨率
- **操作系统**：支持Windows、macOS、Linux等主流操作系统

## 8. 代码规范与质量标准

### 8.1 微信小程序代码规范
- **命名规范**：
  - 文件命名：使用小写字母和连字符，如`login-page.js`
  - 变量命名：使用驼峰命名法，如`userInfo`
  - 函数命名：使用驼峰命名法，如`loadHomeData`
- **代码风格**：
  - 使用4个空格缩进
  - 语句结束使用分号
  - 大括号使用换行风格
  - 字符串使用单引号
- **质量标准**：
  - 代码注释：关键逻辑添加注释
  - 错误处理：合理处理错误，避免程序崩溃
  - 代码复用：抽取重复代码为函数或组件
  - 性能优化：避免不必要的计算和操作

### 8.2 Web管理端代码规范
- **命名规范**：
  - 文件命名：使用 PascalCase 或 kebab-case，如`HomeView.vue`
  - 变量命名：使用驼峰命名法，如`userInfo`
  - 组件命名：使用 PascalCase，如`HomeView`
- **代码风格**：
  - 使用2个空格缩进
  - 语句结束使用分号
  - 大括号使用换行风格
  - 字符串使用单引号
- **质量标准**：
  - 代码注释：关键逻辑添加注释
  - 错误处理：使用try-catch捕获错误
  - 代码复用：使用组合式API和自定义 hooks
  - 性能优化：使用Vue的响应式系统和计算属性

## 9. 开发与部署流程

### 9.1 微信小程序开发流程
1. **环境搭建**：安装微信开发者工具，创建小程序项目
2. **代码开发**：按照功能模块开发代码，使用微信开发者工具进行调试
3. **测试**：在模拟器和真机上测试功能
4. **提交审核**：提交小程序到微信公众平台审核
5. **发布**：审核通过后发布小程序

### 9.2 Web管理端开发流程
1. **环境搭建**：安装Node.js，初始化项目，安装依赖
2. **代码开发**：按照功能模块开发代码，使用Vite进行开发和热更新
3. **测试**：在不同浏览器和设备上测试功能
4. **构建**：使用Vite构建生产版本
5. **部署**：将构建产物部署到服务器

## 10. 附录

### 10.1 测试账号

**微信小程序账号**：
- 普通用户：user1 / 123456
- 工作人员：worker1 / 123456
- 管理员：manager1 / 123456

**微信小程序手机号**：
- 普通用户：13800138001 / 123456
- 工作人员：13800138002 / 123456
- 管理员：13800138003 / 123456

### 10.2 项目结构

**微信小程序项目结构**：
```
├── components/         # 组件目录
│   └── timeline/       # 工单进度条组件
├── pages/              # 页面目录
│   ├── index/          # 首页
│   ├── login/          # 登录页
│   ├── report/         # 报修页
│   ├── query/          # 查询页
│   ├── notification/   # 通知页
│   ├── worker/         # 工作人员页面
│   └── manager/        # 管理员页面
├── utils/              # 工具目录
│   ├── api.js          # API接口封装
│   ├── request.js      # 网络请求封装
│   └── socket.js       # WebSocket封装
├── app.js              # 应用入口
├── app.json            # 应用配置
└── app.wxss            # 全局样式
```

**Web管理端项目结构**：
```
├── src/                # 源代码目录
│   ├── components/     # 组件目录
│   ├── views/          # 视图目录
│   ├── router/         # 路由配置
│   ├── App.vue         # 根组件
│   └── main.js         # 应用入口
├── index.html          # HTML模板
├── package.json        # 项目配置
├── vite.config.js      # Vite配置
└── dist/               # 构建产物
```

### 10.3 API接口文档

详见 `FRONTEND_API_DOCUMENTATION.md` 文件。

### 10.4 开发文档

详见 `DEVELOPMENT.md` 文件。