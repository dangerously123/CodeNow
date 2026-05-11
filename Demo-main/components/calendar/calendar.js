Component({
  properties: {
    visible: {
      type: Boolean,
      value: false
    },
    selectedDate: {
      type: String,
      value: ''
    },
    minDate: {
      type: String,
      value: ''
    },
    maxDate: {
      type: String,
      value: ''
    }
  },

  data: {
    weekdays: ['日', '一', '二', '三', '四', '五', '六'],
    currentYear: 2024,
    currentMonth: 1,
    days: [],
    tempSelectedDate: ''
  },

  observers: {
    'visible': function(val) {
      if (val) {
        this.initCalendar();
      }
    },
    'selectedDate': function(val) {
      if (val) {
        this.setData({
          tempSelectedDate: val
        });
      }
    }
  },

  methods: {
    initCalendar() {
      const now = new Date();
      let year, month;
      
      if (this.data.selectedDate) {
        const date = new Date(this.data.selectedDate);
        year = date.getFullYear();
        month = date.getMonth() + 1;
      } else {
        year = now.getFullYear();
        month = now.getMonth() + 1;
      }
      
      this.setData({
        currentYear: year,
        currentMonth: month,
        tempSelectedDate: this.data.selectedDate
      });
      
      this.generateDays(year, month);
    },

    generateDays(year, month) {
      const firstDay = new Date(year, month - 1, 1);
      const lastDay = new Date(year, month, 0);
      const daysInMonth = lastDay.getDate();
      const startWeekday = firstDay.getDay();
      
      const days = [];
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      
      const minDate = this.data.minDate ? new Date(this.data.minDate) : null;
      const maxDate = this.data.maxDate ? new Date(this.data.maxDate) : null;
      
      for (let i = 0; i < startWeekday; i++) {
        days.push({
          day: '',
          date: '',
          isToday: false,
          isSelected: false,
          disabled: true,
          isPast: false
        });
      }
      
      for (let day = 1; day <= daysInMonth; day++) {
        const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        const dateObj = new Date(year, month - 1, day);
        dateObj.setHours(0, 0, 0, 0);
        
        const isPast = dateObj < today;
        const isToday = dateObj.getTime() === today.getTime();
        const isSelected = dateStr === this.data.tempSelectedDate;
        
        let disabled = isPast;
        if (minDate && dateObj < minDate) {
          disabled = true;
        }
        if (maxDate && dateObj > maxDate) {
          disabled = true;
        }
        
        days.push({
          day: day,
          date: dateStr,
          isToday,
          isSelected,
          disabled,
          isPast
        });
      }
      
      this.setData({ days });
    },

    prevMonth() {
      let { currentYear, currentMonth } = this.data;
      if (currentMonth === 1) {
        currentYear--;
        currentMonth = 12;
      } else {
        currentMonth--;
      }
      this.setData({ currentYear, currentMonth });
      this.generateDays(currentYear, currentMonth);
    },

    nextMonth() {
      let { currentYear, currentMonth } = this.data;
      if (currentMonth === 12) {
        currentYear++;
        currentMonth = 1;
      } else {
        currentMonth++;
      }
      this.setData({ currentYear, currentMonth });
      this.generateDays(currentYear, currentMonth);
    },

    handleDayTap(e) {
      const date = e.currentTarget.dataset.date;
      const disabled = e.currentTarget.dataset.disabled === 'true';
      
      if (!date || disabled) return;
      
      this.setData({
        tempSelectedDate: date,
        days: this.data.days.map(item => ({
          ...item,
          isSelected: item.date === date
        }))
      });
    },

    handleConfirm() {
      if (this.data.tempSelectedDate) {
        this.triggerEvent('confirm', { date: this.data.tempSelectedDate });
      }
      this.handleClose();
    },

    handleClose() {
      this.triggerEvent('close');
    }
  }
});