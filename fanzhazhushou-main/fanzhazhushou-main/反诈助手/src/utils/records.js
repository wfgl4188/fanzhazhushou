import { defaultRecords, RECORD_STORAGE_KEY } from '../common/mockData.js'

export function getRecords() {
  const records = uni.getStorageSync(RECORD_STORAGE_KEY)
  return records && records.length ? records : defaultRecords
}

export function setRecords(records) {
  uni.setStorageSync(RECORD_STORAGE_KEY, records)
}

export function clearRecords() {
  uni.removeStorageSync(RECORD_STORAGE_KEY)
}
