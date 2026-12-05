package com.fanzha.app.ui

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.recyclerview.widget.RecyclerView
import com.fanzha.app.R
import com.fanzha.app.data.Record
import com.fanzha.app.databinding.ItemRecordBinding
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class RecordAdapter : RecyclerView.Adapter<RecordAdapter.VH>() {

    private val items = mutableListOf<Record>()
    @Volatile
    private var currentIds = setOf<Long>()

    fun submit(newItems: List<Record>) {
        currentIds = newItems.mapTo(mutableSetOf()) { it.id }
        items.clear()
        items.addAll(newItems)
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val binding = ItemRecordBinding.inflate(
            LayoutInflater.from(parent.context), parent, false
        )
        return VH(binding)
    }

    override fun onBindViewHolder(holder: VH, position: Int) {
        holder.bind(items[position])
    }

    override fun getItemCount(): Int = items.size

    class VH(private val binding: ItemRecordBinding) : RecyclerView.ViewHolder(binding.root) {
        fun bind(r: Record) {
            binding.tvSource.text = when (r.source) {
                "wechat" -> "微信"
                else -> "短信"
            }
            val level = r.riskLevel
            val ctx = binding.root.context
            val (label, color) = when (level) {
                "high" -> ctx.getString(R.string.risk_high) to ctx.getColor(R.color.risk_high)
                "medium" -> ctx.getString(R.string.risk_medium) to ctx.getColor(R.color.risk_medium)
                else -> ctx.getString(R.string.risk_low) to ctx.getColor(R.color.risk_low)
            }
            binding.tvRisk.text = label
            binding.tvRisk.setTextColor(color)
            binding.tvTime.text = SimpleDateFormat("MM-dd HH:mm", Locale.getDefault())
                .format(Date(r.timestamp))
            binding.tvSender.text = "来源: " + r.sender.ifBlank { ctx.getString(R.string.notification_unknown_sender) }
            binding.tvContent.text = r.content
            binding.tvReason.text = r.reason.ifBlank {
                "风险评分 ${(r.riskScore * 100).toInt()}"
            }
            binding.tvReason.setTextColor(color)
        }
    }
}
