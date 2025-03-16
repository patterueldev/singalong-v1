package io.patterueldev.mongods.roommessage

import java.time.LocalDateTime
import org.springframework.data.annotation.CreatedDate
import org.springframework.data.annotation.Id
import org.springframework.data.mongodb.core.mapping.Document

@Document(collection = "roomMessage")
data class RoomMessageDocument(
    @Id val id: String? = null,
    val roomId: String,
    val userId: String,
    val message: String,
    var displayedAt: LocalDateTime? = null,
    @CreatedDate val createdAt: LocalDateTime = LocalDateTime.now(),
)