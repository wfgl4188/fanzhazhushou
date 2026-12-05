package com.fanzha.app.data

import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * 高危记录仓库：写库 + 上报
 */
class RecordRepository(private val dao: RecordDao) {

    suspend fun save(record: Record) = withContext(Dispatchers.IO) {
        dao.insert(record)
    }

    suspend fun all() = withContext(Dispatchers.IO) { dao.all() }

    suspend fun count() = withContext(Dispatchers.IO) { dao.count() }

    companion object {
        @Volatile
        private var INST: RecordRepository? = null
        fun get(dao: RecordDao): RecordRepository =
            INST ?: synchronized(this) { INST ?: RecordRepository(dao).also { INST = it } }
    }
}
