package com.fanzha.app.data

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query

@Dao
interface RecordDao {
    @Insert
    suspend fun insert(record: Record)

    @Query("SELECT * FROM records ORDER BY timestamp DESC")
    suspend fun all(): List<Record>

    @Query("SELECT COUNT(*) FROM records")
    suspend fun count(): Int
}
