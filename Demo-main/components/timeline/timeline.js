// components/timeline/timeline.js
Component({
  properties: {
    nodes: {
      type: Array,
      value: []
    },
    currentStatus: {
      type: String,
      value: ''
    }
  },

  methods: {
    // 根据状态获取节点样式
    getClassByStatus(status, index) {
      let className = `node-${status}`;
      
      // 当前状态节点高亮
      if (status === this.properties.currentStatus) {
        className += ' node-current';
      }
      
      return className;
    },

    // 根据状态获取标题样式
    getStatusClass(status) {
      return `title-${status}`;
    }
  }
});