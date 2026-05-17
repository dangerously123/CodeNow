import { ref } from 'vue';
const notifications = ref([]);
const unreadCount = ref(0);
const isSoundEnabled = ref(true);
const isVoiceEnabled = ref(true);
const isNotificationEnabled = ref(true);
const isWebSocketConnected = ref(false);
const isAudioUnlocked = ref(false);
const isFirstLoad = ref(true);
let audioContext = null;
let webSocket = null;
let reconnectAttempts = 0;
let titleFlashInterval = null;
let originalTitle = document.title;
let speechSynthesis = null;
const MAX_RECONNECT_ATTEMPTS = 5;
const getAudioContext = () => {
 if (!audioContext) {
 audioContext = new (window.AudioContext || window.webkitAudioContext)();
 }
 return audioContext;
};
const unlockAudio = async () => {
 if (isAudioUnlocked.value)
 return true;
 try {
 const ctx = getAudioContext();
 if (ctx.state === 'suspended') {
 await ctx.resume();
 }
 isAudioUnlocked.value = true;
 console.log('音频已解锁');
 return true;
 }
 catch (error) {
 console.error('音频解锁失败:', error);
 return false;
 }
};
const playNotificationSound = async () => {
 console.log('playNotificationSound 被调用, isSoundEnabled:', isSoundEnabled.value);
 if (!isSoundEnabled.value) {
 console.log('提示音已禁用');
 return;
 }
 
 // 如果音频尚未解锁，尝试自动解锁
 if (!isAudioUnlocked.value) {
 console.log('音频尚未解锁，尝试自动解锁...');
 const unlocked = await unlockAudio();
 if (!unlocked) {
 console.log('自动解锁失败，请先点击页面任意位置');
 return;
 }
 }
 
 try {
 const ctx = getAudioContext();
 console.log('音频上下文状态:', ctx.state);
 if (ctx.state === 'suspended') {
 await ctx.resume();
 console.log('音频上下文已恢复');
 }
 const oscillator = ctx.createOscillator();
 const gainNode = ctx.createGain();
 oscillator.connect(gainNode);
 gainNode.connect(ctx.destination);
 oscillator.frequency.setValueAtTime(800, ctx.currentTime);
 oscillator.frequency.exponentialRampToValueAtTime(400, ctx.currentTime + 0.3);
 gainNode.gain.setValueAtTime(0.3, ctx.currentTime);
 gainNode.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3);
 oscillator.start(ctx.currentTime);
 oscillator.stop(ctx.currentTime + 0.3);
 console.log('提示音播放成功');
 }
 catch (error) {
 console.error('播放提示音失败:', error);
 }
};
const initializeAudioContext = () => {
 const tryInitialize = async () => {
 try {
 if (!audioContext) {
 audioContext = new (window.AudioContext || window.webkitAudioContext)();
 console.log('音频上下文已初始化');
 }
 await unlockAudio();
 } catch (error) {
 console.log('音频上下文初始化失败:', error);
 }
 };
 document.addEventListener('click', tryInitialize, { once: true });
 document.addEventListener('keydown', tryInitialize, { once: true });
};
const initializeSpeechSynthesis = () => {
 if ('speechSynthesis' in window) {
 speechSynthesis = window.speechSynthesis;
 console.log('语音合成已初始化');
 
 speechSynthesis.onvoiceschanged = () => {
 console.log('可用语音列表已更新');
 };
 } else {
 console.log('当前浏览器不支持语音合成');
 }
};
const speak = (text) => {
 if (!isVoiceEnabled.value) {
 console.log('语音播报已禁用');
 return;
 }
 
 if (!speechSynthesis) {
 console.log('语音合成不可用');
 return;
 }
 
 try {
 speechSynthesis.cancel();
 
 const utterance = new SpeechSynthesisUtterance(text);
 utterance.lang = 'zh-CN';
 utterance.rate = 0.9;
 utterance.pitch = 1;
 utterance.volume = 0.8;
 
 const voices = speechSynthesis.getVoices();
 const chineseVoice = voices.find(v => v.lang.startsWith('zh')) || voices.find(v => v.lang.startsWith('zh-CN'));
 if (chineseVoice) {
 utterance.voice = chineseVoice;
 }
 
 speechSynthesis.speak(utterance);
 console.log('语音播报开始:', text);
 
 utterance.onend = () => {
 console.log('语音播报结束');
 };
 
 utterance.onerror = (event) => {
 console.error('语音播报失败:', event.error);
 };
 } catch (error) {
 console.error('语音播报异常:', error);
 }
};
const speakNotification = (title, content) => {
 const message = `您有一条新的${title}，请及时处理。${content}`;
 speak(message);
};
const playSuccessSound = async () => {
 if (!isSoundEnabled.value)
 return;
 if (!isAudioUnlocked.value) {
 console.log('音频尚未解锁，尝试自动解锁...');
 const unlocked = await unlockAudio();
 if (!unlocked) {
 console.log('自动解锁失败，请先点击页面任意位置');
 return;
 }
 }
 try {
 const ctx = getAudioContext();
 if (ctx.state === 'suspended') {
 await ctx.resume();
 }
 const oscillator = ctx.createOscillator();
 const gainNode = ctx.createGain();
 oscillator.connect(gainNode);
 gainNode.connect(ctx.destination);
 oscillator.frequency.setValueAtTime(523.25, ctx.currentTime);
 oscillator.frequency.setValueAtTime(659.25, ctx.currentTime + 0.1);
 oscillator.frequency.setValueAtTime(783.99, ctx.currentTime + 0.2);
 gainNode.gain.setValueAtTime(0.3, ctx.currentTime);
 gainNode.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.4);
 oscillator.start(ctx.currentTime);
 oscillator.stop(ctx.currentTime + 0.4);
 console.log('成功提示音播放成功');
 }
 catch (error) {
 console.error('播放成功提示音失败:', error);
 }
};
const playErrorSound = async () => {
 if (!isSoundEnabled.value)
 return;
 if (!isAudioUnlocked.value) {
 console.log('音频尚未解锁，尝试自动解锁...');
 const unlocked = await unlockAudio();
 if (!unlocked) {
 console.log('自动解锁失败，请先点击页面任意位置');
 return;
 }
 }
 try {
 const ctx = getAudioContext();
 if (ctx.state === 'suspended') {
 await ctx.resume();
 }
 const oscillator = ctx.createOscillator();
 const gainNode = ctx.createGain();
 oscillator.connect(gainNode);
 gainNode.connect(ctx.destination);
 oscillator.type = 'square';
 oscillator.frequency.setValueAtTime(200, ctx.currentTime);
 oscillator.frequency.setValueAtTime(150, ctx.currentTime + 0.2);
 gainNode.gain.setValueAtTime(0.3, ctx.currentTime);
 gainNode.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.4);
 oscillator.start(ctx.currentTime);
 oscillator.stop(ctx.currentTime + 0.4);
 console.log('错误提示音播放成功');
 }
 catch (error) {
 console.error('播放错误提示音失败:', error);
 }
};
const requestNotificationPermission = async () => {
 if ('Notification' in window) {
 const permission = await Notification.requestPermission();
 isNotificationEnabled.value = permission === 'granted';
 return permission;
 }
 return 'denied';
};
const showSystemNotification = (title, body, options = {}) => {
 if (!isNotificationEnabled.value || !('Notification' in window))
 return;
 if (Notification.permission !== 'granted') {
 requestNotificationPermission();
 return;
 }
 try {
 new Notification(title, {
 body,
 icon: options.icon || '/favicon.ico',
 tag: options.tag || 'new-order',
 sound: options.sound || undefined
 });
 }
 catch (error) {
 console.error('显示系统通知失败:', error);
 }
};
const startTitleFlash = () => {
 if (titleFlashInterval)
 return;
 let isFlashing = false;
 titleFlashInterval = setInterval(() => {
 isFlashing = !isFlashing;
 document.title = isFlashing ? '🔔 新订单提醒' : originalTitle;
 }, 500);
};
const stopTitleFlash = () => {
 if (titleFlashInterval) {
 clearInterval(titleFlashInterval);
 titleFlashInterval = null;
 document.title = originalTitle;
 }
};
const getUserIdFromToken = () => {
 const token = localStorage.getItem('token');
 if (!token)
 return 1;
 try {
 const payload = JSON.parse(atob(token.split('.')[1]));
 return payload.sub ? parseInt(payload.sub) : 1;
 }
 catch {
 return 1;
 }
};
const connectWebSocket = (userId = null) => {
 if (webSocket && webSocket.readyState === WebSocket.OPEN) {
 console.log('WebSocket 已连接，无需重复连接');
 return;
 }
 if (webSocket && webSocket.readyState === WebSocket.CONNECTING) {
 console.log('WebSocket 正在连接中...');
 return;
 }
 const token = localStorage.getItem('token');
 if (!token) {
 console.error('WebSocket连接失败：未找到token');
 return;
 }
 const actualUserId = userId || getUserIdFromToken();
 const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
 const wsUrl = `${wsProtocol}//${window.location.host}/api/v1/notifications/ws/notifications/${actualUserId}?token=${token}`;
 console.log(`尝试连接WebSocket: ${wsUrl}`);
 webSocket = new WebSocket(wsUrl);
 webSocket.onopen = () => {
 console.log('WebSocket 连接成功');
 isWebSocketConnected.value = true;
 reconnectAttempts = 0;
 };
 webSocket.onmessage = (event) => {
 try {
 console.log('收到WebSocket消息:', event.data);
 const data = JSON.parse(event.data);
 if (data.type === 'notification') {
 console.log('处理通知消息:', data.payload);
 addNotification({ ...data.payload, fromWebSocket: true });
 } else if (data.type === 'new_order') {
 console.log('处理新工单消息:', data);
 const notification = {
 id: data.order_id || Date.now(),
 title: '新工单提交',
 content: data.message || '有新的报修工单提交',
 type: 'success',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'work_order',
 businessId: data.order_id,
 fromWebSocket: true
 };
 addNotification(notification);
 } else if (data.type === 'new_assignment') {
 console.log('处理工单分配消息:', data);
 const notification = {
 id: data.order_id || Date.now(),
 title: '新工单分配',
 content: data.message || '您被分配了新工单',
 type: 'info',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'work_order',
 businessId: data.order_id,
 fromWebSocket: true
 };
 addNotification(notification);
 } else if (data.type === 'status_change') {
 console.log('处理状态变更消息:', data);

 const businessType = data.business_type || 'work_order';
 const completedStatuses = ['completed', '已完成', 'closed', '已关闭', 'resolved', '已解决'];

 if (completedStatuses.includes(data.new_status)) {
 console.log(`业务 ${businessType} ${data.order_id} 已完成，自动移除相关通知`);
 removeNotificationsByBusiness(businessType, data.order_id);
 playSuccessSound();
 } else {
 const notification = {
 id: data.order_id || Date.now(),
 title: '工单状态更新',
 content: data.message || `工单状态已更新为${data.new_status}`,
 type: 'info',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: businessType,
 businessId: data.order_id,
 fromWebSocket: true
 };
 addNotification(notification);
 }
 } else if (data.type === 'order_created') {
 console.log('处理餐厅订单消息:', data);
 const notification = {
 id: data.order_id || Date.now(),
 title: '新订单提醒',
 content: data.message || '有新的餐厅订单',
 type: 'success',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'restaurant_order',
 businessId: data.order_id,
 fromWebSocket: true
 };
 addNotification(notification);
 } else if (data.type === 'reservation_created') {
 console.log('处理预约消息:', data);
 const notification = {
 id: data.reservation_id || Date.now(),
 title: '新预约提醒',
 content: data.message || '有新的预约',
 type: 'info',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'reservation',
 businessId: data.reservation_id,
 fromWebSocket: true
 };
 addNotification(notification);
 } else if (data.type === 'heartbeat') {
 console.log('收到心跳包');
 } else if (data.type === 'new_feedback') {
 console.log('处理新随手拍反馈消息:', data);
 const notification = {
 id: data.feedback_id || Date.now(),
 title: data.title || '新物业维修工单',
 content: data.message || `【${data.feedback_type || '综合维修'}】${data.title || ''}`,
 type: 'warning',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'problem_feedback',
 businessId: data.feedback_id,
 fromWebSocket: true
 };
 addNotification(notification);
 showSystemNotification(data.title || '新物业维修工单', data.message);
 } else if (data.type === 'announcement_update') {
 console.log('处理公告更新消息:', data);
 if (data.action === 'created') {
 const notification = {
 id: data.announcement_id || Date.now(),
 title: '新公告发布',
 content: data.summary ? `【${data.title}】\n${data.summary}` : `【${data.title}】\n有新的公告发布`,
 type: 'info',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'announcement',
 businessId: data.announcement_id
 };
 addNotification(notification);
 playNotificationSound();
 }
 } else {
 console.log('未知消息类型:', data.type);
 }
 }
 catch (error) {
 console.error('解析 WebSocket 消息失败:', error);
 }
 };
 webSocket.onerror = (error) => {
 console.error('WebSocket 错误:', error);
 };
 webSocket.onclose = () => {
 console.log('WebSocket 连接关闭');
 isWebSocketConnected.value = false;
 if (reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
 reconnectAttempts++;
 const delay = Math.pow(2, reconnectAttempts) * 1000;
 console.log(`尝试重新连接 (${reconnectAttempts}/${MAX_RECONNECT_ATTEMPTS})，延迟 ${delay}ms`);
 setTimeout(() => connectWebSocket(), delay);
 }
 };
};
const disconnectWebSocket = () => {
 if (webSocket) {
 webSocket.close();
 webSocket = null;
 }
};
const addNotification = (notification) => {
 const newNotification = {
 id: notification.id || Date.now(),
 title: notification.title || '新通知',
 content: notification.content || '',
 type: notification.type || 'info',
 status: notification.status || 'unread',
 createdAt: notification.created_at || new Date().toISOString(),
 businessType: notification.business_type,
 businessId: notification.business_id,
 fromWebSocket: notification.fromWebSocket || false
 };
 notifications.value.unshift(newNotification);
 if (newNotification.status === 'unread') {
 unreadCount.value++;
 showSystemNotification(newNotification.title, newNotification.content);
 
 console.log('addNotification - 新通知:', newNotification.title, 'fromWebSocket:', newNotification.fromWebSocket, 'isFirstLoad:', isFirstLoad.value);
 
 // WebSocket消息和手动添加的通知始终播放提示音
 // 只有首次加载的通知不播放
 if (!isFirstLoad.value || newNotification.fromWebSocket) {
 console.log('addNotification - 即将播放提示音');
 playNotificationSound();
 speakNotification(newNotification.title, newNotification.content);
 startTitleFlash();
 setTimeout(() => stopTitleFlash(), 10000);
 } else {
 console.log('addNotification - 不播放提示音（首次加载或非WebSocket消息）');
 }
 }
 if (notifications.value.length > 50) {
 notifications.value = notifications.value.slice(0, 50);
 }
};
const markAsRead = async (notificationId) => {
 const index = notifications.value.findIndex(n => n.id === notificationId);
 if (index !== -1 && notifications.value[index].status === 'unread') {
 notifications.value[index].status = 'read';
 unreadCount.value = Math.max(0, unreadCount.value - 1);
 
 try {
 await fetch('/api/v1/notifications/mark-read', {
 method: 'POST',
 headers: {
 'Authorization': `Bearer ${localStorage.getItem('token')}`,
 'Content-Type': 'application/json'
 },
 body: JSON.stringify({ notification_ids: [notificationId] })
 });
 console.log('通知已同步到后端');
 } catch (error) {
 console.error('同步通知状态失败:', error);
 }
 }
};
const markAllAsRead = async () => {
 const unreadIds = notifications.value
 .filter(n => n.status === 'unread')
 .map(n => n.id);
 
 notifications.value.forEach(n => {
 if (n.status === 'unread') {
 n.status = 'read';
 }
 });
 unreadCount.value = 0;
 
 if (unreadIds.length > 0) {
 try {
 await fetch('/api/v1/notifications/mark-read', {
 method: 'POST',
 headers: {
 'Authorization': `Bearer ${localStorage.getItem('token')}`,
 'Content-Type': 'application/json'
 },
 body: JSON.stringify({ notification_ids: unreadIds })
 });
 console.log('所有通知已同步到后端');
 } catch (error) {
 console.error('同步通知状态失败:', error);
 }
 }
};
const removeNotification = (notificationId) => {
 const index = notifications.value.findIndex(n => n.id === notificationId);
 if (index !== -1) {
 if (notifications.value[index].status === 'unread') {
 unreadCount.value = Math.max(0, unreadCount.value - 1);
 }
 notifications.value.splice(index, 1);
 }
};

const removeNotificationsByBusiness = (businessType, businessId) => {
 const toRemove = notifications.value
 .filter(n => n.businessType === businessType && n.businessId === businessId);
 
 toRemove.forEach(n => {
 if (n.status === 'unread') {
 unreadCount.value = Math.max(0, unreadCount.value - 1);
 }
 });
 
 notifications.value = notifications.value.filter(n => 
 !(n.businessType === businessType && n.businessId === businessId)
 );
 
 console.log(`已移除 ${toRemove.length} 条与业务 ${businessType}:${businessId} 相关的通知`);
};
const clearAll = () => {
 notifications.value = [];
 unreadCount.value = 0;
};
const setSoundEnabled = (enabled) => {
 isSoundEnabled.value = enabled;
 localStorage.setItem('notification_sound', enabled ? 'true' : 'false');
};
const setVoiceEnabled = (enabled) => {
 isVoiceEnabled.value = enabled;
 localStorage.setItem('notification_voice', enabled ? 'true' : 'false');
};
const loadSoundSetting = () => {
 const saved = localStorage.getItem('notification_sound');
 if (saved !== null) {
 isSoundEnabled.value = saved === 'true';
 }
};
const loadVoiceSetting = () => {
 const saved = localStorage.getItem('notification_voice');
 if (saved !== null) {
 isVoiceEnabled.value = saved === 'true';
 }
};
const fetchNotifications = async () => {
 try {
 const response = await fetch('/api/v1/notifications', {
 method: 'GET',
 headers: {
 'Authorization': `Bearer ${localStorage.getItem('token')}`,
 'Content-Type': 'application/json'
 }
 });
 if (response.ok) {
 const data = await response.json();
 
 // 获取当前已有的通知ID
 const existingIds = new Set(notifications.value.map(n => n.id));
 
 // 统计新增的未读通知数量
 let newUnreadCount = 0;
 
 // 使用 addNotification 添加通知（这样会触发提示音）
 data.forEach(n => {
 if (!existingIds.has(n.id)) {
 const notification = {
 id: n.id,
 title: n.title,
 content: n.content,
 type: n.type,
 status: n.status,
 created_at: n.created_at,
 business_type: n.business_type,
 business_id: n.business_id
 };
 if (n.status === 'unread') {
 newUnreadCount++;
 }
 addNotification(notification);
 }
 });
 
 // 更新未读计数
 unreadCount.value = notifications.value.filter(n => n.status === 'unread').length;
 console.log('已加载', notifications.value.length, '条通知，新增', newUnreadCount, '条未读通知');
 
 // 首次加载完成后，后续新通知才播放提示音
 if (isFirstLoad.value) {
 isFirstLoad.value = false;
 console.log('首次加载完成，后续新通知将播放提示音');
 }
 } else {
 console.error('获取通知失败:', response.status);
 }
 } catch (error) {
 console.error('获取通知异常:', error);
 }
};
loadSoundSetting();
loadVoiceSetting();
export const notificationManager = {
 notifications,
 unreadCount,
 isSoundEnabled,
 isVoiceEnabled,
 isNotificationEnabled,
 isWebSocketConnected,
 isAudioUnlocked,
 addNotification,
 markAsRead,
 markAllAsRead,
 removeNotification,
 removeNotificationsByBusiness,
 clearAll,
 setSoundEnabled,
 setVoiceEnabled,
 unlockAudio,
 playNotificationSound,
 playSuccessSound,
 playErrorSound,
 speak,
 speakNotification,
 connectWebSocket,
 disconnectWebSocket,
 requestNotificationPermission,
 showSystemNotification,
 startTitleFlash,
 stopTitleFlash,
 initializeAudioContext,
 initializeSpeechSynthesis,
 fetchNotifications,
 testNotification: async (title = '测试通知', content = '这是一条测试通知') => {
 await unlockAudio();
 const notification = {
 id: Date.now(),
 title,
 content,
 type: 'success',
 status: 'unread',
 createdAt: new Date().toISOString(),
 businessType: 'test',
 businessId: Date.now()
 };
 addNotification(notification);
 playNotificationSound();
 }
};
export const notificationTypes = {
 INFO: 'info',
 SUCCESS: 'success',
 WARNING: 'warning',
 ERROR: 'error'
};