import { getStoredRole } from './auth.js'

export const UI_MODE_CONFIG = {
  normal: {
    key: 'normal',
    className: 'normal-mode',
    textScale: 1,
    buttonScale: 1,
    voiceFirst: false,
    copy: {
      chatPlaceholder: '告诉我发生了什么...',
      voicePrimary: '语音说明情况'
    }
  },
  elder: {
    key: 'elder',
    className: 'elder-mode',
    textScale: 1.18,
    buttonScale: 1.2,
    voiceFirst: true,
    copy: {
      chatPlaceholder: '也可以打字告诉我...',
      voicePrimary: '按住说话，告诉我发生了什么'
    }
  },
  guardian: {
    key: 'guardian',
    className: 'guardian-mode',
    textScale: 1,
    buttonScale: 1,
    voiceFirst: false,
    copy: {
      chatPlaceholder: '描述你或家人遇到的情况...',
      voicePrimary: '语音说明情况'
    }
  }
}

export function getUiMode(role = getStoredRole()) {
  return UI_MODE_CONFIG[role] || UI_MODE_CONFIG.normal
}

export function getUiModeClass(role = getStoredRole()) {
  return getUiMode(role).className
}

export const uiModeMixin = {
  data() {
    return {
      uiRole: getStoredRole() || 'normal'
    }
  },
  computed: {
    uiMode() {
      return getUiMode(this.uiRole)
    },
    uiModeClass() {
      return this.uiMode.className
    },
    isUiElder() {
      return this.uiMode.key === 'elder'
    },
    isUiGuardian() {
      return this.uiMode.key === 'guardian'
    },
    uiCopy() {
      return this.uiMode.copy
    }
  },
  onShow() {
    this.uiRole = getStoredRole() || 'normal'
  }
}
