<template>
  <view class="family-member-status">
    <view class="section-head family-section-head">
      <view>
        <text class="section-title-text">家庭成员安全状态</text>
        <text class="section-subtitle">个人安全之外，额外关注家人风险</text>
      </view>
      <text class="section-link" @tap="handleAdd">添加</text>
    </view>

    <scroll-view scroll-x class="member-scroll" show-scrollbar="false">
      <view class="member-row">
        <view
          v-for="member in members"
          :key="member.id"
          class="member-card"
          :class="[{ active: selectedId === member.id }, member.statusLevel, isActive(member) ? '' : 'unbound']"
          @tap="handleSelect(member)"
        >
          <view class="member-avatar">
            <text class="member-avatar-text">{{ member.avatar }}</text>
          </view>
          <text class="member-name">{{ member.name }}</text>
          <text class="member-badge" :class="badgeClass(member)">{{ badgeText(member) }}</text>
          <text class="member-status">{{ memberStatusText(member) }}</text>
          <text v-if="isActive(member)" class="member-score">{{ member.score }}分</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script>
export default {
  name: 'FamilyMemberStatus',
  props: {
    members: { type: Array, default: () => [] },
    selectedId: { type: [Number, String], default: '' }
  },
  emits: ['select', 'add'],
  methods: {
    /** 关系是否已生效（active；后端未返回 bindStatus 时按 active 兜底） */
    isActive(member) {
      return !member || !member.bindStatus || member.bindStatus === 'active'
    },
    /** 绑定状态徽章文案 */
    badgeText(member) {
      const map = { active: '已绑定', pending: '待确认', rejected: '已拒绝' }
      return map[(member && member.bindStatus) || 'active'] || '已绑定'
    },
    /** 绑定状态徽章样式 */
    badgeClass(member) {
      return 'badge-' + ((member && member.bindStatus) || 'active')
    },
    /** 成员状态文案：未生效关系不展示安全状态 */
    memberStatusText(member) {
      if (this.isActive(member)) return member.status
      return (member && member.bindStatus) === 'pending' ? '等待对方同意' : '未建立守护关系'
    },
    handleSelect(member) {
      if (!this.isActive(member)) {
        uni.showToast({
          title: (member && member.bindStatus) === 'pending' ? '等待对方同意后生效' : '该守护关系未生效',
          icon: 'none'
        })
        return
      }
      this.$emit('select', member)
    },
    handleAdd() {
      this.$emit('add')
    }
  }
}
</script>

<style scoped>
.family-member-status {
  position: relative;
  z-index: 1;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  margin: 30rpx 2rpx 18rpx;
}

.section-title-text,
.section-subtitle,
.section-link,
.member-name,
.member-status,
.member-score {
  display: block;
}

.section-title-text {
  color: #162436;
  font-size: 34rpx;
  line-height: 1.2;
  font-weight: 950;
}

.section-subtitle {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  line-height: 1.3;
}

.section-link {
  flex: 0 0 auto;
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 860;
}

.member-scroll {
  margin: 0 -28rpx;
  white-space: nowrap;
}

.member-row {
  display: inline-flex;
  gap: 16rpx;
  padding: 0 28rpx 6rpx;
}

.member-card {
  width: 178rpx;
  padding: 20rpx 16rpx;
  border-radius: 38rpx;
  background: #ffffff;
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  box-shadow: 0 14rpx 36rpx rgba(34, 61, 91, 0.06);
  text-align: center;
}

.member-card.active {
  border-color: rgba(40, 104, 216, 0.22);
  background: #f7faff;
}

/* 未生效关系（pending / rejected）：降透明度且不可选中 */
.member-card.unbound {
  opacity: 0.68;
}

.member-card.unbound .member-avatar {
  background: #f1f4f8;
}

.member-card.unbound .member-avatar-text {
  color: #7b8b9f;
}

.member-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 62rpx;
  height: 62rpx;
  margin: 0 auto;
  border-radius: 24rpx;
  background: #edf4ff;
}

.member-avatar-text {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 920;
}

.member-name {
  margin-top: 12rpx;
  color: #162436;
  font-size: 26rpx;
  font-weight: 920;
}

.member-badge {
  display: inline-block;
  margin-top: 10rpx;
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  font-size: 19rpx;
  line-height: 1.4;
  font-weight: 900;
}

.member-badge.badge-active {
  color: #16734b;
  background: #edf9f3;
}

.member-badge.badge-pending {
  color: #93620f;
  background: #fff3df;
}

.member-badge.badge-rejected {
  color: #6e7f91;
  background: #f1f4f8;
}

.member-status {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 20rpx;
  line-height: 1.28;
}

.member-card.warning .member-status,
.member-card.warning .member-score {
  color: #d99022;
}

.member-score {
  margin-top: 10rpx;
  color: #22a56f;
  font-size: 22rpx;
  font-weight: 900;
}
</style>
