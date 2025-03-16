package io.patterueldev.mongods.roommessage

import org.springframework.data.mongodb.repository.MongoRepository
import org.springframework.data.mongodb.repository.Query
import org.springframework.data.repository.query.Param
import org.springframework.stereotype.Repository

@Repository
interface RoomMessageDocumentRepository : MongoRepository<RoomMessageDocument, String> {
    @Query(
        value = "{ 'roomId': ?0, 'displayedAt': null }",
        sort = "{ 'createdAt': 1 }",
    )
    fun firstUnreadRoomMessageByRoomId(
        @Param("roomId") roomId: String,
    ): RoomMessageDocument?

    @Query(
        value = "{ 'roomId': ?0, 'displayedAt': null }",
        sort = "{ 'createdAt': 1 }",
    )
    fun unreadRoomMessagesByRoomId(
        roomId: String,
    ): List<RoomMessageDocument>
}